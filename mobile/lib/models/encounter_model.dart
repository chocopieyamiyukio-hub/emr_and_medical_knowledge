import 'package:equatable/equatable.dart';

/// Vital Signs နှင့် Derived BMI (kg/m²) Model (Section 4.4.1)။
class VitalSignModel extends Equatable {
  const VitalSignModel({
    required this.id,
    required this.encounterId,
    this.bpSystolic,
    this.bpDiastolic,
    this.heartRate,
    this.temperatureC,
    this.respiratoryRate,
    this.spo2Pct,
    this.weightKg,
    this.heightCm,
    this.derivedBmi,
    this.isBmiDerived = true,
    this.notes,
    required this.measuredAt,
  });

  final String id;
  final String encounterId;
  final int? bpSystolic;
  final int? bpDiastolic;
  final int? heartRate;
  final double? temperatureC;
  final int? respiratoryRate;
  final int? spo2Pct;
  final double? weightKg;
  final double? heightCm;
  final double? derivedBmi;
  final bool isBmiDerived;
  final String? notes;
  final DateTime measuredAt;

  /// Client-side Derived BMI တွက်ချက်ခြင်း (Section 4.4.1)
  static double? computeDerivedBmi(double? weightKg, double? heightCm) {
    if (weightKg == null || heightCm == null || heightCm <= 0) return null;
    final hMeters = heightCm / 100.0;
    return double.parse((weightKg / (hMeters * hMeters)).toStringAsFixed(2));
  }

  factory VitalSignModel.fromJson(Map<String, dynamic> json) {
    double? toD(dynamic v) => v == null ? null : double.tryParse(v.toString());
    return VitalSignModel(
      id: (json['id'] as String?) ?? '',
      encounterId: (json['encounter_id'] as String?) ?? '',
      bpSystolic: json['bp_systolic'] as int?,
      bpDiastolic: json['bp_diastolic'] as int?,
      heartRate: json['heart_rate'] as int?,
      temperatureC: toD(json['temperature_c']),
      respiratoryRate: json['respiratory_rate'] as int?,
      spo2Pct: json['spo2_pct'] as int?,
      weightKg: toD(json['weight_kg']),
      heightCm: toD(json['height_cm']),
      derivedBmi: toD(json['derived_bmi']),
      isBmiDerived: (json['is_bmi_derived'] as bool?) ?? true,
      notes: json['notes'] as String?,
      measuredAt: json['measured_at'] != null
          ? DateTime.parse(json['measured_at'] as String)
          : DateTime.now().toUtc(),
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'encounter_id': encounterId,
        if (bpSystolic != null) 'bp_systolic': bpSystolic,
        if (bpDiastolic != null) 'bp_diastolic': bpDiastolic,
        if (heartRate != null) 'heart_rate': heartRate,
        if (temperatureC != null) 'temperature_c': temperatureC,
        if (respiratoryRate != null) 'respiratory_rate': respiratoryRate,
        if (spo2Pct != null) 'spo2_pct': spo2Pct,
        if (weightKg != null) 'weight_kg': weightKg,
        if (heightCm != null) 'height_cm': heightCm,
        if (notes != null) 'notes': notes,
        'measured_at': measuredAt.toUtc().toIso8601String(),
      };

  /// Full serialization for local SQLite caching including server-derived BMI.
  Map<String, dynamic> toCacheJson() => {
        ...toJson(),
        if (derivedBmi != null) 'derived_bmi': derivedBmi,
        'is_bmi_derived': isBmiDerived,
      };

  @override
  List<Object?> get props => [
        id,
        encounterId,
        bpSystolic,
        bpDiastolic,
        heartRate,
        temperatureC,
        respiratoryRate,
        spo2Pct,
        weightKg,
        heightCm,
        derivedBmi,
      ];
}

/// Clinical Encounter (SOAP Notes, Diagnoses, Amendments, Allergy Banner) Model (FR-EMR)။
class EncounterModel extends Equatable {
  const EncounterModel({
    required this.id,
    required this.patientId,
    required this.doctorId,
    this.appointmentId,
    required this.encounterAt,
    required this.chiefComplaint,
    this.status = 'DRAFT',
    this.version = 1,
    this.syncStatus = 'SYNCED',
    this.vitals = const [],
    this.notes = const [],
    this.diagnoses = const [],
    this.treatmentPlans = const [],
    this.amendments = const [],
    this.patientAllergies = const [],
  });

  final String id;
  final String patientId;
  final String doctorId;
  final String? appointmentId;
  final DateTime encounterAt;
  final String chiefComplaint;
  final String status;
  final int version;
  final String syncStatus;
  final List<VitalSignModel> vitals;
  final List<Map<String, dynamic>> notes;
  final List<Map<String, dynamic>> diagnoses;
  final List<Map<String, dynamic>> treatmentPlans;
  final List<Map<String, dynamic>> amendments;
  final List<String> patientAllergies;

  factory EncounterModel.fromJson(Map<String, dynamic> json) {
    return EncounterModel(
      id: json['id'] as String,
      patientId: json['patient_id'] as String,
      doctorId: json['doctor_id'] as String,
      appointmentId: json['appointment_id'] as String?,
      encounterAt: json['encounter_at'] != null
          ? DateTime.parse(json['encounter_at'] as String)
          : DateTime.now().toUtc(),
      chiefComplaint: (json['chief_complaint'] as String?) ?? '',
      status: (json['status'] as String?) ?? 'DRAFT',
      version: (json['version'] as int?) ?? 1,
      syncStatus: (json['sync_status'] as String?) ?? 'SYNCED',
      vitals: ((json['vitals'] as List?) ?? const [])
          .map((e) => VitalSignModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
      notes: ((json['notes'] as List?) ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList(),
      diagnoses: ((json['diagnoses'] as List?) ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList(),
      treatmentPlans: ((json['treatment_plans'] as List?) ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList(),
      amendments: ((json['amendments'] as List?) ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList(),
      patientAllergies: List<String>.from((json['patient_allergies'] as List?) ?? const []),
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'patient_id': patientId,
        'doctor_id': doctorId,
        'appointment_id': appointmentId,
        'encounter_at': encounterAt.toUtc().toIso8601String(),
        'chief_complaint': chiefComplaint,
        'status': status,
        'version': version,
      };

  /// Full serialization for offline SQLite encounter cache.
  Map<String, dynamic> toCacheJson() => {
        ...toJson(),
        'sync_status': syncStatus,
        'vitals': vitals.map((v) => v.toCacheJson()).toList(),
        'notes': notes,
        'diagnoses': diagnoses,
        'treatment_plans': treatmentPlans,
        'amendments': amendments,
        'patient_allergies': patientAllergies,
      };

  @override
  List<Object?> get props => [
        id,
        patientId,
        doctorId,
        chiefComplaint,
        status,
        version,
        syncStatus,
        vitals,
        notes,
        diagnoses,
        amendments,
      ];
}
