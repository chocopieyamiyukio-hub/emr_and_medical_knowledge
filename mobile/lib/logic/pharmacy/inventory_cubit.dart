import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/pharmacy_repository.dart';
import '../../services/dio_client_service.dart';
import 'inventory_state.dart';

/// Medicine Catalog, Low-Stock Alerts & Batch Restock Cubit။
class InventoryCubit extends Cubit<InventoryState> {
  InventoryCubit({required PharmacyRepository pharmacyRepository})
      : _repo = pharmacyRepository,
        super(const InventoryInitial());

  final PharmacyRepository _repo;

  Future<void> loadMedicines({bool lowStockOnly = false}) async {
    emit(const InventoryLoading());
    try {
      final list = await _repo.listMedicines(lowStockOnly: lowStockOnly);
      emit(InventoryLoaded(list));
    } on ApiException catch (e) {
      emit(InventoryError(e.message));
    } catch (e) {
      emit(InventoryError(e.toString()));
    }
  }

  Future<void> restock({
    required String medicineId,
    required String batchNumber,
    required String expiryDate,
    required int quantity,
    bool lowStockOnly = false,
  }) async {
    emit(const InventoryLoading());
    try {
      await _repo.restockMedicine(
        medicineId: medicineId,
        batchNumber: batchNumber,
        expiryDate: expiryDate,
        quantity: quantity,
      );
      final list = await _repo.listMedicines(lowStockOnly: lowStockOnly);
      emit(InventoryLoaded(list, noticeMessage: 'Batch $batchNumber Stock ဖြည့်တင်းပြီးပါပြီ။'));
    } on ApiException catch (e) {
      emit(InventoryError(e.message));
    } catch (e) {
      emit(InventoryError(e.toString()));
    }
  }
}
