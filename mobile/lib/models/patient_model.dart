import 'package:equatable/equatable.dart';

/// လူနာ အရေးပေါ်ဆက်သွယ်ရမည့်သူ Model။
class PatientContactModel extends Equatable {
  const PatientContactModel({
    required this.id,
    required this.name,
    required this.relationship,
    required this.phone,
  });

  final String id;
  final String name;
  final String relationship;
  final String phone;

  factory PatientContactModel.fromJson(Map<String, dynamic> json) {
    return PatientContactModel(
      id: (json['id'] as String?) ?? '',
      name: (json['name'] as String?) ?? '',
      relationship: (json['relationship'] as String?) ?? '',
      phone: (json['phone'] as String?) ?? '',
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'name': name,
        'relationship': relationship,
        'phone': phone,
      };

  @override
  List<Object?> get props => [id, name, relationship, phone];
}

/// လူနာ၏ ဓာတ်မတည့်မှု (Allergy) Model။
class PatientAllergyModel extends Equatable {
  const PatientAllergyModel({
    required this.id,
    required this.allergenName,
    required this.severity,
    this.reactionNotes,
  });

  final String id;
  final String allergenName;
  final String severity;
  final String? reactionNotes;

  factory PatientAllergyModel.fromJson(Map<String, dynamic> json) {
    return PatientAllergyModel(
      id: (json['id'] as String?) ?? '',
      allergenName: (json['allergen_name'] as String?) ?? '',
      severity: (json['severity'] as String?) ?? 'MODERATE',
      reactionNotes: json['reaction_notes'] as String?,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'allergen_name': allergenName,
        'severity': severity,
        'reaction_notes': reactionNotes,
      };

  @override
  List<Object?> get props => [id, allergenName, severity, reactionNotes];
}

/// Duplicate ဖြစ်နိုင်သော လူနာမှတ်တမ်း သတိပေးချက် Model (FR-PAT-008)။
class DuplicateCandidateModel extends Equatable {
  const DuplicateCandidateModel({
    required this.patientId,
    required this.clinicPatientNo,
    required this.fullName,
    required this.dob,
    required this.phone,
    required this.matchReason,
  });

  final String patientId;
  final String clinicPatientNo;
  final String fullName;
  final String dob;
  final String phone;
  final String matchReason;

  factory DuplicateCandidateModel.fromJson(Map<String, dynamic> json) {
    return DuplicateCandidateModel(
      patientId: (json['patient_id'] as String?) ?? '',
      clinicPatientNo: (json['clinic_patient_no'] as String?) ?? '',
      fullName: (json['full_name'] as String?) ?? '',
      dob: (json['dob'] as String?) ?? '',
      phone: (json['phone'] as String?) ?? '',
      matchReason: (json['match_reason'] as String?) ?? '',
    );
  }

  @override
  List<Object?> get props => [patientId, clinicPatientNo, fullName, dob, phone, matchReason];
}

/// လူနာ Demographics နှင့် Offline Sync State Model (FR-PAT-001..009)။
class PatientModel extends Equatable {
  const PatientModel({
    required this.id,
    this.userId,
    required this.clinicPatientNo,
    required this.fullName,
    required this.dob,
    required this.gender,
    required this.phone,
    this.address,
    this.bloodType,
    this.version = 1,
    this.isDeleted = false,
    this.syncStatus = 'SYNCED',
    this.contacts = const [],
    this.allergies = const [],
    this.duplicateWarnings = const [],
  });

  final String id;
  final String? userId;
  final String clinicPatientNo;
  final String fullName;
  final String dob;
  final String gender;
  final String phone;
  final String? address;
  final String? bloodType;
  final int version;
  final bool isDeleted;
  final String syncStatus; // SYNCED, PENDING_SYNC, CONFLICT, FAILED_PERMANENT
  final List<PatientContactModel> contacts;
  final List<PatientAllergyModel> allergies;
  final List<DuplicateCandidateModel> duplicateWarnings;

  factory PatientModel.fromJson(Map<String, dynamic> json) {
    return PatientModel(
      id: json['id'] as String,
      userId: json['user_id'] as String?,
      clinicPatientNo: (json['clinic_patient_no'] as String?) ?? 'OFFLINE-DRAFT',
      fullName: (json['full_name'] as String?) ?? '',
      dob: (json['dob'] as String?) ?? '',
      gender: (json['gender'] as String?) ?? 'UNSPECIFIED',
      phone: (json['phone'] as String?) ?? '',
      address: json['address'] as String?,
      bloodType: json['blood_type'] as String?,
      version: (json['version'] as int?) ?? 1,
      isDeleted: (json['is_deleted'] as bool?) ?? false,
      syncStatus: (json['sync_status'] as String?) ?? 'SYNCED',
      contacts: ((json['contacts'] as List?) ?? const [])
          .map((e) => PatientContactModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
      allergies: ((json['allergies'] as List?) ?? const [])
          .map((e) => PatientAllergyModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
      duplicateWarnings: ((json['duplicate_warnings'] as List?) ?? const [])
          .map((e) => DuplicateCandidateModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'user_id': userId,
        'clinic_patient_no': clinicPatientNo,
        'full_name': fullName,
        'dob': dob,
        'gender': gender,
        'phone': phone,
        'address': address,
        'blood_type': bloodType,
        'version': version,
        'is_deleted': isDeleted,
        if (allergies.isNotEmpty)
          'allergies': allergies.map((a) => a.toJson()).toList(),
      };

  @override
  List<Object?> get props => [
        id,
        userId,
        clinicPatientNo,
        fullName,
        dob,
        gender,
        phone,
        address,
        bloodType,
        version,
        isDeleted,
        syncStatus,
        contacts,
        allergies,
      ];
}
