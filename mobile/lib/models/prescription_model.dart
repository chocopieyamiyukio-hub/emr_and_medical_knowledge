import 'package:equatable/equatable.dart';

/// ဆေးညွှန်းတွင်း ဆေးဝါးတစ်မျိုးစီ အသေးစိတ် Model (FR-RX-003)။
class PrescriptionItemModel extends Equatable {
  const PrescriptionItemModel({
    required this.medicineId,
    this.medicineName,
    required this.dosageInstructions,
    this.route = 'ORAL',
    required this.frequency,
    required this.durationDays,
    required this.quantity,
  });

  final String medicineId;
  final String? medicineName;
  final String dosageInstructions;
  final String route;
  final String frequency;
  final int durationDays;
  final int quantity;

  factory PrescriptionItemModel.fromJson(Map<String, dynamic> json) {
    return PrescriptionItemModel(
      medicineId: json['medicine_id'] as String,
      medicineName: json['medicine_name'] as String?,
      dosageInstructions: (json['dosage_instructions'] as String?) ?? '',
      route: (json['route'] as String?) ?? 'ORAL',
      frequency: (json['frequency'] as String?) ?? '',
      durationDays: (json['duration_days'] as int?) ?? 1,
      quantity: (json['quantity'] as int?) ?? 1,
    );
  }

  Map<String, dynamic> toJson() => {
        'medicine_id': medicineId,
        'dosage_instructions': dosageInstructions,
        'route': route,
        'frequency': frequency,
        'duration_days': durationDays,
        'quantity': quantity,
      };

  /// Full item payload for offline SQLite cache.
  Map<String, dynamic> toCacheJson() => {
        ...toJson(),
        if (medicineName != null) 'medicine_name': medicineName,
      };

  @override
  List<Object?> get props => [
        medicineId,
        medicineName,
        dosageInstructions,
        route,
        frequency,
        durationDays,
        quantity,
      ];
}

/// ဆရာဝန်ခွင့်ပြုသော ဆေးညွှန်း (Prescription) နှင့် Allergy Warnings Model (FR-RX, FR-EMR-009)။
class PrescriptionModel extends Equatable {
  const PrescriptionModel({
    required this.id,
    required this.patientId,
    required this.encounterId,
    required this.prescriberId,
    required this.status,
    this.allergyWarnings = const [],
    this.allergyDisclaimer = '',
    this.notes,
    this.version = 1,
    this.syncStatus = 'SYNCED',
    this.items = const [],
  });

  final String id;
  final String patientId;
  final String encounterId;
  final String prescriberId;
  final String status; // DRAFT, PENDING_SYNC, AUTHORIZED, DISPENSED, CANCELLED, REJECTED_INSUFFICIENT_STOCK
  final List<Map<String, dynamic>> allergyWarnings;
  final String allergyDisclaimer;
  final String? notes;
  final int version;
  final String syncStatus;
  final List<PrescriptionItemModel> items;

  factory PrescriptionModel.fromJson(Map<String, dynamic> json) {
    return PrescriptionModel(
      id: json['id'] as String,
      patientId: json['patient_id'] as String,
      encounterId: json['encounter_id'] as String,
      prescriberId: (json['prescriber_id'] as String?) ?? '',
      status: (json['status'] as String?) ?? 'DRAFT',
      allergyWarnings: ((json['allergy_warnings'] as List?) ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList(),
      allergyDisclaimer: (json['allergy_disclaimer'] as String?) ?? '',
      notes: json['notes'] as String?,
      version: (json['version'] as int?) ?? 1,
      syncStatus: (json['sync_status'] as String?) ?? 'SYNCED',
      items: ((json['items'] as List?) ?? const [])
          .map((e) => PrescriptionItemModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'patient_id': patientId,
        'encounter_id': encounterId,
        'prescriber_id': prescriberId,
        'status': status,
        'notes': notes,
        'version': version,
        'items': items.map((e) => e.toJson()).toList(),
      };

  /// Full prescription payload for offline SQLite cache including allergy warnings.
  Map<String, dynamic> toCacheJson() => {
        'id': id,
        'patient_id': patientId,
        'encounter_id': encounterId,
        'prescriber_id': prescriberId,
        'status': status,
        'notes': notes,
        'version': version,
        'sync_status': syncStatus,
        'allergy_warnings': allergyWarnings,
        'allergy_disclaimer': allergyDisclaimer,
        'items': items.map((e) => e.toCacheJson()).toList(),
      };

  @override
  List<Object?> get props => [id, patientId, encounterId, status, allergyWarnings, version, items];
}
