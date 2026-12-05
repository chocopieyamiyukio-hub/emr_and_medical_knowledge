import 'package:dio/dio.dart';
import 'package:uuid/uuid.dart';

import '../constants/api_endpoints.dart';
import '../models/encounter_model.dart';
import '../services/clinical_db_service.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';

/// Clinical Encounters, Vital Signs (Derived BMI), Notes, Diagnoses & Amendments Repository (FR-EMR)။
class EmrRepository {
  EmrRepository({
    required this._dioClient,
    required this._clinicalDb,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final ClinicalDbService _clinicalDb;
  final ConnectivityService _connectivity;
  final Uuid _uuid = const Uuid();

  Future<List<EncounterModel>> listPatientEncounters(String patientId) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.patientEncounters(patientId),
        );
        final list = (res.data ?? const [])
            .map((e) => EncounterModel.fromJson(Map<String, dynamic>.from(e as Map)))
            .toList();
        await _clinicalDb.cacheServerEncounters(list);
        return list;
      } on DioException catch (e) {
        if (e.response?.statusCode == 403) throw _dioClient.parseError(e);
      }
    }
    return _clinicalDb.getLocalEncounters(patientId);
  }

  Future<EncounterModel> createEncounter({
    required String patientId,
    required String doctorId,
    String? appointmentId,
    required String chiefComplaint,
  }) async {
    final encId = _uuid.v4();
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.post<Map<String, dynamic>>(
          ApiEndpoints.encounters,
          data: {
            'id': encId,
            'patient_id': patientId,
            'doctor_id': doctorId,
            'appointment_id': ?appointmentId,
            'chief_complaint': chiefComplaint.trim(),
          },
        );
        final created = EncounterModel.fromJson(res.data!);
        await _clinicalDb.cacheServerEncounters([created]);
        return created;
      } on DioException catch (e) {
        if (e.response?.statusCode != null &&
            e.response!.statusCode! >= 400 &&
            e.response!.statusCode! < 500) {
          throw _dioClient.parseError(e);
        }
      }
    }

    final draft = EncounterModel(
      id: encId,
      patientId: patientId,
      doctorId: doctorId,
      appointmentId: appointmentId,
      encounterAt: DateTime.now().toUtc(),
      chiefComplaint: chiefComplaint.trim(),
      status: 'DRAFT',
      syncStatus: 'PENDING_SYNC',
    );
    await _clinicalDb.saveEncounterWithOutbox(draft, baseVersion: 0);
    return draft;
  }

  Future<EncounterModel?> recordVitals({
    required String encounterId,
    int? bpSystolic,
    int? bpDiastolic,
    int? heartRate,
    double? temperatureC,
    int? respiratoryRate,
    int? spo2Pct,
    double? weightKg,
    double? heightCm,
    String? notes,
  }) async {
    final payload = <String, dynamic>{
      'bp_systolic': ?bpSystolic,
      'bp_diastolic': ?bpDiastolic,
      'heart_rate': ?heartRate,
      'temperature_c': ?temperatureC,
      'respiratory_rate': ?respiratoryRate,
      'spo2_pct': ?spo2Pct,
      'weight_kg': ?weightKg,
      'height_cm': ?heightCm,
      if (notes != null && notes.trim().isNotEmpty) 'notes': notes.trim(),
    };

    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.post<Map<String, dynamic>>(
          ApiEndpoints.encounterVitals(encounterId),
          data: payload,
        );
        final created = EncounterModel.fromJson(res.data!);
        await _clinicalDb.cacheServerEncounters([created]);
        return created;
      } on DioException catch (e) {
        if (e.response?.statusCode != null &&
            e.response!.statusCode! >= 400 &&
            e.response!.statusCode! < 500) {
          throw _dioClient.parseError(e);
        }
      }
    }

    final vital = VitalSignModel(
      id: _uuid.v4(),
      encounterId: encounterId,
      bpSystolic: bpSystolic,
      bpDiastolic: bpDiastolic,
      heartRate: heartRate,
      temperatureC: temperatureC,
      respiratoryRate: respiratoryRate,
      spo2Pct: spo2Pct,
      weightKg: weightKg,
      heightCm: heightCm,
      derivedBmi: VitalSignModel.computeDerivedBmi(weightKg, heightCm),
      notes: notes,
      measuredAt: DateTime.now().toUtc(),
    );
    await _clinicalDb.saveVitalsWithOutbox(vital);
    return null;
  }

  Future<EncounterModel> addNote({
    required String encounterId,
    required String noteType,
    required String content,
  }) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.encounterNotes(encounterId),
        data: {'note_type': noteType, 'content': content.trim()},
      );
      final updated = EncounterModel.fromJson(res.data!);
      await _clinicalDb.cacheServerEncounters([updated]);
      return updated;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<EncounterModel> addDiagnosisAndPlan({
    required String encounterId,
    String? icd10Code,
    required String description,
    String? assessment,
    String? treatmentPlan,
    String? followUpInstructions,
    bool finalize = false,
  }) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.encounterDiagnoses(encounterId),
        data: {
          if (icd10Code != null && icd10Code.isNotEmpty) 'icd10_code': icd10Code,
          'description': description.trim(),
          if (assessment != null && assessment.isNotEmpty) 'assessment': assessment,
          if (treatmentPlan != null && treatmentPlan.isNotEmpty)
            'treatment_plan': treatmentPlan,
          if (followUpInstructions != null && followUpInstructions.isNotEmpty)
            'follow_up_instructions': followUpInstructions,
          'finalize': finalize,
        },
      );
      final updated = EncounterModel.fromJson(res.data!);
      await _clinicalDb.cacheServerEncounters([updated]);
      return updated;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<EncounterModel> amendEncounter({
    required String encounterId,
    required int baseVersion,
    required String reason,
    String? diagnosisDescription,
    String? treatmentPlan,
  }) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.encounterAmendments(encounterId),
        data: {
          'base_version': baseVersion,
          'reason': reason.trim(),
          if (diagnosisDescription != null && diagnosisDescription.isNotEmpty)
            'diagnosis_description': diagnosisDescription,
          if (treatmentPlan != null && treatmentPlan.isNotEmpty)
            'treatment_plan': treatmentPlan,
        },
      );
      final updated = EncounterModel.fromJson(res.data!);
      await _clinicalDb.cacheServerEncounters([updated]);
      return updated;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }
}
