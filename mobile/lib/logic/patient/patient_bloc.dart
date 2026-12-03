import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/patient_repository.dart';
import '../../services/dio_client_service.dart';
import 'patient_event.dart';
import 'patient_state.dart';

/// Patient Registration, Offline/Online Search နှင့် Duplicate Guard BLoC။
class PatientBloc extends Bloc<PatientEvent, PatientState> {
  PatientBloc({required this._patientRepository})
      : super(const PatientInitial()) {
    on<PatientsSearched>(_onSearch);
    on<PatientRegistered>(_onRegister);
    on<MyPatientProfileRequested>(_onMyProfile);
  }

  final PatientRepository _patientRepository;

  Future<void> _onSearch(
    PatientsSearched event,
    Emitter<PatientState> emit,
  ) async {
    emit(const PatientLoading());
    try {
      final list = await _patientRepository.searchPatients(query: event.query);
      emit(PatientListLoaded(patients: list));
    } on ApiException catch (e) {
      emit(PatientError(e.message));
    } catch (e) {
      emit(PatientError(e.toString()));
    }
  }

  Future<void> _onRegister(
    PatientRegistered event,
    Emitter<PatientState> emit,
  ) async {
    emit(const PatientLoading());
    try {
      final created = await _patientRepository.registerPatient(
        fullName: event.fullName,
        dob: event.dob,
        gender: event.gender,
        phone: event.phone,
        address: event.address,
        bloodType: event.bloodType,
        allergies: event.allergies,
      );
      final list = await _patientRepository.searchPatients();
      final dupMsg = created.duplicateWarnings.isNotEmpty
          ? 'Duplicate Candidate (${created.duplicateWarnings.first.clinicPatientNo}) တွေ့ရှိပါသည် — Auto-merge မပြုပါ။'
          : null;
      emit(
        PatientListLoaded(
          patients: list,
          lastCreatedPatient: created,
          duplicateWarningMessage: dupMsg,
        ),
      );
    } on ApiException catch (e) {
      emit(PatientError(e.message));
    } catch (e) {
      emit(PatientError(e.toString()));
    }
  }

  Future<void> _onMyProfile(
    MyPatientProfileRequested event,
    Emitter<PatientState> emit,
  ) async {
    emit(const PatientLoading());
    try {
      final pat = await _patientRepository.getMyPatientProfile();
      emit(PatientListLoaded(patients: [pat], lastCreatedPatient: pat));
    } on ApiException catch (e) {
      emit(PatientError(e.message));
    } catch (e) {
      emit(PatientError(e.toString()));
    }
  }
}
