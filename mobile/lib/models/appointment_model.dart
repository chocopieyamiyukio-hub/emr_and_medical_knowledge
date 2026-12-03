import 'package:equatable/equatable.dart';

/// Tele-Health Session နှင့် Emergency Care Guidance Model (FR-TELE)။
class TelehealthSessionModel extends Equatable {
  const TelehealthSessionModel({
    required this.id,
    required this.appointmentId,
    required this.providerName,
    required this.meetingUrl,
    required this.status,
    required this.connectivityNotice,
    required this.emergencyGuidance,
  });

  final String id;
  final String appointmentId;
  final String providerName;
  final String meetingUrl;
  final String status;
  final String connectivityNotice;
  final String emergencyGuidance;

  factory TelehealthSessionModel.fromJson(Map<String, dynamic> json) {
    return TelehealthSessionModel(
      id: json['id'] as String,
      appointmentId: json['appointment_id'] as String,
      providerName: (json['provider_name'] as String?) ?? 'Jitsi',
      meetingUrl: (json['meeting_url'] as String?) ?? '',
      status: (json['status'] as String?) ?? 'SCHEDULED',
      connectivityNotice: (json['connectivity_notice'] as String?) ?? '',
      emergencyGuidance: (json['emergency_guidance'] as String?) ?? '',
    );
  }

  @override
  List<Object?> get props => [
        id,
        appointmentId,
        providerName,
        meetingUrl,
        status,
        connectivityNotice,
        emergencyGuidance,
      ];
}

/// ရက်ချိန်းနှင့် Clinic Waiting Queue Model (FR-APT-001..008)။
class AppointmentModel extends Equatable {
  const AppointmentModel({
    required this.id,
    required this.patientId,
    required this.doctorId,
    required this.scheduledAt,
    this.durationMinutes = 15,
    this.visitType = 'CLINIC',
    this.reasonForVisit,
    this.status = 'BOOKED',
    this.queueNumber,
    this.version = 1,
    this.syncStatus = 'SYNCED',
  });

  final String id;
  final String patientId;
  final String doctorId;
  final DateTime scheduledAt;
  final int durationMinutes;
  final String visitType;
  final String? reasonForVisit;
  final String status;
  final int? queueNumber;
  final int version;
  final String syncStatus;

  factory AppointmentModel.fromJson(Map<String, dynamic> json) {
    return AppointmentModel(
      id: json['id'] as String,
      patientId: json['patient_id'] as String,
      doctorId: json['doctor_id'] as String,
      scheduledAt: DateTime.parse(json['scheduled_at'] as String),
      durationMinutes: (json['duration_minutes'] as int?) ?? 15,
      visitType: (json['visit_type'] as String?) ?? 'CLINIC',
      reasonForVisit: json['reason_for_visit'] as String?,
      status: (json['status'] as String?) ?? 'BOOKED',
      queueNumber: json['queue_number'] as int?,
      version: (json['version'] as int?) ?? 1,
      syncStatus: (json['sync_status'] as String?) ?? 'SYNCED',
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'patient_id': patientId,
        'doctor_id': doctorId,
        'scheduled_at': scheduledAt.toUtc().toIso8601String(),
        'duration_minutes': durationMinutes,
        'visit_type': visitType,
        'reason_for_visit': reasonForVisit,
        'status': status,
        'queue_number': queueNumber,
        'version': version,
      };

  @override
  List<Object?> get props => [
        id,
        patientId,
        doctorId,
        scheduledAt,
        durationMinutes,
        visitType,
        status,
        queueNumber,
        version,
        syncStatus,
      ];
}
