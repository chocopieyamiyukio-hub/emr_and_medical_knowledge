import 'package:equatable/equatable.dart';

/// ဆေးဝါး Batch နှင့် သက်တမ်းကုန်ဆုံးရက် Model (FR-PHARM-006)။
class MedicineBatchModel extends Equatable {
  const MedicineBatchModel({
    required this.id,
    required this.medicineId,
    required this.batchNumber,
    required this.expiryDate,
    required this.batchQty,
    this.isExpired = false,
  });

  final String id;
  final String medicineId;
  final String batchNumber;
  final String expiryDate;
  final int batchQty;
  final bool isExpired;

  factory MedicineBatchModel.fromJson(Map<String, dynamic> json) {
    return MedicineBatchModel(
      id: json['id'] as String,
      medicineId: json['medicine_id'] as String,
      batchNumber: (json['batch_number'] as String?) ?? '',
      expiryDate: (json['expiry_date'] as String?) ?? '',
      batchQty: (json['batch_qty'] as int?) ?? 0,
      isExpired: (json['is_expired'] as bool?) ?? false,
    );
  }

  @override
  List<Object?> get props => [id, medicineId, batchNumber, expiryDate, batchQty, isExpired];
}

/// ဆေးဆိုင် Catalog နှင့် Stock Model (`NUMERIC(12,2)` unit_price) (FR-PHARM-001..005)။
class MedicineModel extends Equatable {
  const MedicineModel({
    required this.id,
    required this.name,
    required this.genericName,
    required this.strength,
    required this.formulation,
    required this.unit,
    required this.unitPrice,
    required this.stockQty,
    required this.reorderLevel,
    this.lowStockAlert = false,
    this.batches = const [],
  });

  final String id;
  final String name;
  final String genericName;
  final String strength;
  final String formulation;
  final String unit;
  final String unitPrice;
  final int stockQty;
  final int reorderLevel;
  final bool lowStockAlert;
  final List<MedicineBatchModel> batches;

  factory MedicineModel.fromJson(Map<String, dynamic> json) {
    return MedicineModel(
      id: json['id'] as String,
      name: (json['name'] as String?) ?? '',
      genericName: (json['generic_name'] as String?) ?? '',
      strength: (json['strength'] as String?) ?? '',
      formulation: (json['formulation'] as String?) ?? '',
      unit: (json['unit'] as String?) ?? 'tablet',
      unitPrice: json['unit_price'].toString(),
      stockQty: (json['stock_qty'] as int?) ?? 0,
      reorderLevel: (json['reorder_level'] as int?) ?? 10,
      lowStockAlert: (json['low_stock_alert'] as bool?) ?? false,
      batches: ((json['batches'] as List?) ?? const [])
          .map((e) => MedicineBatchModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
    );
  }

  @override
  List<Object?> get props => [id, name, genericName, strength, unitPrice, stockQty, lowStockAlert, batches];
}
