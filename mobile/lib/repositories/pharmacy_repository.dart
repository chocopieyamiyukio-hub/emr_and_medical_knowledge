import 'package:dio/dio.dart';
import 'package:uuid/uuid.dart';

import '../constants/api_endpoints.dart';
import '../models/medicine_model.dart';
import '../models/prescription_model.dart';
import '../services/clinical_db_service.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';

/// Prescriptions, Allergy Cross-Check, Medicine Catalog နှင့် ACID Dispensing Repository (FR-RX, FR-PHARM)။
class PharmacyRepository {
  PharmacyRepository({
    required this._dioClient,
    required this._clinicalDb,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final ClinicalDbService _clinicalDb;
  final ConnectivityService _connectivity;
  final Uuid _uuid = const Uuid();

  Future<List<MedicineModel>> listMedicines({bool lowStockOnly = false}) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.medicines,
          queryParameters: {if (lowStockOnly) 'low_stock_only': true},
        );
        final list = (res.data ?? const [])
            .map((e) => MedicineModel.fromJson(Map<String, dynamic>.from(e as Map)))
            .toList();
        await _clinicalDb.cacheMedicines(list);
        return list;
      } on DioException catch (e) {
        if (e.response?.statusCode == 403) throw _dioClient.parseError(e);
      }
    }
    final local = await _clinicalDb.getLocalMedicines();
    if (!lowStockOnly) return local;
    return local.where((m) => m.lowStockAlert || m.stockQty <= m.reorderLevel).toList();
  }

  Future<List<PrescriptionModel>> listLocalPatientPrescriptions(String patientId) {
    return _clinicalDb.getLocalPrescriptions(patientId);
  }

  Future<List<PrescriptionModel>> listPatientPrescriptions(String patientId) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.patientPrescriptions(patientId),
        );
        final list = (res.data ?? const [])
            .map((e) => PrescriptionModel.fromJson(Map<String, dynamic>.from(e as Map)))
            .toList();
        await _clinicalDb.cacheServerPrescriptions(list);
        return list;
      } on DioException catch (e) {
        if (e.response?.statusCode == 403 || e.response?.statusCode == 404) {
          throw _dioClient.parseError(e);
        }
      }
    }
    return _clinicalDb.getLocalPrescriptions(patientId);
  }

  /// Offline တွင် DRAFT / PENDING_SYNC အဖြစ်သာ သိမ်းပြီး Stock မနှုတ်ပါ (FR-RX-008)
  Future<PrescriptionModel> createPrescription({
    required String patientId,
    required String encounterId,
    required String prescriberId,
    required List<PrescriptionItemModel> items,
    String? notes,
    bool authorizeImmediately = false,
  }) async {
    final rxId = _uuid.v4();
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.post<Map<String, dynamic>>(
          ApiEndpoints.prescriptions,
          data: {
            'id': rxId,
            'patient_id': patientId,
            'encounter_id': encounterId,
            'items': items.map((e) => e.toJson()).toList(),
            if (notes != null && notes.isNotEmpty) 'notes': notes,
            'authorize_immediately': authorizeImmediately,
          },
        );
        final created = PrescriptionModel.fromJson(res.data!);
        await _clinicalDb.cacheServerPrescriptions([created]);
        return created;
      } on DioException catch (e) {
        if (e.response?.statusCode != null &&
            e.response!.statusCode! >= 400 &&
            e.response!.statusCode! < 500) {
          throw _dioClient.parseError(e);
        }
      }
    }

    final draft = PrescriptionModel(
      id: rxId,
      patientId: patientId,
      encounterId: encounterId,
      prescriberId: prescriberId,
      status: 'PENDING_SYNC',
      notes: notes,
      syncStatus: 'PENDING_SYNC',
      items: items,
    );
    await _clinicalDb.savePrescriptionDraftWithOutbox(draft);
    return draft;
  }

  Future<PrescriptionModel> authorizePrescription(String prescriptionId) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.prescriptionAuthorize(prescriptionId),
      );
      final updated = PrescriptionModel.fromJson(res.data!);
      await _clinicalDb.cacheServerPrescriptions([updated]);
      return updated;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  /// Server-Authoritative ACID Dispensing (FR-PHARM-007..009)
  Future<PrescriptionModel> dispensePrescription(String prescriptionId) async {
    if (!await _connectivity.isOnline()) {
      throw ApiException(
        statusCode: 503,
        code: 'OFFLINE_DISPENSING_BLOCKED',
        message: 'ဆေးထုတ်ပေးခြင်း (Stock Deduction) ကို Server နှင့် Online ချိတ်ဆက်ပြီးမှသာ အတည်ပြုနိုင်ပါသည် (FR-PHARM-009)။',
      );
    }
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.dispensing,
        data: {'prescription_id': prescriptionId},
      );
      final updated = PrescriptionModel.fromJson(res.data!);
      await _clinicalDb.cacheServerPrescriptions([updated]);
      return updated;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<PrescriptionModel> voidPrescription(String prescriptionId, String reason) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.prescriptionVoid(prescriptionId),
        data: {'reason': reason},
      );
      final updated = PrescriptionModel.fromJson(res.data!);
      await _clinicalDb.cacheServerPrescriptions([updated]);
      return updated;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<MedicineModel> restockMedicine({
    required String medicineId,
    required String batchNumber,
    required String expiryDate,
    required int quantity,
    String reason = 'Mobile restock receipt',
  }) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.inventoryRestock,
        data: {
          'medicine_id': medicineId,
          'batch_number': batchNumber,
          'expiry_date': expiryDate,
          'quantity': quantity,
          'reason': reason,
        },
      );
      return MedicineModel.fromJson(res.data!);
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }
}
