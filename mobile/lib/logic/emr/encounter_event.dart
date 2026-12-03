import 'package:equatable/equatable.dart';

/// Clinical Encounter, Vitals Range Validation, SOAP, Diagnosis & Amendments Events (FR-EMR)။
sealed class EncounterEvent extends Equatable {
  const EncounterEvent();
  @override
  List<Object?> get props => [];
}

class PatientEncountersRequested extends EncounterEvent {
  const PatientEncountersRequested(this.patientId);
  final String patientId;
  @override
  List<Object?> get props => [patientId];
}

class EncounterCreated extends EncounterEvent {
  const EncounterCreated({
    required this.patientId,
    required this.doctorId,
    this.appointmentId,
    required this.chiefComplaint,
  });
  final String patientId;
  final String doctorId;
  final String? appointmentId;
  final String chiefComplaint;
}

class VitalSignsSubmitted extends EncounterEvent {
  const VitalSignsSubmitted({
    required this.encounterId,
    required this.patientId,
    this.bpSystolic,
    this.bpDiastolic,
    this.heartRate,
    this.temperatureC,
    this.respiratoryRate,
    this.spo2Pct,
    this.weightKg,
    this.heightCm,
    this.notes,
  });
  final String encounterId;
  final String patientId;
  final int? bpSystolic;
  final int? bpDiastolic;
  final int? heartRate;
  final double? temperatureC;
  final int? respiratoryRate;
  final int? spo2Pct;
  final double? weightKg;
  final double? heightCm;
  final String? notes;
}

class ClinicalNoteSubmitted extends EncounterEvent {
  const ClinicalNoteSubmitted({
    required this.encounterId,
    required this.patientId,
    required this.noteType,
    required this.content,
  });
  final String encounterId;
  final String patientId;
  final String noteType;
  final String content;
}

class DiagnosisSubmitted extends EncounterEvent {
  const DiagnosisSubmitted({
    required this.encounterId,
    required this.patientId,
    this.icd10Code,
    required this.description,
    this.treatmentPlan,
    this.followUpInstructions,
    this.finalize = false,
  });
  final String encounterId;
  final String patientId;
  final String? icd10Code;
  final String description;
  final String? treatmentPlan;
  final String? followUpInstructions;
  final bool finalize;
}

class EncounterAmended extends EncounterEvent {
  const EncounterAmended({
    required this.encounterId,
    required this.patientId,
    required this.baseVersion,
    required this.reason,
    this.diagnosisDescription,
    this.treatmentPlan,
  });
  final String encounterId;
  final String patientId;
  final int baseVersion;
  final String reason;
  final String? diagnosisDescription;
  final String? treatmentPlan;
}
