import 'package:equatable/equatable.dart';

import '../../models/prescription_model.dart';

/// Prescription Cubit States (Allergy Cross-Check Warning & ACID Dispense Feedback)။
sealed class PrescriptionState extends Equatable {
  const PrescriptionState();
  @override
  List<Object?> get props => [];
}

class PrescriptionInitial extends PrescriptionState {
  const PrescriptionInitial();
}

class PrescriptionLoading extends PrescriptionState {
  const PrescriptionLoading();
}

class PrescriptionLoaded extends PrescriptionState {
  const PrescriptionLoaded(this.prescriptions, {this.noticeMessage});
  final List<PrescriptionModel> prescriptions;
  final String? noticeMessage;
  @override
  List<Object?> get props => [prescriptions, noticeMessage];
}

class PrescriptionError extends PrescriptionState {
  const PrescriptionError(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
