import 'package:equatable/equatable.dart';

/// Appointment & Waiting Queue Events (FR-APT, FR-TELE)။
sealed class AppointmentEvent extends Equatable {
  const AppointmentEvent();
  @override
  List<Object?> get props => [];
}

class AppointmentsLoaded extends AppointmentEvent {
  const AppointmentsLoaded({this.patientId, this.queueOnly = false});
  final String? patientId;
  final bool queueOnly;
  @override
  List<Object?> get props => [patientId, queueOnly];
}

class AppointmentBooked extends AppointmentEvent {
  const AppointmentBooked({
    required this.patientId,
    required this.doctorId,
    required this.scheduledAt,
    this.durationMinutes = 15,
    this.visitType = 'CLINIC',
    this.reasonForVisit,
  });
  final String patientId;
  final String doctorId;
  final DateTime scheduledAt;
  final int durationMinutes;
  final String visitType;
  final String? reasonForVisit;
}

class AppointmentStatusChanged extends AppointmentEvent {
  const AppointmentStatusChanged({
    required this.appointmentId,
    required this.nextStatus,
  });
  final String appointmentId;
  final String nextStatus;
  @override
  List<Object?> get props => [appointmentId, nextStatus];
}
