import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/emr_repository.dart';
import '../../services/dio_client_service.dart';
import 'encounter_event.dart';
import 'encounter_state.dart';

/// Clinical Encounters, Section 4.4.1 Vital Signs Validation နှင့် Derived BMI BLoC။
class EncounterBloc extends Bloc<EncounterEvent, EncounterState> {
  EncounterBloc({required EmrRepository emrRepository})
      : _emrRepo = emrRepository,
        super(const EncounterInitial()) {
    on<PatientEncountersRequested>(_onLoad);
    on<EncounterCreated>(_onCreate);
    on<VitalSignsSubmitted>(_onRecordVitals);
    on<ClinicalNoteSubmitted>(_onAddNote);
    on<DiagnosisSubmitted>(_onAddDiagnosis);
    on<EncounterAmended>(_onAmend);
  }

  final EmrRepository _emrRepo;

  /// Section 4.4.1 Clinical Plausibility Bounds Client-Side Pre-Check
  static String? validateVitalBounds({
    int? bpSystolic,
    int? bpDiastolic,
    int? heartRate,
    double? temperatureC,
    int? respiratoryRate,
    int? spo2Pct,
    double? weightKg,
    double? heightCm,
  }) {
    if (bpSystolic != null && (bpSystolic < 40 || bpSystolic > 300)) {
      return 'Systolic BP သည် 40–300 mmHg အတွင်း ဖြစ်ရမည်။';
    }
    if (bpDiastolic != null && (bpDiastolic < 20 || bpDiastolic > 200)) {
      return 'Diastolic BP သည် 20–200 mmHg အတွင်း ဖြစ်ရမည်။';
    }
    if (bpSystolic != null && bpDiastolic != null && bpSystolic <= bpDiastolic) {
      return 'Systolic BP သည် Diastolic BP ထက် ကြီးရမည်။';
    }
    if (heartRate != null && (heartRate < 25 || heartRate > 250)) {
      return 'Heart Rate သည် 25–250 bpm အတွင်း ဖြစ်ရမည်။';
    }
    if (temperatureC != null && (temperatureC < 30.0 || temperatureC > 45.0)) {
      return 'Body Temperature သည် 30.0–45.0 °C အတွင်း ဖြစ်ရမည်။';
    }
    if (respiratoryRate != null && (respiratoryRate < 5 || respiratoryRate > 60)) {
      return 'Respiratory Rate သည် 5–60 breaths/min အတွင်း ဖြစ်ရမည်။';
    }
    if (spo2Pct != null && (spo2Pct < 40 || spo2Pct > 100)) {
      return 'SpO₂ သည် 40–100 % အတွင်း ဖြစ်ရမည်။';
    }
    if (weightKg != null && (weightKg < 0.5 || weightKg > 350.0)) {
      return 'Weight သည် 0.5–350.0 kg အတွင်း ဖြစ်ရမည်။';
    }
    if (heightCm != null && (heightCm < 30.0 || heightCm > 250.0)) {
      return 'Height သည် 30.0–250.0 cm အတွင်း ဖြစ်ရမည်။';
    }
    return null;
  }

  Future<void> _onLoad(
    PatientEncountersRequested event,
    Emitter<EncounterState> emit,
  ) async {
    emit(const EncounterLoading());
    try {
      final list = await _emrRepo.listPatientEncounters(event.patientId);
      emit(EncounterLoaded(
        encounters: list,
        selectedEncounter: list.isNotEmpty ? list.first : null,
      ));
    } on ApiException catch (e) {
      emit(EncounterError(e.message));
    } catch (e) {
      emit(EncounterError(e.toString()));
    }
  }

  Future<void> _onCreate(
    EncounterCreated event,
    Emitter<EncounterState> emit,
  ) async {
    emit(const EncounterLoading());
    try {
      final enc = await _emrRepo.createEncounter(
        patientId: event.patientId,
        doctorId: event.doctorId,
        appointmentId: event.appointmentId,
        chiefComplaint: event.chiefComplaint,
      );
      final list = await _emrRepo.listPatientEncounters(event.patientId);
      emit(EncounterLoaded(
        encounters: list.isNotEmpty ? list : [enc],
        selectedEncounter: enc,
        noticeMessage: enc.syncStatus == 'PENDING_SYNC'
            ? 'Offline Encounter Draft သိမ်းဆည်းပြီး (PENDING_SYNC)။'
            : 'Encounter ဖန်တီးပြီးပါပြီ။',
      ));
    } on ApiException catch (e) {
      emit(EncounterError(e.message));
    } catch (e) {
      emit(EncounterError(e.toString()));
    }
  }

  Future<void> _onRecordVitals(
    VitalSignsSubmitted event,
    Emitter<EncounterState> emit,
  ) async {
    final err = validateVitalBounds(
      bpSystolic: event.bpSystolic,
      bpDiastolic: event.bpDiastolic,
      heartRate: event.heartRate,
      temperatureC: event.temperatureC,
      respiratoryRate: event.respiratoryRate,
      spo2Pct: event.spo2Pct,
      weightKg: event.weightKg,
      heightCm: event.heightCm,
    );
    if (err != null) {
      emit(EncounterError(err));
      return;
    }
    emit(const EncounterLoading());
    try {
      final updated = await _emrRepo.recordVitals(
        encounterId: event.encounterId,
        bpSystolic: event.bpSystolic,
        bpDiastolic: event.bpDiastolic,
        heartRate: event.heartRate,
        temperatureC: event.temperatureC,
        respiratoryRate: event.respiratoryRate,
        spo2Pct: event.spo2Pct,
        weightKg: event.weightKg,
        heightCm: event.heightCm,
        notes: event.notes,
      );
      final list = await _emrRepo.listPatientEncounters(event.patientId);
      emit(EncounterLoaded(
        encounters: list,
        selectedEncounter: updated ?? (list.isNotEmpty ? list.first : null),
        noticeMessage: updated == null
            ? 'Vitals ကို Offline Outbox တွင် သိမ်းဆည်းပြီးပါပြီ (PENDING_SYNC)။'
            : 'Vital Signs (Derived BMI ပါ) မှတ်တမ်းတင်ပြီးပါပြီ။',
      ));
    } on ApiException catch (e) {
      emit(EncounterError(e.message));
    } catch (e) {
      emit(EncounterError(e.toString()));
    }
  }

  Future<void> _onAddNote(
    ClinicalNoteSubmitted event,
    Emitter<EncounterState> emit,
  ) async {
    emit(const EncounterLoading());
    try {
      final updated = await _emrRepo.addNote(
        encounterId: event.encounterId,
        noteType: event.noteType,
        content: event.content,
      );
      final list = await _emrRepo.listPatientEncounters(event.patientId);
      emit(EncounterLoaded(encounters: list, selectedEncounter: updated));
    } on ApiException catch (e) {
      emit(EncounterError(e.message));
    } catch (e) {
      emit(EncounterError(e.toString()));
    }
  }

  Future<void> _onAddDiagnosis(
    DiagnosisSubmitted event,
    Emitter<EncounterState> emit,
  ) async {
    emit(const EncounterLoading());
    try {
      final updated = await _emrRepo.addDiagnosisAndPlan(
        encounterId: event.encounterId,
        icd10Code: event.icd10Code,
        description: event.description,
        treatmentPlan: event.treatmentPlan,
        followUpInstructions: event.followUpInstructions,
        finalize: event.finalize,
      );
      final list = await _emrRepo.listPatientEncounters(event.patientId);
      emit(EncounterLoaded(
        encounters: list,
        selectedEncounter: updated,
        noticeMessage: event.finalize
            ? 'Clinical Encounter ကို FINALIZED ပြုလုပ်ပြီးပါပြီ။'
            : 'Diagnosis မှတ်တမ်းတင်ပြီးပါပြီ။',
      ));
    } on ApiException catch (e) {
      emit(EncounterError(e.message));
    } catch (e) {
      emit(EncounterError(e.toString()));
    }
  }

  Future<void> _onAmend(
    EncounterAmended event,
    Emitter<EncounterState> emit,
  ) async {
    emit(const EncounterLoading());
    try {
      final updated = await _emrRepo.amendEncounter(
        encounterId: event.encounterId,
        baseVersion: event.baseVersion,
        reason: event.reason,
        diagnosisDescription: event.diagnosisDescription,
        treatmentPlan: event.treatmentPlan,
      );
      final list = await _emrRepo.listPatientEncounters(event.patientId);
      emit(EncounterLoaded(
        encounters: list,
        selectedEncounter: updated,
        noticeMessage: 'Audited Amendment ထည့်သွင်းပြီးပါပြီ။',
      ));
    } on ApiException catch (e) {
      emit(EncounterError(e.message));
    } catch (e) {
      emit(EncounterError(e.toString()));
    }
  }
}
