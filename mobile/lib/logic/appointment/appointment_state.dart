import 'package:equatable/equatable.dart';

import '../../models/appointment_model.dart';

/// Appointment & Queue States။
sealed class AppointmentState extends Equatable {
  const AppointmentState();
  @override
  List<Object?> get props => [];
}

class AppointmentInitial extends AppointmentState {
  const AppointmentInitial();
}

class AppointmentLoading extends AppointmentState {
  const AppointmentLoading();
}

class AppointmentListState extends AppointmentState {
  const AppointmentListState(this.appointments, {this.noticeMessage});
  final List<AppointmentModel> appointments;
  final String? noticeMessage;
  @override
  List<Object?> get props => [appointments, noticeMessage];
}

class AppointmentError extends AppointmentState {
  const AppointmentError(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
