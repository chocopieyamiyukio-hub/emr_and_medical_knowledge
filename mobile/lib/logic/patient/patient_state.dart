import 'package:equatable/equatable.dart';

import '../../models/patient_model.dart';

/// Patient Management States (Duplicate Warning & Sync Status ပါဝင်သည်)။
sealed class PatientState extends Equatable {
  const PatientState();
  @override
  List<Object?> get props => [];
}

class PatientInitial extends PatientState {
  const PatientInitial();
}

class PatientLoading extends PatientState {
  const PatientLoading();
}

class PatientListLoaded extends PatientState {
  const PatientListLoaded({
    required this.patients,
    this.lastCreatedPatient,
    this.duplicateWarningMessage,
  });
  final List<PatientModel> patients;
  final PatientModel? lastCreatedPatient;
  final String? duplicateWarningMessage;
  @override
  List<Object?> get props => [patients, lastCreatedPatient, duplicateWarningMessage];
}

class PatientError extends PatientState {
  const PatientError(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
