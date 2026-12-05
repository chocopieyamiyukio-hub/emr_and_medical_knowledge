import 'package:dio/dio.dart';
import 'package:uuid/uuid.dart';

import '../constants/api_endpoints.dart';
import '../models/appointment_model.dart';
import '../services/clinical_db_service.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';

/// Appointments, Waiting Queue နှင့် Tele-Health Session Repository (FR-APT, FR-TELE)။
class AppointmentRepository {
  AppointmentRepository({
    required this._dioClient,
    required this._clinicalDb,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final ClinicalDbService _clinicalDb;
  final ConnectivityService _connectivity;
  final Uuid _uuid = const Uuid();

  Future<List<AppointmentModel>> listAppointments({
    String? patientId,
    bool queueOnly = false,
  }) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.appointments,
          queryParameters: {
            'patient_id': ?patientId,
            if (queueOnly) 'queue_only': true,
          },
        );
        final list = (res.data ?? const [])
            .map((e) => AppointmentModel.fromJson(Map<String, dynamic>.from(e as Map)))
            .toList();
        await _clinicalDb.cacheServerAppointments(list);
        return list;
      } on DioException catch (e) {
        if (e.response?.statusCode == 403) throw _dioClient.parseError(e);
      }
    }
    return _clinicalDb.getLocalAppointments(
      patientId: patientId,
      queueOnly: queueOnly,
    );
  }

  Future<AppointmentModel> createAppointment({
    required String patientId,
    required String doctorId,
    required DateTime scheduledAt,
    int durationMinutes = 15,
    String visitType = 'CLINIC',
    String? reasonForVisit,
  }) async {
    final apptId = _uuid.v4();
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.post<Map<String, dynamic>>(
          ApiEndpoints.appointments,
          data: {
            'id': apptId,
            'patient_id': patientId,
            'doctor_id': doctorId,
            'scheduled_at': scheduledAt.toUtc().toIso8601String(),
            'duration_minutes': durationMinutes,
            'visit_type': visitType,
            if (reasonForVisit != null && reasonForVisit.isNotEmpty)
              'reason_for_visit': reasonForVisit,
          },
        );
        final created = AppointmentModel.fromJson(res.data!);
        await _clinicalDb.cacheServerAppointments([created]);
        return created;
      } on DioException catch (e) {
        if (e.response?.statusCode != null &&
            e.response!.statusCode! >= 400 &&
            e.response!.statusCode! < 500) {
          throw _dioClient.parseError(e);
        }
      }
    }

    // Offline တွင် PENDING_SYNC မှတ်သားပြီး Meeting link မထုတ်ပေးသေးပါ (Section 2.4, FR-APT-008)
    final offlineAppt = AppointmentModel(
      id: apptId,
      patientId: patientId,
      doctorId: doctorId,
      scheduledAt: scheduledAt,
      durationMinutes: durationMinutes,
      visitType: visitType,
      reasonForVisit: reasonForVisit,
      status: 'PENDING_SYNC',
      syncStatus: 'PENDING_SYNC',
    );
    await _clinicalDb.saveAppointmentWithOutbox(offlineAppt, baseVersion: 0);
    return offlineAppt;
  }

  Future<AppointmentModel> transitionStatus(String appointmentId, String nextStatus) async {
    try {
      final res = await _dioClient.client.patch<Map<String, dynamic>>(
        ApiEndpoints.appointmentStatus(appointmentId),
        data: {'status': nextStatus},
      );
      final updated = AppointmentModel.fromJson(res.data!);
      await _clinicalDb.cacheServerAppointments([updated]);
      return updated;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<TelehealthSessionModel> getOrCreateTelehealthSession(String appointmentId) async {
    if (!await _connectivity.isOnline()) {
      throw ApiException(
        statusCode: 503,
        code: 'OFFLINE_TELEHEALTH_UNAVAILABLE',
        message: 'Tele-Health ဗီဒီယိုဆွေးနွေးမှုအတွက် အင်တာနက်ချိတ်ဆက်မှု လိုအပ်ပါသည်။',
      );
    }
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.telehealthSessions,
        data: {'appointment_id': appointmentId},
      );
      return TelehealthSessionModel.fromJson(res.data!);
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }
}
