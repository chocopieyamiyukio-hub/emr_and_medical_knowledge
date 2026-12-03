import 'package:equatable/equatable.dart';

import '../../models/patient_model.dart';

/// Patient Management Events (FR-PAT-001..009)။
sealed class PatientEvent extends Equatable {
  const PatientEvent();
  @override
  List<Object?> get props => [];
}

class PatientsSearched extends PatientEvent {
  const PatientsSearched({this.query});
  final String? query;
  @override
  List<Object?> get props => [query];
}

class PatientRegistered extends PatientEvent {
  const PatientRegistered({
    required this.fullName,
    required this.dob,
    required this.gender,
    required this.phone,
    this.address,
    this.bloodType,
    this.allergies = const [],
  });
  final String fullName;
  final String dob;
  final String gender;
  final String phone;
  final String? address;
  final String? bloodType;
  final List<PatientAllergyModel> allergies;
}

class MyPatientProfileRequested extends PatientEvent {
  const MyPatientProfileRequested();
}
