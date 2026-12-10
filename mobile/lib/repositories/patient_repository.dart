import 'package:dio/dio.dart';
import 'package:uuid/uuid.dart';

import '../constants/api_endpoints.dart';
import '../models/patient_model.dart';
import '../services/clinical_db_service.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';

/// Patient Management Repository (Offline SQLCipher + Transactional Outbox + Online REST API)။
class PatientRepository {
  PatientRepository({
    required this._dioClient,
    required this._clinicalDb,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final ClinicalDbService _clinicalDb;
  final ConnectivityService _connectivity;
  final Uuid _uuid = const Uuid();

  Future<List<PatientModel>> searchPatients({String? query}) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.patients,
          queryParameters: {
            if (query != null && query.trim().isNotEmpty) 'q': query.trim(),
          },
        );
        final list = (res.data ?? const [])
            .map((e) => PatientModel.fromJson(Map<String, dynamic>.from(e as Map)))
            .toList();
        await _clinicalDb.cacheServerPatients(list);
        return list;
      } catch (_) {
        // Fallback to local indexed SQLite cache
      }
    }
    return _clinicalDb.searchLocalPatients(query: query);
  }

  Future<PatientModel> getMyPatientProfile() async {
    try {
      final res = await _dioClient.client.get<Map<String, dynamic>>(
        ApiEndpoints.patientsMe,
      );
      final pat = PatientModel.fromJson(res.data!);
      await _clinicalDb.cacheServerPatients([pat], replaceRelations: true);
      return pat;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<PatientModel> getPatientDetail(String patientId) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<Map<String, dynamic>>(
          ApiEndpoints.patientById(patientId),
        );
        final pat = PatientModel.fromJson(res.data!);
        await _clinicalDb.cacheServerPatients([pat], replaceRelations: true);
        return pat;
      } on DioException catch (e) {
        if (e.response?.statusCode == 403 || e.response?.statusCode == 404) {
          throw _dioClient.parseError(e);
        }
      }
    }
    final local = await _clinicalDb.searchLocalPatients();
    return local.firstWhere(
      (p) => p.id == patientId,
      orElse: () => throw StateError('Patient not found offline'),
    );
  }

  /// Offline-First UUIDv4 Patient Registration (TC-001, FR-PAT-001..008)
  Future<PatientModel> registerPatient({
    required String fullName,
    required String dob,
    required String gender,
    required String phone,
    String? address,
    String? bloodType,
    List<PatientAllergyModel> allergies = const [],
  }) async {
    final generatedId = _uuid.v4();
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.post<Map<String, dynamic>>(
          ApiEndpoints.patients,
          data: {
            'id': generatedId,
            'full_name': fullName.trim(),
            'dob': dob,
            'gender': gender,
            'phone': phone.trim(),
            if (address != null && address.trim().isNotEmpty) 'address': address.trim(),
            if (bloodType != null && bloodType.trim().isNotEmpty) 'blood_type': bloodType,
            'allergies': allergies
                .map(
                  (a) => {
                    'allergen_name': a.allergenName,
                    'severity': a.severity,
                    if (a.reactionNotes != null) 'reaction_notes': a.reactionNotes,
                  },
                )
                .toList(),
          },
        );
        final saved = PatientModel.fromJson(res.data!);
        await _clinicalDb.cacheServerPatients([saved], replaceRelations: true);
        return saved;
      } on DioException catch (e) {
        if (e.response?.statusCode != null && e.response!.statusCode! >= 400 && e.response!.statusCode! < 500) {
          throw _dioClient.parseError(e);
        }
      }
    }

    final offlinePatient = PatientModel(
      id: generatedId,
      clinicPatientNo: 'PENDING-${generatedId.substring(0, 6).toUpperCase()}',
      fullName: fullName.trim(),
      dob: dob,
      gender: gender,
      phone: phone.trim(),
      address: address?.trim(),
      bloodType: bloodType,
      version: 1,
      syncStatus: 'PENDING_SYNC',
      allergies: allergies,
    );
    await _clinicalDb.savePatientWithOutbox(offlinePatient, baseVersion: 0);
    return offlinePatient;
  }

  Future<List<Map<String, dynamic>>> fetchDuplicates() async {
    try {
      final res = await _dioClient.client.get<List<dynamic>>(
        ApiEndpoints.patientDuplicates,
      );
      return (res.data ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<PatientModel> mergePatients({
    required String sourcePatientId,
    required String targetPatientId,
    required String reason,
  }) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.patientMerge,
        data: {
          'source_patient_id': sourcePatientId,
          'target_patient_id': targetPatientId,
          'reason': reason,
        },
      );
      final merged = PatientModel.fromJson(res.data!);
      await _clinicalDb.cacheServerPatients([merged], replaceRelations: true);
      return merged;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  /// လူနာမှတ်တမ်းကို Portal User Account (Email) နှင့် ချိတ်ဆက်ခြင်း (FR-PAT-009)
  Future<PatientModel> linkPatientUser({
    required String patientId,
    required String email,
  }) async {
    try {
      final res = await _dioClient.client.patch<Map<String, dynamic>>(
        ApiEndpoints.patientLinkUser(patientId),
        data: {'email': email.trim().toLowerCase()},
      );
      final linked = PatientModel.fromJson(res.data!);
      await _clinicalDb.cacheServerPatients([linked], replaceRelations: true);
      return linked;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }
}
