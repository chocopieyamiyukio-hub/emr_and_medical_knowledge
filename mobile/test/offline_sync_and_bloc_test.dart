import 'dart:convert';
import 'dart:io';

import 'package:bloc_test/bloc_test.dart';
import 'package:crypto/crypto.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mocktail/mocktail.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

import 'package:smart_clinic_emr/logic/ai_assistant/ai_chat_bloc.dart';
import 'package:smart_clinic_emr/logic/ai_assistant/ai_chat_event.dart';
import 'package:smart_clinic_emr/logic/ai_assistant/ai_chat_state.dart';
import 'package:smart_clinic_emr/logic/emr/encounter_bloc.dart';
import 'package:smart_clinic_emr/models/appointment_model.dart';
import 'package:smart_clinic_emr/models/encounter_model.dart';
import 'package:smart_clinic_emr/models/knowledge_model.dart';
import 'package:smart_clinic_emr/models/patient_model.dart';
import 'package:smart_clinic_emr/models/prescription_model.dart';
import 'package:smart_clinic_emr/models/sync_outbox_model.dart';
import 'package:smart_clinic_emr/repositories/ai_repository.dart';
import 'package:smart_clinic_emr/repositories/sync_repository.dart';
import 'package:smart_clinic_emr/services/clinical_db_service.dart';
import 'package:smart_clinic_emr/services/dio_client_service.dart';
import 'package:smart_clinic_emr/services/knowledge_db_service.dart';
import 'package:smart_clinic_emr/services/secure_storage_service.dart';

class _MockAiRepository extends Mock implements AiRepository {}

void main() {
  sqfliteFfiInit();

  test('TC-009 & TC-025: Offline Outbox survives DB close/reopen & Local Search <= 50ms', () async {
    final tmpDir = await Directory.systemTemp.createTemp('sc_emr_test_');
    final dbPath = '${tmpDir.path}/clinical_test.db';
    final sec = SecureStorageService(inMemoryFallback: {});

    final db1 = ClinicalDbService(
      secureStorage: sec,
      testDatabaseFactory: databaseFactoryFfi,
      customDbPath: dbPath,
    );

    final pat = const PatientModel(
      id: '11111111-1111-4111-8111-111111111111',
      clinicPatientNo: 'SC-OFF-001',
      fullName: 'ဒေါ်ခင်မေ',
      dob: '1988-04-12',
      gender: 'FEMALE',
      phone: '09777888999',
    );
    await db1.savePatientWithOutbox(pat, baseVersion: 0);
    await db1.close(); // Simulate app force-close / restart

    final db2 = ClinicalDbService(
      secureStorage: sec,
      testDatabaseFactory: databaseFactoryFfi,
      customDbPath: dbPath,
    );
    final pendingOutbox = await db2.getOutboxEvents(statusFilter: 'PENDING');
    expect(pendingOutbox.length, 1);
    expect(pendingOutbox.first.entityId, pat.id);

    final sw = Stopwatch()..start();
    final found = await db2.searchLocalPatients(query: 'ဒေါ်ခင်မေ');
    sw.stop();
    expect(found.length, 1);
    expect(sw.elapsedMilliseconds, lessThanOrEqualTo(50));

    await db2.close();
    await tmpDir.delete(recursive: true);
  });

  test('TC-012, TC-013 & TC-018: Offline Knowledge FTS5 Search, SHA-256 Verification & Withdrawal Purge',
      () async {
    final knowDb = KnowledgeDbService(testDatabaseFactory: databaseFactoryFfi);
    const body = {'overview': 'အဖျားရှိပါက ရေနှင့် ဓာတ်ဆားရည် များများသောက်ပါ။'};
    final article = KnowledgeArticleModel(
      articleId: 'art-1',
      versionId: 'ver-1',
      slug: 'fever-my',
      languageCode: 'my',
      versionNumber: 1,
      title: 'အဖျားနှင့် ရေဓာတ်ဖြည့်တင်းမှု',
      summary: 'ဓာတ်ဆားရည် သောက်သုံးနည်း ပညာပေး',
      bodyJson: body,
      contentHash: 'abc123',
      category: const KnowledgeCategoryModel(
        id: 'cat-1',
        slug: 'diseases',
        nameEn: 'Diseases',
        nameMy: 'ရောဂါများ',
      ),
      source: const KnowledgeSourceModel(
        id: 'src-1',
        organization: 'WHO',
        title: 'WHO Guide',
        licenseCode: 'CC-BY-4.0',
        attributionText: 'WHO',
      ),
    );

    await knowDb.cacheArticles([article]);
    final myResults = await knowDb.searchCachedArticles(query: 'ဓာတ်ဆားရည်', languageCode: 'my');
    expect(myResults.length, 1);
    expect(myResults.first.isCachedOffline, isTrue);

    expect(KnowledgeDbService.verifyHashMatches('invalid', 'raw'), isFalse);

    // Withdraw article -> immediately removed from local cache & search
    await knowDb.markArticleWithdrawn('art-1', versionId: 'ver-1');
    final afterWithdraw = await knowDb.searchCachedArticles(query: 'ဓာတ်ဆားရည်');
    expect(afterWithdraw, isEmpty);

    await knowDb.close();
  });

  test('TC-004: Derived BMI calculation & Vital Signs Clinical Bounds', () {
    expect(VitalSignModel.computeDerivedBmi(70.0, 175.0), 22.86);
    expect(EncounterBloc.validateVitalBounds(bpSystolic: 110, bpDiastolic: 120), isNotNull);
    expect(EncounterBloc.validateVitalBounds(temperatureC: 55.0), isNotNull);
    expect(EncounterBloc.validateVitalBounds(bpSystolic: 120, bpDiastolic: 80, temperatureC: 37.2), isNull);
  });

  blocTest<AiChatBloc, AiChatState>(
    'Section 2.4: AiChatBloc triggers offline fallback when offline',
    build: () {
      final repo = _MockAiRepository();
      when(() => repo.askAssistant(
            question: any(named: 'question'),
            conversationId: any(named: 'conversationId'),
            languageCode: any(named: 'languageCode'),
          )).thenThrow(
        ApiException(
          statusCode: 503,
          code: 'AI_OFFLINE_FALLBACK',
          message: 'Offline fallback triggered',
        ),
      );
      return AiChatBloc(aiRepository: repo);
    },
    act: (bloc) => bloc.add(const AiQuestionAsked(question: 'What is fever?', languageCode: 'en')),
    expect: () => [
      isA<AiChatState>().having((s) => s.isLoading, 'isLoading', isTrue),
      isA<AiChatState>()
          .having((s) => s.isLoading, 'isLoading', isFalse)
          .having((s) => s.offlineFallbackTriggered, 'offlineFallbackTriggered', isTrue),
    ],
  );

  test('Regression: ClinicalDbService caching, delta merge & Conflict snapshot resolution',
      () async {
    final tmpDir = await Directory.systemTemp.createTemp('sc_emr_delta_test_');
    final dbPath = '${tmpDir.path}/clinical_delta.db';
    final sec = SecureStorageService(inMemoryFallback: {});
    final db = ClinicalDbService(
      secureStorage: sec,
      testDatabaseFactory: databaseFactoryFfi,
      customDbPath: dbPath,
    );

    const patId = '22222222-2222-4222-8222-222222222222';
    const docId = '33333333-3333-4333-8333-333333333333';
    const apptId = '44444444-4444-4444-8444-444444444444';
    const encId = '55555555-5555-4555-8555-555555555555';
    const rxId = '66666666-6666-4666-8666-666666666666';

    final scheduled = DateTime.utc(2027, 1, 10, 9, 30);
    await db.cacheServerAppointments([
      AppointmentModel(
        id: apptId,
        patientId: patId,
        doctorId: docId,
        scheduledAt: scheduled,
        status: 'BOOKED',
      ),
      AppointmentModel(
        id: '44444444-4444-4444-8444-444444444445',
        patientId: patId,
        doctorId: docId,
        scheduledAt: scheduled.add(const Duration(hours: 1)),
        status: 'COMPLETED',
      ),
    ]);
    final queueAppts = await db.getLocalAppointments(patientId: patId, queueOnly: true);
    expect(queueAppts.length, 1);
    expect(queueAppts.first.id, apptId);

    // Partial APPOINTMENT pull delta without scheduled_at preserves existing scheduledAt
    await db.applySyncPullChanges([
      {
        'entity_type': 'APPOINTMENT',
        'entity_id': apptId,
        'is_deleted': false,
        'payload_snapshot': {
          'id': apptId,
          'patient_id': patId,
          'doctor_id': docId,
          'status': 'CHECKED_IN',
          'queue_number': 7,
          'version': 2,
        },
      },
    ]);
    final afterPullAppts = await db.getLocalAppointments(patientId: patId, queueOnly: true);
    expect(afterPullAppts.first.status, 'CHECKED_IN');
    expect(afterPullAppts.first.queueNumber, 7);
    expect(afterPullAppts.first.scheduledAt.toUtc(), scheduled);

    // Encounter cache preserves vitals even after partial pull snapshot update
    await db.cacheServerEncounters([
      EncounterModel(
        id: encId,
        patientId: patId,
        doctorId: docId,
        encounterAt: scheduled,
        chiefComplaint: 'Initial complaint',
        vitals: [
          VitalSignModel(
            id: 'v-1',
            encounterId: encId,
            bpSystolic: 120,
            bpDiastolic: 80,
            measuredAt: scheduled,
          ),
        ],
      ),
    ]);
    await db.applySyncPullChanges([
      {
        'entity_type': 'CLINICAL_ENCOUNTER',
        'entity_id': encId,
        'is_deleted': false,
        'payload_snapshot': {
          'id': encId,
          'patient_id': patId,
          'doctor_id': docId,
          'chief_complaint': 'Updated complaint',
          'status': 'FINALIZED',
          'version': 2,
        },
      },
    ]);
    final localEncs = await db.getLocalEncounters(patId);
    expect(localEncs.length, 1);
    expect(localEncs.first.status, 'FINALIZED');
    expect(localEncs.first.vitals.length, 1);

    // Prescription cache + Accept Server snapshot resolution
    await db.cacheServerPrescriptions([
      const PrescriptionModel(
        id: rxId,
        patientId: patId,
        encounterId: encId,
        prescriberId: docId,
        status: 'AUTHORIZED',
        allergyWarnings: [
          {'message': 'Allergy match: Penicillin'}
        ],
        items: [
          PrescriptionItemModel(
            medicineId: 'med-1',
            medicineName: 'Amoxicillin',
            dosageInstructions: '500mg',
            frequency: 'TID',
            durationDays: 5,
            quantity: 15,
          ),
        ],
      ),
    ]);
    final rxs = await db.getLocalPrescriptions(patId);
    expect(rxs.length, 1);
    expect(rxs.first.allergyWarnings.length, 1);
    expect(rxs.first.items.first.medicineName, 'Amoxicillin');

    await db.applyServerConflictSnapshot(
      entityType: 'PRESCRIPTION',
      entityId: rxId,
      conflictSnapshotJson: jsonEncode({
        'id': rxId,
        'patient_id': patId,
        'encounter_id': encId,
        'status': 'DISPENSED',
        'version': 3,
      }),
      serverVersion: 3,
    );
    final updatedRxs = await db.getLocalPrescriptions(patId);
    expect(updatedRxs.first.status, 'DISPENSED');
    expect(updatedRxs.first.version, 3);

    await db.close();
    await tmpDir.delete(recursive: true);
  });

  test('Regression: KnowledgeDbService canonical SHA-256 checksum & categorySlug filter', () async {
    final knowDb = KnowledgeDbService(testDatabaseFactory: databaseFactoryFfi);
    const body = {
      'zeta': 'နောက်ဆုံးအချက်',
      'alpha': {'nested': 'ဓာတ်ဆားရည် သောက်ပါ'},
    };
    const title = 'အဖျား စောင့်ရှောက်မှု';
    const summary = 'အကျဉ်းချုပ်';
    // Canonical JSON matches Python sort_keys=True, separators=(",", ":")
    const pythonCanonical =
        '{"body_json":{"alpha":{"nested":"ဓာတ်ဆားရည် သောက်ပါ"},"zeta":"နောက်ဆုံးအချက်"},"summary":"အကျဉ်းချုပ်","title":"အဖျား စောင့်ရှောက်မှု"}';
    final expectedHash = sha256.convert(utf8.encode(pythonCanonical)).toString();

    final validArticle = KnowledgeArticleModel(
      articleId: 'art-canon-1',
      versionId: 'ver-canon-1',
      slug: 'fever-canon',
      languageCode: 'my',
      versionNumber: 1,
      title: title,
      summary: summary,
      bodyJson: body,
      contentHash: expectedHash,
      category: const KnowledgeCategoryModel(
        id: 'cat-firstaid',
        slug: 'first-aid-emergency',
        nameEn: 'First Aid',
        nameMy: 'ရှေးဦးသူနာပြု',
      ),
      source: const KnowledgeSourceModel(
        id: 'src-who',
        organization: 'WHO',
        title: 'WHO First Aid',
        licenseCode: 'CC-BY-4.0',
        attributionText: 'WHO',
      ),
    );

    expect(KnowledgeDbService.verifyArticleChecksum(validArticle), isTrue);
    final tamperedArticle = KnowledgeArticleModel(
      articleId: validArticle.articleId,
      versionId: validArticle.versionId,
      slug: validArticle.slug,
      languageCode: validArticle.languageCode,
      versionNumber: validArticle.versionNumber,
      title: validArticle.title,
      summary: 'Tampered summary',
      bodyJson: validArticle.bodyJson,
      contentHash: validArticle.contentHash,
      category: validArticle.category,
      source: validArticle.source,
    );
    expect(KnowledgeDbService.verifyArticleChecksum(tamperedArticle), isFalse);

    await knowDb.cacheArticles([validArticle]);
    final matchedCat = await knowDb.searchCachedArticles(
      languageCode: 'my',
      categorySlug: 'first-aid-emergency',
    );
    expect(matchedCat.length, 1);
    final wrongCat = await knowDb.searchCachedArticles(
      languageCode: 'my',
      categorySlug: 'diseases-conditions',
    );
    expect(wrongCat, isEmpty);

    await knowDb.close();
  });

  test('Regression: SyncRepository batch idempotency key determinism & validation', () {
    final itemA = SyncOutboxModel(
      id: 'out-1',
      idempotencyKey: 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',
      entityType: 'PATIENT',
      entityId: '11111111-1111-4111-8111-111111111111',
      operation: 'UPSERT',
      baseVersion: 0,
      payloadJson: '{}',
      requestHash: 'h1',
      status: 'PENDING',
      createdAt: DateTime.utc(2026, 1, 1),
    );
    final itemB = SyncOutboxModel(
      id: 'out-2',
      idempotencyKey: 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',
      entityType: 'APPOINTMENT',
      entityId: '22222222-2222-4222-8222-222222222222',
      operation: 'UPSERT',
      baseVersion: 0,
      payloadJson: '{}',
      requestHash: 'h2',
      status: 'PENDING',
      createdAt: DateTime.utc(2026, 1, 1),
    );

    expect(
      SyncRepository.deriveBatchIdempotencyKey([itemA]),
      'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',
    );
    final batchAB1 = SyncRepository.deriveBatchIdempotencyKey([itemA, itemB]);
    final batchAB2 = SyncRepository.deriveBatchIdempotencyKey([itemA, itemB]);
    final batchBA = SyncRepository.deriveBatchIdempotencyKey([itemB, itemA]);
    expect(batchAB1, batchAB2);
    expect(batchAB1, isNot(batchBA));
    expect(
      RegExp(r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$')
          .hasMatch(batchAB1),
      isTrue,
    );
  });
}
