import 'dart:convert';

import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart' as sqflite;
import 'package:sqflite/sqflite.dart' show Database, DatabaseExecutor, DatabaseFactory;
import 'package:sqflite_sqlcipher/sqflite.dart' as sqlcipher;
import 'package:uuid/uuid.dart';

import '../models/appointment_model.dart';
import '../models/encounter_model.dart';
import '../models/medicine_model.dart';
import '../models/patient_model.dart';
import '../models/prescription_model.dart';
import '../models/sync_outbox_model.dart';
import 'secure_storage_service.dart';

/// Encrypted Local Clinical Store (`smart_clinic_secure.db` via SQLCipher AES-256) နှင့် Transactional Outbox (FR-SYNC, NFR-SEC-005)။
class ClinicalDbService {
  ClinicalDbService({
    required this._secureStorage,
    DatabaseFactory? testDatabaseFactory,
    this._customDbPath,
  })  : _testFactory = testDatabaseFactory;

  final SecureStorageService _secureStorage;
  final DatabaseFactory? _testFactory;
  final String? _customDbPath;
  final Uuid _uuid = const Uuid();

  Database? _db;

  Future<Database> get database async {
    if (_db != null && _db!.isOpen) return _db!;
    final key = await _secureStorage.getOrCreateSqlCipherKey();

    if (_testFactory != null) {
      final path = _customDbPath ?? ':memory:';
      _db = await _testFactory.openDatabase(
        path,
        options: sqlcipher.OpenDatabaseOptions(
          version: 1,
          onCreate: (db, _) => _createTables(db),
        ),
      );
      return _db!;
    }

    // Chrome/web cannot use the SQLCipher platform channel. The shared
    // sqflite web factory is configured in main() and persists via IndexedDB.
    if (kIsWeb) {
      final dbFolder = await sqflite.getDatabasesPath();
      final dbPath = _customDbPath ?? p.join(dbFolder, 'smart_clinic_secure.db');
      _db = await sqflite.openDatabase(
        dbPath,
        version: 1,
        onCreate: (db, _) => _createTables(db),
      );
      return _db!;
    }

    final dbFolder = await sqlcipher.getDatabasesPath();
    final dbPath = _customDbPath ?? p.join(dbFolder, 'smart_clinic_secure.db');
    _db = await sqlcipher.openDatabase(
      dbPath,
      password: key,
      version: 1,
      onCreate: (db, _) => _createTables(db),
    );
    return _db!;
  }

  Future<void> _createTables(Database db) async {
    await db.execute('''
      CREATE TABLE IF NOT EXISTS patients (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        clinic_patient_no TEXT NOT NULL,
        full_name TEXT NOT NULL,
        dob TEXT NOT NULL,
        gender TEXT NOT NULL,
        phone TEXT NOT NULL,
        address TEXT,
        blood_type TEXT,
        version INTEGER NOT NULL DEFAULT 1,
        is_deleted INTEGER NOT NULL DEFAULT 0,
        sync_status TEXT NOT NULL DEFAULT 'SYNCED',
        updated_at TEXT NOT NULL
      )
    ''');
    await db.execute('CREATE INDEX IF NOT EXISTS ix_local_pat_name ON patients(full_name)');
    await db.execute('CREATE INDEX IF NOT EXISTS ix_local_pat_phone ON patients(phone)');
    await db.execute('CREATE INDEX IF NOT EXISTS ix_local_pat_no ON patients(clinic_patient_no)');

    await db.execute('''
      CREATE TABLE IF NOT EXISTS patient_contacts (
        id TEXT PRIMARY KEY,
        patient_id TEXT NOT NULL,
        name TEXT NOT NULL,
        relationship TEXT NOT NULL,
        phone TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS patient_allergies (
        id TEXT PRIMARY KEY,
        patient_id TEXT NOT NULL,
        allergen_name TEXT NOT NULL,
        severity TEXT NOT NULL,
        reaction_notes TEXT
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS appointments (
        id TEXT PRIMARY KEY,
        patient_id TEXT NOT NULL,
        doctor_id TEXT NOT NULL,
        scheduled_at TEXT NOT NULL,
        duration_minutes INTEGER NOT NULL DEFAULT 15,
        visit_type TEXT NOT NULL DEFAULT 'CLINIC',
        reason_for_visit TEXT,
        status TEXT NOT NULL DEFAULT 'PENDING_SYNC',
        queue_number INTEGER,
        version INTEGER NOT NULL DEFAULT 1,
        sync_status TEXT NOT NULL DEFAULT 'SYNCED'
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS clinical_encounters (
        id TEXT PRIMARY KEY,
        patient_id TEXT NOT NULL,
        doctor_id TEXT NOT NULL,
        appointment_id TEXT,
        encounter_at TEXT NOT NULL,
        chief_complaint TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'DRAFT',
        version INTEGER NOT NULL DEFAULT 1,
        sync_status TEXT NOT NULL DEFAULT 'SYNCED',
        payload_json TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS vital_signs (
        id TEXT PRIMARY KEY,
        encounter_id TEXT NOT NULL,
        payload_json TEXT NOT NULL,
        measured_at TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS medicines (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        generic_name TEXT NOT NULL,
        strength TEXT NOT NULL,
        formulation TEXT NOT NULL,
        unit TEXT NOT NULL,
        unit_price TEXT NOT NULL,
        stock_qty INTEGER NOT NULL DEFAULT 0,
        reorder_level INTEGER NOT NULL DEFAULT 10,
        payload_json TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS prescriptions (
        id TEXT PRIMARY KEY,
        patient_id TEXT NOT NULL,
        encounter_id TEXT NOT NULL,
        prescriber_id TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'DRAFT',
        version INTEGER NOT NULL DEFAULT 1,
        sync_status TEXT NOT NULL DEFAULT 'SYNCED',
        payload_json TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS outbox_events (
        id TEXT PRIMARY KEY,
        idempotency_key TEXT NOT NULL,
        entity_type TEXT NOT NULL,
        entity_id TEXT NOT NULL,
        operation TEXT NOT NULL,
        base_version INTEGER NOT NULL DEFAULT 0,
        payload_json TEXT NOT NULL,
        request_hash TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'PENDING',
        retry_count INTEGER NOT NULL DEFAULT 0,
        next_retry_at TEXT,
        error_message TEXT,
        conflict_server_snapshot_json TEXT,
        created_at TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_sync_metadata (
        meta_key TEXT PRIMARY KEY,
        meta_value TEXT NOT NULL
      )
    ''');
  }

  static String computeSha256(String input) {
    return sha256.convert(utf8.encode(input)).toString();
  }

  /// Single SQLite Transaction အတွင်း Entity နှင့် Outbox Event တစ်ပြိုင်နက် သိမ်းဆည်းခြင်း (FR-SYNC-003, TC-009)
  Future<SyncOutboxModel> savePatientWithOutbox(
    PatientModel patient, {
    String operation = 'UPSERT',
    int baseVersion = 0,
  }) async {
    final db = await database;
    final payloadJson = jsonEncode(patient.toJson());
    final outbox = SyncOutboxModel(
      id: _uuid.v4(),
      idempotencyKey: _uuid.v4(),
      entityType: 'PATIENT',
      entityId: patient.id,
      operation: operation,
      baseVersion: baseVersion,
      payloadJson: payloadJson,
      requestHash: computeSha256(payloadJson),
      status: 'PENDING',
      createdAt: DateTime.now().toUtc(),
    );

    await db.transaction((txn) async {
      await _upsertPatientRecord(
        txn,
        patient,
        syncStatus: 'PENDING_SYNC',
        replaceRelations: patient.allergies.isNotEmpty || patient.contacts.isNotEmpty,
      );
      await txn.insert('outbox_events', outbox.toDbMap());
    });
    return outbox;
  }

  /// Single Transaction: Appointment + Outbox
  Future<SyncOutboxModel> saveAppointmentWithOutbox(
    AppointmentModel appt, {
    int baseVersion = 0,
  }) async {
    final db = await database;
    final payloadJson = jsonEncode(appt.toJson());
    final outbox = SyncOutboxModel(
      id: _uuid.v4(),
      idempotencyKey: _uuid.v4(),
      entityType: 'APPOINTMENT',
      entityId: appt.id,
      operation: 'UPSERT',
      baseVersion: baseVersion,
      payloadJson: payloadJson,
      requestHash: computeSha256(payloadJson),
      status: 'PENDING',
      createdAt: DateTime.now().toUtc(),
    );
    await db.transaction((txn) async {
      await txn.insert(
        'appointments',
        {
          'id': appt.id,
          'patient_id': appt.patientId,
          'doctor_id': appt.doctorId,
          'scheduled_at': appt.scheduledAt.toUtc().toIso8601String(),
          'duration_minutes': appt.durationMinutes,
          'visit_type': appt.visitType,
          'reason_for_visit': appt.reasonForVisit,
          'status': 'PENDING_SYNC',
          'queue_number': appt.queueNumber,
          'version': appt.version,
          'sync_status': 'PENDING_SYNC',
        },
        conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
      );
      await txn.insert('outbox_events', outbox.toDbMap());
    });
    return outbox;
  }

  /// Single Transaction: Encounter Draft + Outbox (FR-EMR-014)
  Future<SyncOutboxModel> saveEncounterWithOutbox(
    EncounterModel encounter, {
    int baseVersion = 0,
  }) async {
    final db = await database;
    final payloadJson = jsonEncode(encounter.toJson());
    final outbox = SyncOutboxModel(
      id: _uuid.v4(),
      idempotencyKey: _uuid.v4(),
      entityType: 'CLINICAL_ENCOUNTER',
      entityId: encounter.id,
      operation: 'UPSERT',
      baseVersion: baseVersion,
      payloadJson: payloadJson,
      requestHash: computeSha256(payloadJson),
      status: 'PENDING',
      createdAt: DateTime.now().toUtc(),
    );
    await db.transaction((txn) async {
      await txn.insert(
        'clinical_encounters',
        {
          'id': encounter.id,
          'patient_id': encounter.patientId,
          'doctor_id': encounter.doctorId,
          'appointment_id': encounter.appointmentId,
          'encounter_at': encounter.encounterAt.toUtc().toIso8601String(),
          'chief_complaint': encounter.chiefComplaint,
          'status': encounter.status,
          'version': encounter.version,
          'sync_status': 'PENDING_SYNC',
          'payload_json': payloadJson,
        },
        conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
      );
      await txn.insert('outbox_events', outbox.toDbMap());
    });
    return outbox;
  }

  /// Single Transaction: Vital Signs + Outbox
  Future<SyncOutboxModel> saveVitalsWithOutbox(VitalSignModel vital) async {
    final db = await database;
    final payloadJson = jsonEncode(vital.toJson());
    final outbox = SyncOutboxModel(
      id: _uuid.v4(),
      idempotencyKey: _uuid.v4(),
      entityType: 'VITAL_SIGN',
      entityId: vital.id,
      operation: 'UPSERT',
      baseVersion: 0,
      payloadJson: payloadJson,
      requestHash: computeSha256(payloadJson),
      status: 'PENDING',
      createdAt: DateTime.now().toUtc(),
    );
    await db.transaction((txn) async {
      await txn.insert(
        'vital_signs',
        {
          'id': vital.id,
          'encounter_id': vital.encounterId,
          'payload_json': payloadJson,
          'measured_at': vital.measuredAt.toUtc().toIso8601String(),
        },
        conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
      );
      await txn.insert('outbox_events', outbox.toDbMap());
    });
    return outbox;
  }

  /// Single Transaction: Offline Prescription Draft + Outbox (`PENDING_SYNC` only - FR-RX-008)
  Future<SyncOutboxModel> savePrescriptionDraftWithOutbox(PrescriptionModel rx) async {
    final db = await database;
    final payloadJson = jsonEncode(rx.toJson());
    final outbox = SyncOutboxModel(
      id: _uuid.v4(),
      idempotencyKey: _uuid.v4(),
      entityType: 'PRESCRIPTION',
      entityId: rx.id,
      operation: 'UPSERT',
      baseVersion: 0,
      payloadJson: payloadJson,
      requestHash: computeSha256(payloadJson),
      status: 'PENDING',
      createdAt: DateTime.now().toUtc(),
    );
    await db.transaction((txn) async {
      await txn.insert(
        'prescriptions',
        {
          'id': rx.id,
          'patient_id': rx.patientId,
          'encounter_id': rx.encounterId,
          'prescriber_id': rx.prescriberId,
          'status': 'PENDING_SYNC',
          'version': rx.version,
          'sync_status': 'PENDING_SYNC',
          'payload_json': payloadJson,
        },
        conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
      );
      await txn.insert('outbox_events', outbox.toDbMap());
    });
    return outbox;
  }

  Future<void> _upsertPatientRecord(
    DatabaseExecutor executor,
    PatientModel pat, {
    required String syncStatus,
    bool replaceRelations = false,
  }) async {
    await executor.insert(
      'patients',
      {
        'id': pat.id,
        'user_id': pat.userId,
        'clinic_patient_no': pat.clinicPatientNo,
        'full_name': pat.fullName,
        'dob': pat.dob,
        'gender': pat.gender,
        'phone': pat.phone,
        'address': pat.address,
        'blood_type': pat.bloodType,
        'version': pat.version,
        'is_deleted': pat.isDeleted ? 1 : 0,
        'sync_status': syncStatus,
        'updated_at': DateTime.now().toUtc().toIso8601String(),
      },
      conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
    );
    if (replaceRelations || pat.allergies.isNotEmpty) {
      await executor.delete(
        'patient_allergies',
        where: 'patient_id = ?',
        whereArgs: [pat.id],
      );
      for (final allergy in pat.allergies) {
        await executor.insert(
          'patient_allergies',
          {
            'id': allergy.id.isEmpty ? _uuid.v4() : allergy.id,
            'patient_id': pat.id,
            'allergen_name': allergy.allergenName,
            'severity': allergy.severity,
            'reaction_notes': allergy.reactionNotes,
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      }
    }
    if (replaceRelations || pat.contacts.isNotEmpty) {
      await executor.delete(
        'patient_contacts',
        where: 'patient_id = ?',
        whereArgs: [pat.id],
      );
      for (final contact in pat.contacts) {
        await executor.insert(
          'patient_contacts',
          {
            'id': contact.id.isEmpty ? _uuid.v4() : contact.id,
            'patient_id': pat.id,
            'name': contact.name,
            'relationship': contact.relationship,
            'phone': contact.phone,
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      }
    }
  }

  Future<void> cacheServerPatients(
    List<PatientModel> patients, {
    bool replaceRelations = false,
  }) async {
    final db = await database;
    await db.transaction((txn) async {
      for (final pat in patients) {
        await _upsertPatientRecord(
          txn,
          pat,
          syncStatus: 'SYNCED',
          replaceRelations: replaceRelations,
        );
      }
    });
  }

  /// Indexed Local Patient Search (`<= 50 ms` p95 - NFR-PERF-001, FR-PAT-006)
  Future<List<PatientModel>> searchLocalPatients({String? query}) async {
    final db = await database;
    final List<Map<String, Object?>> rows;
    if (query == null || query.trim().isEmpty) {
      rows = await db.query(
        'patients',
        where: 'is_deleted = 0',
        orderBy: 'updated_at DESC',
        limit: 100,
      );
    } else {
      final pattern = '%${query.trim()}%';
      rows = await db.query(
        'patients',
        where:
            'is_deleted = 0 AND (full_name LIKE ? OR phone LIKE ? OR clinic_patient_no LIKE ?)',
        whereArgs: [pattern, pattern, pattern],
        orderBy: 'full_name ASC',
        limit: 100,
      );
    }
    final result = <PatientModel>[];
    for (final row in rows) {
      final allergiesRows = await db.query(
        'patient_allergies',
        where: 'patient_id = ?',
        whereArgs: [row['id']],
      );
      final contactRows = await db.query(
        'patient_contacts',
        where: 'patient_id = ?',
        whereArgs: [row['id']],
      );
      result.add(
        PatientModel(
          id: row['id'] as String,
          userId: row['user_id'] as String?,
          clinicPatientNo: row['clinic_patient_no'] as String,
          fullName: row['full_name'] as String,
          dob: row['dob'] as String,
          gender: row['gender'] as String,
          phone: row['phone'] as String,
          address: row['address'] as String?,
          bloodType: row['blood_type'] as String?,
          version: row['version'] as int,
          isDeleted: (row['is_deleted'] as int) == 1,
          syncStatus: row['sync_status'] as String,
          contacts: contactRows
              .map(
                (c) => PatientContactModel(
                  id: c['id'] as String,
                  name: c['name'] as String,
                  relationship: c['relationship'] as String,
                  phone: c['phone'] as String,
                ),
              )
              .toList(),
          allergies: allergiesRows
              .map(
                (a) => PatientAllergyModel(
                  id: a['id'] as String,
                  allergenName: a['allergen_name'] as String,
                  severity: a['severity'] as String,
                  reactionNotes: a['reaction_notes'] as String?,
                ),
              )
              .toList(),
        ),
      );
    }
    return result;
  }

  Future<void> cacheServerAppointments(List<AppointmentModel> appts) async {
    final db = await database;
    await db.transaction((txn) async {
      for (final appt in appts) {
        await txn.insert(
          'appointments',
          {
            'id': appt.id,
            'patient_id': appt.patientId,
            'doctor_id': appt.doctorId,
            'scheduled_at': appt.scheduledAt.toUtc().toIso8601String(),
            'duration_minutes': appt.durationMinutes,
            'visit_type': appt.visitType,
            'reason_for_visit': appt.reasonForVisit,
            'status': appt.status,
            'queue_number': appt.queueNumber,
            'version': appt.version,
            'sync_status': 'SYNCED',
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      }
    });
  }

  Future<List<AppointmentModel>> getLocalAppointments({
    String? patientId,
    bool queueOnly = false,
  }) async {
    final db = await database;
    final whereParts = <String>[];
    final whereArgs = <Object?>[];
    if (patientId != null && patientId.isNotEmpty) {
      whereParts.add('patient_id = ?');
      whereArgs.add(patientId);
    }
    if (queueOnly) {
      whereParts.add("status IN ('BOOKED', 'CHECKED_IN', 'IN_PROGRESS', 'PENDING_SYNC')");
    }
    final rows = await db.query(
      'appointments',
      where: whereParts.isEmpty ? null : whereParts.join(' AND '),
      whereArgs: whereArgs.isEmpty ? null : whereArgs,
      orderBy: 'scheduled_at ASC',
    );
    return rows
        .map(
          (r) => AppointmentModel(
            id: r['id'] as String,
            patientId: r['patient_id'] as String,
            doctorId: r['doctor_id'] as String,
            scheduledAt: DateTime.parse(r['scheduled_at'] as String),
            durationMinutes: r['duration_minutes'] as int,
            visitType: r['visit_type'] as String,
            reasonForVisit: r['reason_for_visit'] as String?,
            status: r['status'] as String,
            queueNumber: r['queue_number'] as int?,
            version: r['version'] as int,
            syncStatus: r['sync_status'] as String,
          ),
        )
        .toList();
  }

  Future<void> cacheServerEncounters(List<EncounterModel> encounters) async {
    final db = await database;
    await db.transaction((txn) async {
      for (final enc in encounters) {
        await txn.insert(
          'clinical_encounters',
          {
            'id': enc.id,
            'patient_id': enc.patientId,
            'doctor_id': enc.doctorId,
            'appointment_id': enc.appointmentId,
            'encounter_at': enc.encounterAt.toUtc().toIso8601String(),
            'chief_complaint': enc.chiefComplaint,
            'status': enc.status,
            'version': enc.version,
            'sync_status': 'SYNCED',
            'payload_json': jsonEncode(enc.toCacheJson()),
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      }
    });
  }

  Future<List<EncounterModel>> getLocalEncounters(String patientId) async {
    final db = await database;
    final rows = await db.query(
      'clinical_encounters',
      where: 'patient_id = ?',
      whereArgs: [patientId],
      orderBy: 'encounter_at DESC',
    );
    final result = <EncounterModel>[];
    for (final r in rows) {
      final decoded = Map<String, dynamic>.from(
        jsonDecode(r['payload_json'] as String) as Map,
      );
      decoded['sync_status'] = r['sync_status'];
      final existingVitals = ((decoded['vitals'] as List?) ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
      final seenVitalIds = existingVitals
          .map((v) => v['id']?.toString())
          .whereType<String>()
          .toSet();
      final localVitalRows = await db.query(
        'vital_signs',
        where: 'encounter_id = ?',
        whereArgs: [r['id']],
        orderBy: 'measured_at DESC',
      );
      for (final vr in localVitalRows) {
        if (seenVitalIds.add(vr['id'] as String)) {
          existingVitals.add(
            Map<String, dynamic>.from(jsonDecode(vr['payload_json'] as String) as Map),
          );
        }
      }
      decoded['vitals'] = existingVitals;
      result.add(EncounterModel.fromJson(decoded));
    }
    return result;
  }

  Future<void> cacheServerPrescriptions(List<PrescriptionModel> rxs) async {
    final db = await database;
    await db.transaction((txn) async {
      for (final rx in rxs) {
        await txn.insert(
          'prescriptions',
          {
            'id': rx.id,
            'patient_id': rx.patientId,
            'encounter_id': rx.encounterId,
            'prescriber_id': rx.prescriberId,
            'status': rx.status,
            'version': rx.version,
            'sync_status': 'SYNCED',
            'payload_json': jsonEncode(rx.toCacheJson()),
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      }
    });
  }

  Future<List<PrescriptionModel>> getLocalPrescriptions(String patientId) async {
    final db = await database;
    final rows = await db.query(
      'prescriptions',
      where: 'patient_id = ?',
      whereArgs: [patientId],
      orderBy: 'rowid DESC',
    );
    return rows.map((r) {
      final decoded = Map<String, dynamic>.from(
        jsonDecode(r['payload_json'] as String) as Map,
      );
      decoded['status'] = r['status'];
      decoded['sync_status'] = r['sync_status'];
      decoded['version'] = r['version'];
      return PrescriptionModel.fromJson(decoded);
    }).toList();
  }

  /// Apply incremental sync pull deltas across clinical tables inside one transaction (FR-SYNC-010).
  Future<void> applySyncPullChanges(List<Map<String, dynamic>> changes) async {
    if (changes.isEmpty) return;
    final db = await database;
    await db.transaction((txn) async {
      for (final ch in changes) {
        await _applyChangeInTxn(txn, ch);
      }
    });
  }

  /// Apply server conflict snapshot or version override when user accepts server version (FR-SYNC-009).
  Future<void> applyServerConflictSnapshot({
    required String entityType,
    required String entityId,
    String? conflictSnapshotJson,
    int? serverVersion,
  }) async {
    final db = await database;
    await db.transaction((txn) async {
      if (conflictSnapshotJson != null && conflictSnapshotJson.trim().isNotEmpty) {
        final decoded = jsonDecode(conflictSnapshotJson);
        if (decoded is Map) {
          final snap = Map<String, dynamic>.from(decoded);
          if (serverVersion != null && snap['version'] == null) {
            snap['version'] = serverVersion;
          }
          await _applyChangeInTxn(txn, {
            'entity_type': entityType,
            'entity_id': entityId,
            'is_deleted': snap['is_deleted'] == true,
            'payload_snapshot': snap,
          });
          return;
        }
      }
      final table = _tableForEntityType(entityType);
      if (table != null) {
        await txn.update(
          table,
          {
            'sync_status': 'SYNCED',
            'version': ?serverVersion,
          },
          where: 'id = ?',
          whereArgs: [entityId],
        );
      }
    });
  }

  String? _tableForEntityType(String entityType) {
    return switch (entityType) {
      'PATIENT' => 'patients',
      'APPOINTMENT' => 'appointments',
      'CLINICAL_ENCOUNTER' => 'clinical_encounters',
      'PRESCRIPTION' => 'prescriptions',
      _ => null,
    };
  }

  Future<void> _applyChangeInTxn(
    DatabaseExecutor executor,
    Map<String, dynamic> ch,
  ) async {
    final entityType = ch['entity_type']?.toString();
    final entityId = ch['entity_id']?.toString();
    if (entityType == null || entityId == null || entityId.isEmpty) return;

    final isDeleted = ch['is_deleted'] == true;
    final rawSnap = ch['payload_snapshot'];
    final snap = rawSnap is Map ? Map<String, dynamic>.from(rawSnap) : <String, dynamic>{};

    switch (entityType) {
      case 'PATIENT':
        final existingRows = await executor.query(
          'patients',
          where: 'id = ?',
          whereArgs: [entityId],
        );
        final existing = existingRows.isNotEmpty ? existingRows.first : null;
        if (existing == null && isDeleted && snap['full_name'] == null) {
          return;
        }
        final existingAllergies = existing == null
            ? const <PatientAllergyModel>[]
            : (await executor.query(
                'patient_allergies',
                where: 'patient_id = ?',
                whereArgs: [entityId],
              ))
                .map(
                  (a) => PatientAllergyModel(
                    id: a['id'] as String,
                    allergenName: a['allergen_name'] as String,
                    severity: a['severity'] as String,
                    reactionNotes: a['reaction_notes'] as String?,
                  ),
                )
                .toList();
        final existingContacts = existing == null
            ? const <PatientContactModel>[]
            : (await executor.query(
                'patient_contacts',
                where: 'patient_id = ?',
                whereArgs: [entityId],
              ))
                .map(
                  (c) => PatientContactModel(
                    id: c['id'] as String,
                    name: c['name'] as String,
                    relationship: c['relationship'] as String,
                    phone: c['phone'] as String,
                  ),
                )
                .toList();
        final mergedPatient = PatientModel(
          id: entityId,
          userId: snap.containsKey('user_id')
              ? snap['user_id'] as String?
              : existing?['user_id'] as String?,
          clinicPatientNo: (snap['clinic_patient_no'] as String?) ??
              (existing?['clinic_patient_no'] as String?) ??
              'OFFLINE-DRAFT',
          fullName: (snap['full_name'] as String?) ??
              (existing?['full_name'] as String?) ??
              '',
          dob: (snap['dob'] as String?) ?? (existing?['dob'] as String?) ?? '',
          gender: (snap['gender'] as String?) ??
              (existing?['gender'] as String?) ??
              'UNSPECIFIED',
          phone: (snap['phone'] as String?) ?? (existing?['phone'] as String?) ?? '',
          address: snap.containsKey('address')
              ? snap['address'] as String?
              : existing?['address'] as String?,
          bloodType: snap.containsKey('blood_type')
              ? snap['blood_type'] as String?
              : existing?['blood_type'] as String?,
          version: (snap['version'] as int?) ??
              (ch['version'] as int?) ??
              (existing?['version'] as int?) ??
              1,
          isDeleted: isDeleted,
          syncStatus: 'SYNCED',
          allergies: snap['allergies'] is List
              ? (snap['allergies'] as List)
                  .map((e) => PatientAllergyModel.fromJson(Map<String, dynamic>.from(e as Map)))
                  .toList()
              : existingAllergies,
          contacts: snap['contacts'] is List
              ? (snap['contacts'] as List)
                  .map((e) => PatientContactModel.fromJson(Map<String, dynamic>.from(e as Map)))
                  .toList()
              : existingContacts,
        );
        await _upsertPatientRecord(
          executor,
          mergedPatient,
          syncStatus: 'SYNCED',
          replaceRelations: snap['allergies'] is List || snap['contacts'] is List,
        );
      case 'APPOINTMENT':
        if (isDeleted) {
          await executor.delete('appointments', where: 'id = ?', whereArgs: [entityId]);
          return;
        }
        final existingRows = await executor.query(
          'appointments',
          where: 'id = ?',
          whereArgs: [entityId],
        );
        final existing = existingRows.isNotEmpty ? existingRows.first : null;
        final patientId = (snap['patient_id'] as String?) ?? (existing?['patient_id'] as String?);
        final doctorId = (snap['doctor_id'] as String?) ?? (existing?['doctor_id'] as String?);
        final scheduledAt =
            (snap['scheduled_at'] as String?) ?? (existing?['scheduled_at'] as String?);
        if (patientId == null || doctorId == null || scheduledAt == null) return;
        await executor.insert(
          'appointments',
          {
            'id': entityId,
            'patient_id': patientId,
            'doctor_id': doctorId,
            'scheduled_at': DateTime.parse(scheduledAt).toUtc().toIso8601String(),
            'duration_minutes':
                (snap['duration_minutes'] as int?) ?? (existing?['duration_minutes'] as int?) ?? 15,
            'visit_type':
                (snap['visit_type'] as String?) ?? (existing?['visit_type'] as String?) ?? 'CLINIC',
            'reason_for_visit': snap.containsKey('reason_for_visit')
                ? snap['reason_for_visit'] as String?
                : existing?['reason_for_visit'] as String?,
            'status': (snap['status'] as String?) ?? (existing?['status'] as String?) ?? 'BOOKED',
            'queue_number': snap.containsKey('queue_number')
                ? snap['queue_number'] as int?
                : existing?['queue_number'] as int?,
            'version': (snap['version'] as int?) ??
                (ch['version'] as int?) ??
                (existing?['version'] as int?) ??
                1,
            'sync_status': 'SYNCED',
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      case 'CLINICAL_ENCOUNTER':
        if (isDeleted) {
          await executor.delete('clinical_encounters', where: 'id = ?', whereArgs: [entityId]);
          return;
        }
        final existingRows = await executor.query(
          'clinical_encounters',
          where: 'id = ?',
          whereArgs: [entityId],
        );
        final existing = existingRows.isNotEmpty ? existingRows.first : null;
        final decoded = existing != null
            ? Map<String, dynamic>.from(jsonDecode(existing['payload_json'] as String) as Map)
            : <String, dynamic>{};
        decoded.addAll(snap);
        decoded['id'] = entityId;
        decoded['sync_status'] = 'SYNCED';
        final patientId = (decoded['patient_id'] as String?) ?? (existing?['patient_id'] as String?);
        final doctorId = (decoded['doctor_id'] as String?) ?? (existing?['doctor_id'] as String?);
        if (patientId == null || doctorId == null) return;
        final encounterAt = (decoded['encounter_at'] as String?) ??
            (existing?['encounter_at'] as String?) ??
            (ch['changed_at'] as String?) ??
            DateTime.now().toUtc().toIso8601String();
        decoded['encounter_at'] = encounterAt;
        final chiefComplaint = (decoded['chief_complaint'] as String?) ??
            (existing?['chief_complaint'] as String?) ??
            '';
        final status = (decoded['status'] as String?) ?? (existing?['status'] as String?) ?? 'DRAFT';
        final version = (decoded['version'] as int?) ??
            (ch['version'] as int?) ??
            (existing?['version'] as int?) ??
            1;
        await executor.insert(
          'clinical_encounters',
          {
            'id': entityId,
            'patient_id': patientId,
            'doctor_id': doctorId,
            'appointment_id': decoded['appointment_id'] as String? ?? existing?['appointment_id'] as String?,
            'encounter_at': encounterAt,
            'chief_complaint': chiefComplaint,
            'status': status,
            'version': version,
            'sync_status': 'SYNCED',
            'payload_json': jsonEncode(decoded),
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      case 'PRESCRIPTION':
        if (isDeleted) {
          await executor.delete('prescriptions', where: 'id = ?', whereArgs: [entityId]);
          return;
        }
        final existingRows = await executor.query(
          'prescriptions',
          where: 'id = ?',
          whereArgs: [entityId],
        );
        final existing = existingRows.isNotEmpty ? existingRows.first : null;
        final decoded = existing != null
            ? Map<String, dynamic>.from(jsonDecode(existing['payload_json'] as String) as Map)
            : <String, dynamic>{};
        decoded.addAll(snap);
        decoded['id'] = entityId;
        decoded['sync_status'] = 'SYNCED';
        final patientId = (decoded['patient_id'] as String?) ?? (existing?['patient_id'] as String?);
        final encounterId =
            (decoded['encounter_id'] as String?) ?? (existing?['encounter_id'] as String?);
        if (patientId == null || encounterId == null) return;
        final prescriberId =
            (decoded['prescriber_id'] as String?) ?? (existing?['prescriber_id'] as String?) ?? '';
        final status = (decoded['status'] as String?) ?? (existing?['status'] as String?) ?? 'DRAFT';
        final version = (decoded['version'] as int?) ??
            (ch['version'] as int?) ??
            (existing?['version'] as int?) ??
            1;
        await executor.insert(
          'prescriptions',
          {
            'id': entityId,
            'patient_id': patientId,
            'encounter_id': encounterId,
            'prescriber_id': prescriberId,
            'status': status,
            'version': version,
            'sync_status': 'SYNCED',
            'payload_json': jsonEncode(decoded),
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
    }
  }

  Future<void> cacheMedicines(List<MedicineModel> meds) async {
    final db = await database;
    await db.transaction((txn) async {
      for (final m in meds) {
        await txn.insert(
          'medicines',
          {
            'id': m.id,
            'name': m.name,
            'generic_name': m.genericName,
            'strength': m.strength,
            'formulation': m.formulation,
            'unit': m.unit,
            'unit_price': m.unitPrice,
            'stock_qty': m.stockQty,
            'reorder_level': m.reorderLevel,
            'payload_json': jsonEncode({
              'id': m.id,
              'name': m.name,
              'generic_name': m.genericName,
              'strength': m.strength,
              'formulation': m.formulation,
              'unit': m.unit,
              'unit_price': m.unitPrice,
              'stock_qty': m.stockQty,
              'reorder_level': m.reorderLevel,
              'low_stock_alert': m.lowStockAlert,
            }),
          },
          conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
        );
      }
    });
  }

  Future<List<MedicineModel>> getLocalMedicines() async {
    final db = await database;
    final rows = await db.query('medicines', orderBy: 'name ASC');
    return rows
        .map(
          (r) => MedicineModel.fromJson(
            Map<String, dynamic>.from(jsonDecode(r['payload_json'] as String) as Map),
          ),
        )
        .toList();
  }

  /// Pending Outbox Events (Crash-safe recovery - NFR-REL-001, TC-009)
  Future<List<SyncOutboxModel>> getOutboxEvents({String? statusFilter}) async {
    final db = await database;
    final rows = statusFilter == null
        ? await db.query('outbox_events', orderBy: 'created_at ASC')
        : await db.query(
            'outbox_events',
            where: 'status = ?',
            whereArgs: [statusFilter],
            orderBy: 'created_at ASC',
          );
    return rows.map((r) => SyncOutboxModel.fromDbMap(Map<String, dynamic>.from(r))).toList();
  }

  Future<void> updateOutboxStatus({
    required String outboxId,
    required String status,
    int? retryCount,
    DateTime? nextRetryAt,
    String? errorMessage,
    String? conflictSnapshotJson,
    int? serverVersion,
  }) async {
    final db = await database;
    await db.update(
      'outbox_events',
      {
        'status': status,
        'retry_count': ?retryCount,
        'next_retry_at': nextRetryAt?.toUtc().toIso8601String(),
        'error_message': ?errorMessage,
        'conflict_server_snapshot_json': ?conflictSnapshotJson,
      },
      where: 'id = ?',
      whereArgs: [outboxId],
    );
    if (status == 'SYNCED' && serverVersion != null) {
      final rows = await db.query('outbox_events', where: 'id = ?', whereArgs: [outboxId]);
      if (rows.isNotEmpty) {
        final entityType = rows.first['entity_type'] as String;
        final entityId = rows.first['entity_id'] as String;
        final table = switch (entityType) {
          'PATIENT' => 'patients',
          'APPOINTMENT' => 'appointments',
          'CLINICAL_ENCOUNTER' => 'clinical_encounters',
          'PRESCRIPTION' => 'prescriptions',
          _ => null,
        };
        if (table != null) {
          await db.update(
            table,
            {'sync_status': 'SYNCED', 'version': serverVersion},
            where: 'id = ?',
            whereArgs: [entityId],
          );
        }
      }
    }
  }

  Future<int> getClinicChangeCursor() async {
    final db = await database;
    final rows = await db.query(
      'local_sync_metadata',
      where: 'meta_key = ?',
      whereArgs: ['clinic_change_cursor'],
    );
    if (rows.isEmpty) return 0;
    return int.tryParse(rows.first['meta_value'] as String) ?? 0;
  }

  Future<void> setClinicChangeCursor(int cursor) async {
    final db = await database;
    await db.insert(
      'local_sync_metadata',
      {'meta_key': 'clinic_change_cursor', 'meta_value': cursor.toString()},
      conflictAlgorithm: sqlcipher.ConflictAlgorithm.replace,
    );
  }

  /// Logout တွင် Clinical Cache အားလုံး ရှင်းလင်းခြင်း (FR-AUTH-006)
  Future<void> clearClinicalCache() async {
    final db = await database;
    await db.transaction((txn) async {
      for (final table in const [
        'patients',
        'patient_contacts',
        'patient_allergies',
        'appointments',
        'clinical_encounters',
        'vital_signs',
        'medicines',
        'prescriptions',
        'outbox_events',
        'local_sync_metadata',
      ]) {
        await txn.delete(table);
      }
    });
  }

  Future<void> close() async {
    await _db?.close();
    _db = null;
  }
}
