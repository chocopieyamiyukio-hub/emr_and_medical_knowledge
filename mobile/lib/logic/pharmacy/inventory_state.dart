import 'package:equatable/equatable.dart';

import '../../models/medicine_model.dart';

/// Medicine Catalog နှင့် Inventory Batches Cubit States (FR-PHARM)။
sealed class InventoryState extends Equatable {
  const InventoryState();
  @override
  List<Object?> get props => [];
}

class InventoryInitial extends InventoryState {
  const InventoryInitial();
}

class InventoryLoading extends InventoryState {
  const InventoryLoading();
}

class InventoryLoaded extends InventoryState {
  const InventoryLoaded(this.medicines, {this.noticeMessage});
  final List<MedicineModel> medicines;
  final String? noticeMessage;
  @override
  List<Object?> get props => [medicines, noticeMessage];
}

class InventoryError extends InventoryState {
  const InventoryError(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
