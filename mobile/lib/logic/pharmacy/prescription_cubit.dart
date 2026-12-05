import 'package:flutter_bloc/flutter_bloc.dart';

import '../../models/prescription_model.dart';
import '../../repositories/pharmacy_repository.dart';
import '../../services/dio_client_service.dart';
import 'prescription_state.dart';

/// Prescriptions Create, Authorize, Dispense & Void Cubit (FR-RX)။
class PrescriptionCubit extends Cubit<PrescriptionState> {
  PrescriptionCubit({required PharmacyRepository pharmacyRepository})
      : _repo = pharmacyRepository,
        super(const PrescriptionInitial());

  final PharmacyRepository _repo;

  Future<void> loadPatientPrescriptions(String patientId) async {
    emit(const PrescriptionLoading());
    try {
      final list = await _repo.listPatientPrescriptions(patientId);
      emit(PrescriptionLoaded(list));
    } on ApiException catch (e) {
      emit(PrescriptionError(e.message));
    } catch (e) {
      emit(PrescriptionError(e.toString()));
    }
  }

  Future<void> createPrescription({
    required String patientId,
    required String encounterId,
    required String prescriberId,
    required List<PrescriptionItemModel> items,
    String? notes,
    bool authorizeImmediately = false,
  }) async {
    emit(const PrescriptionLoading());
    try {
      final created = await _repo.createPrescription(
        patientId: patientId,
        encounterId: encounterId,
        prescriberId: prescriberId,
        items: items,
        notes: notes,
        authorizeImmediately: authorizeImmediately,
      );
      final list = created.status == 'PENDING_SYNC'
          ? await _repo.listLocalPatientPrescriptions(patientId)
          : await _repo.listPatientPrescriptions(patientId);
      final warnText = created.allergyWarnings.isNotEmpty
          ? 'Allergy Warning (${created.allergyWarnings.length}) တွေ့ရှိပါသည် — စိစစ်ပါ။'
          : (created.status == 'PENDING_SYNC'
              ? 'Offline Rx Draft (PENDING_SYNC) — Stock မနှုတ်သေးပါ။'
              : 'ဆေးညွှန်း မှတ်တမ်းတင်ပြီးပါပြီ။');
      emit(PrescriptionLoaded(list, noticeMessage: warnText));
    } on ApiException catch (e) {
      emit(PrescriptionError(e.message));
    } catch (e) {
      emit(PrescriptionError(e.toString()));
    }
  }

  Future<void> authorize(String prescriptionId, String patientId) async {
    emit(const PrescriptionLoading());
    try {
      await _repo.authorizePrescription(prescriptionId);
      final list = await _repo.listPatientPrescriptions(patientId);
      emit(PrescriptionLoaded(list, noticeMessage: 'ဆေးညွှန်း AUTHORIZED ဖြစ်ပါပြီ။'));
    } on ApiException catch (e) {
      emit(PrescriptionError(e.message));
    } catch (e) {
      emit(PrescriptionError(e.toString()));
    }
  }

  Future<void> dispense(String prescriptionId, String patientId) async {
    emit(const PrescriptionLoading());
    try {
      await _repo.dispensePrescription(prescriptionId);
      final list = await _repo.listPatientPrescriptions(patientId);
      emit(PrescriptionLoaded(list, noticeMessage: 'ဆေးထုတ်ပေးခြင်း (ACID Stock Deduction) ပြီးစီးပါပြီ။'));
    } on ApiException catch (e) {
      emit(PrescriptionError(e.message));
    } catch (e) {
      emit(PrescriptionError(e.toString()));
    }
  }

  Future<void> voidRx(String prescriptionId, String patientId, String reason) async {
    emit(const PrescriptionLoading());
    try {
      await _repo.voidPrescription(prescriptionId, reason);
      final list = await _repo.listPatientPrescriptions(patientId);
      emit(PrescriptionLoaded(list, noticeMessage: 'ဆေးညွှန်း ပယ်ဖျက်ပြီး Stock ပြန်သွင်းပြီးပါပြီ။'));
    } on ApiException catch (e) {
      emit(PrescriptionError(e.message));
    } catch (e) {
      emit(PrescriptionError(e.toString()));
    }
  }
}
