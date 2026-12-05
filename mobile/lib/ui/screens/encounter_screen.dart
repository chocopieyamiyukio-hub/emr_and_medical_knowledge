import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/emr/encounter_bloc.dart';
import '../../logic/emr/encounter_event.dart';
import '../../logic/emr/encounter_state.dart';
import '../../logic/pharmacy/prescription_cubit.dart';
import '../../logic/pharmacy/prescription_state.dart';
import '../../logic/sync/sync_bloc.dart';
import '../../logic/sync/sync_event.dart';
import '../../models/encounter_model.dart';
import '../../models/medicine_model.dart';
import '../../models/patient_model.dart';
import '../../models/prescription_model.dart';
import '../../models/user_model.dart';
import '../../repositories/auth_repository.dart';
import '../../repositories/pharmacy_repository.dart';
import '../widgets/allergy_banner.dart';

/// Clinical Encounter, Vital Signs (Derived BMI), SOAP Notes, Diagnoses, Amendments နှင့် Rx Screen (FR-EMR, FR-RX)။
class EncounterScreen extends StatefulWidget {
  const EncounterScreen({
    super.key,
    required this.patient,
    required this.currentUser,
    required this.lang,
  });

  final PatientModel patient;
  final UserModel currentUser;
  final String lang;

  @override
  State<EncounterScreen> createState() => _EncounterScreenState();
}

class _EncounterScreenState extends State<EncounterScreen> {
  @override
  void initState() {
    super.initState();
    context.read<EncounterBloc>().add(PatientEncountersRequested(widget.patient.id));
    context.read<PrescriptionCubit>().loadPatientPrescriptions(widget.patient.id);
  }

  Future<void> _createEncounterDialog() async {
    final isDoctor = widget.currentUser.hasRole('DOCTOR');
    final authRepo = context.read<AuthRepository>();
    List<Map<String, dynamic>> doctors = const [];
    if (!isDoctor) {
      try {
        doctors = await authRepo.fetchDoctors();
      } catch (_) {}
      if (!mounted) return;
    }

    var selectedDoctorId = isDoctor
        ? widget.currentUser.id
        : (doctors.isNotEmpty ? doctors.first['id'] as String : '');
    final docManualCtrl = TextEditingController(text: selectedDoctorId);
    final complaintCtrl = TextEditingController();
    final formKey = GlobalKey<FormState>();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: const Text('Start Clinical Encounter'),
          content: SingleChildScrollView(
            child: Form(
              key: formKey,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (!isDoctor) ...[
                    if (doctors.isNotEmpty)
                      DropdownButtonFormField<String>(
                        initialValue: selectedDoctorId,
                        decoration: const InputDecoration(labelText: 'Attending Doctor *'),
                        items: doctors
                            .map(
                              (d) => DropdownMenuItem<String>(
                                value: d['id'] as String,
                                child: Text('${d['full_name']}'),
                              ),
                            )
                            .toList(),
                        onChanged: (v) => setLocal(() => selectedDoctorId = v ?? ''),
                      )
                    else
                      TextFormField(
                        controller: docManualCtrl,
                        decoration: const InputDecoration(labelText: 'Attending Doctor UUID *'),
                        validator: (v) =>
                            (v == null || v.trim().isEmpty) ? 'Doctor UUID ထည့်ပါ' : null,
                      ),
                    const SizedBox(height: 8),
                  ],
                  TextFormField(
                    controller: complaintCtrl,
                    decoration: const InputDecoration(labelText: 'Chief Complaint *'),
                    maxLines: 3,
                    validator: (v) =>
                        (v == null || v.trim().length < 2) ? 'Chief Complaint ထည့်ပါ' : null,
                  ),
                ],
              ),
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
            FilledButton(
              onPressed: () {
                if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
              },
              child: const Text('Create'),
            ),
          ],
        ),
      ),
    );
    final doctorId = isDoctor
        ? widget.currentUser.id
        : (doctors.isNotEmpty ? selectedDoctorId : docManualCtrl.text.trim());
    if (ok == true && mounted && complaintCtrl.text.trim().isNotEmpty && doctorId.isNotEmpty) {
      context.read<EncounterBloc>().add(
            EncounterCreated(
              patientId: widget.patient.id,
              doctorId: doctorId,
              chiefComplaint: complaintCtrl.text,
            ),
          );
    }
  }

  Future<void> _recordVitalsDialog(EncounterModel enc) async {
    final formKey = GlobalKey<FormState>();
    final sysCtrl = TextEditingController();
    final diaCtrl = TextEditingController();
    final hrCtrl = TextEditingController();
    final tempCtrl = TextEditingController();
    final spo2Ctrl = TextEditingController();
    final wtCtrl = TextEditingController();
    final htCtrl = TextEditingController();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Record Vital Signs'),
        content: SingleChildScrollView(
          child: Form(
            key: formKey,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextFormField(
                  controller: sysCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'Systolic BP (${AppStrings.unitBp}, 40-300)',
                  ),
                ),
                TextFormField(
                  controller: diaCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'Diastolic BP (${AppStrings.unitBp}, 20-200)',
                  ),
                ),
                TextFormField(
                  controller: hrCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'Heart Rate (${AppStrings.unitHr}, 25-250)',
                  ),
                ),
                TextFormField(
                  controller: tempCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'Temperature (${AppStrings.unitTemp}, 30.0-45.0)',
                  ),
                ),
                TextFormField(
                  controller: spo2Ctrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'SpO₂ (${AppStrings.unitSpo2}, 40-100)',
                  ),
                ),
                TextFormField(
                  controller: wtCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'Weight (${AppStrings.unitWeight}, 0.5-350)',
                  ),
                ),
                TextFormField(
                  controller: htCtrl,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'Height (${AppStrings.unitHeight}, 30-250)',
                  ),
                ),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          FilledButton(
            onPressed: () {
              final err = EncounterBloc.validateVitalBounds(
                bpSystolic: int.tryParse(sysCtrl.text),
                bpDiastolic: int.tryParse(diaCtrl.text),
                heartRate: int.tryParse(hrCtrl.text),
                temperatureC: double.tryParse(tempCtrl.text),
                spo2Pct: int.tryParse(spo2Ctrl.text),
                weightKg: double.tryParse(wtCtrl.text),
                heightCm: double.tryParse(htCtrl.text),
              );
              if (err != null) {
                ScaffoldMessenger.of(ctx).showSnackBar(SnackBar(content: Text(err)));
                return;
              }
              Navigator.pop(ctx, true);
            },
            child: const Text('Save Vitals'),
          ),
        ],
      ),
    );

    if (ok == true && mounted) {
      context.read<EncounterBloc>().add(
            VitalSignsSubmitted(
              encounterId: enc.id,
              patientId: widget.patient.id,
              bpSystolic: int.tryParse(sysCtrl.text),
              bpDiastolic: int.tryParse(diaCtrl.text),
              heartRate: int.tryParse(hrCtrl.text),
              temperatureC: double.tryParse(tempCtrl.text),
              spo2Pct: int.tryParse(spo2Ctrl.text),
              weightKg: double.tryParse(wtCtrl.text),
              heightCm: double.tryParse(htCtrl.text),
            ),
          );
    }
  }

  Future<void> _diagnosisOrAmendDialog(EncounterModel enc, {required bool isAmend}) async {
    final formKey = GlobalKey<FormState>();
    final diagCtrl = TextEditingController();
    final planCtrl = TextEditingController();
    final reasonCtrl = TextEditingController();
    var finalize = false;

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: Text(isAmend ? 'Audited Amendment (v${enc.version})' : 'Diagnosis & Plan'),
          content: SingleChildScrollView(
            child: Form(
              key: formKey,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (isAmend)
                    TextFormField(
                      controller: reasonCtrl,
                      decoration: const InputDecoration(
                        labelText: 'Amendment Reason (Required, >=3 chars)',
                      ),
                      validator: (v) =>
                          (v == null || v.trim().length < 3) ? 'အနည်းဆုံး ၃ လုံး ထည့်ပါ' : null,
                    ),
                  TextFormField(
                    controller: diagCtrl,
                    decoration: const InputDecoration(labelText: 'Clinical Diagnosis'),
                    validator: (v) {
                      final clean = v?.trim() ?? '';
                      if (!isAmend && clean.length < 2) {
                        return 'Diagnosis ထည့်ပါ (>=2 chars)';
                      }
                      if (isAmend &&
                          clean.isEmpty &&
                          planCtrl.text.trim().isEmpty) {
                        return 'Diagnosis သို့မဟုတ် Plan တစ်ခုခုထည့်ပါ';
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 8),
                  TextFormField(
                    controller: planCtrl,
                    decoration: const InputDecoration(labelText: 'Treatment Plan'),
                  ),
                  if (!isAmend)
                    CheckboxListTile(
                      value: finalize,
                      onChanged: (v) => setLocal(() => finalize = v ?? false),
                      title: const Text('Finalize Encounter'),
                    ),
                ],
              ),
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
            FilledButton(
              onPressed: () {
                if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
              },
              child: const Text('Save'),
            ),
          ],
        ),
      ),
    );

    if (ok == true && mounted) {
      if (isAmend) {
        context.read<EncounterBloc>().add(
              EncounterAmended(
                encounterId: enc.id,
                patientId: widget.patient.id,
                baseVersion: enc.version,
                reason: reasonCtrl.text.trim(),
                diagnosisDescription: diagCtrl.text.trim(),
                treatmentPlan: planCtrl.text.trim(),
              ),
            );
      } else {
        context.read<EncounterBloc>().add(
              DiagnosisSubmitted(
                encounterId: enc.id,
                patientId: widget.patient.id,
                description: diagCtrl.text.trim(),
                treatmentPlan: planCtrl.text.trim(),
                finalize: finalize,
              ),
            );
      }
    }
  }

  Future<void> _addNoteDialog(EncounterModel enc) async {
    final isDoctor = widget.currentUser.hasRole('DOCTOR');
    var noteType = isDoctor ? 'CLINICAL_SOAP' : 'NURSING_TRIAGE';
    final contentCtrl = TextEditingController();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: const Text('Add Clinical / Triage Note'),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                DropdownButtonFormField<String>(
                  initialValue: noteType,
                  decoration: const InputDecoration(labelText: 'Note Type'),
                  items: [
                    const DropdownMenuItem(
                      value: 'NURSING_TRIAGE',
                      child: Text('NURSING_TRIAGE'),
                    ),
                    if (isDoctor) ...const [
                      DropdownMenuItem(
                        value: 'CLINICAL_SOAP',
                        child: Text('CLINICAL_SOAP'),
                      ),
                      DropdownMenuItem(
                        value: 'TELEHEALTH_CONSULT',
                        child: Text('TELEHEALTH_CONSULT'),
                      ),
                    ],
                  ],
                  onChanged: (v) {
                    if (v != null) setLocal(() => noteType = v);
                  },
                ),
                const SizedBox(height: 8),
                TextField(
                  controller: contentCtrl,
                  maxLines: 4,
                  decoration: const InputDecoration(
                    labelText: 'Note Content (SOAP / Triage)',
                  ),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
            FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Save Note')),
          ],
        ),
      ),
    );

    if (ok == true && mounted && contentCtrl.text.trim().isNotEmpty) {
      context.read<EncounterBloc>().add(
            ClinicalNoteSubmitted(
              encounterId: enc.id,
              patientId: widget.patient.id,
              noteType: noteType,
              content: contentCtrl.text.trim(),
            ),
          );
    }
  }

  List<String> _matchAllergiesForMedicine(MedicineModel? med) {
    if (med == null || widget.patient.allergies.isEmpty) return const [];
    final medText = '${med.name} ${med.genericName}'.toLowerCase();
    const groups = <String, List<String>>{
      'penicillin': ['amoxicillin', 'ampicillin', 'piperacillin', 'penicillin', 'augmentin'],
      'cephalosporin': ['ceftriaxone', 'cefixime', 'cephalexin', 'cefuroxime', 'cefazolin'],
      'nsaid': ['ibuprofen', 'naproxen', 'diclofenac', 'aspirin', 'ketorolac', 'meloxicam'],
      'sulfa': ['sulfamethoxazole', 'cotrimoxazole', 'bactrim', 'sulfadiazine'],
    };

    final hits = <String>[];
    for (final allergy in widget.patient.allergies) {
      final a = allergy.allergenName.trim().toLowerCase();
      if (a.isEmpty) continue;
      var matched = medText.contains(a) || a.contains(med.genericName.toLowerCase());
      if (!matched) {
        for (final entry in groups.entries) {
          if (a.contains(entry.key) && entry.value.any(medText.contains)) {
            matched = true;
            break;
          }
        }
      }
      if (matched) {
        hits.add('${allergy.allergenName} (${allergy.severity})');
      }
    }
    return hits;
  }

  Future<void> _createPrescriptionDialog(EncounterModel enc) async {
    var medicines = <MedicineModel>[];
    try {
      medicines = await context.read<PharmacyRepository>().listMedicines();
    } catch (_) {
      medicines = const [];
    }
    if (!mounted) return;

    MedicineModel? selectedMed = medicines.isNotEmpty ? medicines.first : null;
    final medIdCtrl = TextEditingController(text: selectedMed?.id ?? '');
    final doseCtrl = TextEditingController(text: '1 tab after meal');
    final freqCtrl = TextEditingController(text: 'BID');
    final daysCtrl = TextEditingController(text: '5');
    final formKey = GlobalKey<FormState>();
    final qtyCtrl = TextEditingController(text: '10');
    final notesCtrl = TextEditingController();

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) {
          final allergyHits = _matchAllergiesForMedicine(selectedMed);
          return AlertDialog(
            title: const Text('Create Prescription (Doctor Only)'),
            content: SingleChildScrollView(
              child: Form(
                key: formKey,
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    AllergyBanner(
                      allergies: widget.patient.allergies.map((a) => a.allergenName).toList(),
                      lang: widget.lang,
                    ),
                    if (medicines.isNotEmpty)
                      DropdownButtonFormField<MedicineModel>(
                        initialValue: selectedMed,
                        isExpanded: true,
                        decoration: const InputDecoration(labelText: 'Select Medicine (FR-PHARM)'),
                        items: medicines
                            .map(
                              (m) => DropdownMenuItem<MedicineModel>(
                                value: m,
                                child: Text(
                                  '${m.name} (${m.genericName} ${m.strength}) · Stock: ${m.stockQty}',
                                  overflow: TextOverflow.ellipsis,
                                ),
                              ),
                            )
                            .toList(),
                        onChanged: (val) => setLocal(() {
                          selectedMed = val;
                          medIdCtrl.text = val?.id ?? '';
                        }),
                        validator: (val) => val == null ? 'ဆေးဝါးရွေးချယ်ပါ' : null,
                      )
                    else
                      TextFormField(
                        controller: medIdCtrl,
                        decoration: const InputDecoration(labelText: 'Medicine UUID *'),
                        validator: (v) =>
                            (v == null || v.trim().isEmpty) ? 'Medicine UUID ထည့်ပါ' : null,
                      ),
                    if (allergyHits.isNotEmpty)
                      Container(
                        margin: const EdgeInsets.only(top: 8),
                        padding: const EdgeInsets.all(10),
                        decoration: BoxDecoration(
                          color: AppColors.dangerBg,
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(color: AppColors.dangerRed),
                        ),
                        child: Text(
                          'Allergy Cross-Check Alert: ${allergyHits.join(', ')}\n'
                          'Non-blocking warning — ဆရာဝန်၏ ဆေးပညာဆုံးဖြတ်ချက်ဖြင့် Override Justification ထည့်သွင်းနိုင်ပါသည်။',
                          style: const TextStyle(
                            color: AppColors.dangerRed,
                            fontWeight: FontWeight.w600,
                            fontSize: 12,
                          ),
                        ),
                      ),
                    const SizedBox(height: 8),
                    TextFormField(
                      controller: doseCtrl,
                      decoration: const InputDecoration(labelText: 'Dosage Instructions *'),
                      validator: (v) =>
                          (v == null || v.trim().isEmpty) ? 'ဆေးပမာဏညွှန်ကြားချက်ထည့်ပါ' : null,
                    ),
                    TextFormField(
                      controller: freqCtrl,
                      decoration: const InputDecoration(labelText: 'Frequency *'),
                      validator: (v) =>
                          (v == null || v.trim().isEmpty) ? 'သောက်သုံးရမည့်အကြိမ်ထည့်ပါ' : null,
                    ),
                    TextFormField(
                      controller: daysCtrl,
                      keyboardType: TextInputType.number,
                      decoration: const InputDecoration(labelText: 'Duration (days > 0)'),
                      validator: (v) {
                        final d = int.tryParse(v?.trim() ?? '');
                        return (d == null || d <= 0) ? '0 ထက်ကြီးသော ရက်ထည့်ပါ' : null;
                      },
                    ),
                    TextFormField(
                      controller: qtyCtrl,
                      keyboardType: TextInputType.number,
                      decoration: const InputDecoration(labelText: 'Quantity (>0)'),
                      validator: (v) {
                        final q = int.tryParse(v?.trim() ?? '');
                        return (q == null || q <= 0) ? '0 ထက်ကြီးသော အရေအတွက်ထည့်ပါ' : null;
                      },
                    ),
                    TextFormField(
                      controller: notesCtrl,
                      decoration: const InputDecoration(labelText: 'Notes / Clinical Justification (Optional)'),
                    ),
                  ],
                ),
              ),
            ),
            actions: [
              TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
              FilledButton(
                onPressed: () {
                  if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
                },
                child: const Text('Create Rx'),
              ),
            ],
          );
        },
      ),
    );

    final medicineId = selectedMed?.id ?? medIdCtrl.text.trim();
    if (ok == true && mounted && medicineId.isNotEmpty) {
      context.read<PrescriptionCubit>().createPrescription(
            patientId: widget.patient.id,
            encounterId: enc.id,
            prescriberId: widget.currentUser.id,
            notes: notesCtrl.text.trim().isEmpty ? null : notesCtrl.text.trim(),
            authorizeImmediately: true,
            items: [
              PrescriptionItemModel(
                medicineId: medicineId,
                dosageInstructions: doseCtrl.text.trim(),
                frequency: freqCtrl.text.trim(),
                durationDays: int.parse(daysCtrl.text.trim()),
                quantity: int.parse(qtyCtrl.text.trim()),
              ),
            ],
          );
    }
  }

  Future<void> _voidPrescriptionDialog(PrescriptionModel rx) async {
    final formKey = GlobalKey<FormState>();
    final reasonCtrl = TextEditingController();
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Void Prescription (FR-RX-009)'),
        content: Form(
          key: formKey,
          child: TextFormField(
            controller: reasonCtrl,
            maxLines: 2,
            decoration: const InputDecoration(
              labelText: 'Void Reason (Required, >=3 chars)',
            ),
            validator: (v) =>
                (v == null || v.trim().length < 3) ? 'အနည်းဆုံး ၃ လုံး ထည့်ပါ' : null,
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: AppColors.dangerRed),
            onPressed: () {
              if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
            },
            child: const Text('Void Rx'),
          ),
        ],
      ),
    );

    if (ok == true && mounted) {
      context.read<PrescriptionCubit>().voidRx(
            rx.id,
            widget.patient.id,
            reasonCtrl.text.trim(),
          );
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDoctor = widget.currentUser.hasRole('DOCTOR');

    return Scaffold(
      appBar: AppBar(
        title: Text('${widget.patient.fullName} — EMR'),
        actions: [
          IconButton(
            icon: const Icon(Icons.add_circle_outline),
            onPressed: _createEncounterDialog,
            tooltip: 'New Encounter',
          ),
        ],
      ),
      body: MultiBlocListener(
        listeners: [
          BlocListener<EncounterBloc, EncounterState>(
            listener: (context, state) {
              if (state is EncounterLoaded) {
                context.read<SyncBloc>().add(const SyncOutboxRefreshed());
              }
            },
          ),
          BlocListener<PrescriptionCubit, PrescriptionState>(
            listener: (context, state) {
              if (state is PrescriptionLoaded) {
                context.read<SyncBloc>().add(const SyncOutboxRefreshed());
              }
            },
          ),
        ],
        child: ListView(
          padding: const EdgeInsets.all(14),
          children: [
          AllergyBanner(
            allergies: widget.patient.allergies.map((a) => a.allergenName).toList(),
            lang: widget.lang,
          ),
          BlocBuilder<EncounterBloc, EncounterState>(
            builder: (context, state) {
              if (state is EncounterLoading) {
                return const Center(child: CircularProgressIndicator());
              }
              if (state is EncounterError) {
                return Text(state.message, style: const TextStyle(color: AppColors.dangerRed));
              }
              if (state is EncounterLoaded) {
                if (state.encounters.isEmpty) {
                  return const Card(
                    child: Padding(
                      padding: EdgeInsets.all(16),
                      child: Text('Clinical encounter မှတ်တမ်း မရှိသေးပါ။'),
                    ),
                  );
                }
                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    if (state.noticeMessage != null)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 8),
                        child: Text(
                          state.noticeMessage!,
                          style: const TextStyle(color: AppColors.clinicalPrimary, fontWeight: FontWeight.w600),
                        ),
                      ),
                    ...state.encounters.map(
                      (enc) => Card(
                        margin: const EdgeInsets.only(bottom: 12),
                        child: Padding(
                          padding: const EdgeInsets.all(14),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                children: [
                                  Text(
                                    'Status: ${enc.status} (v${enc.version})',
                                    style: const TextStyle(fontWeight: FontWeight.bold),
                                  ),
                                  Chip(label: Text(enc.syncStatus)),
                                ],
                              ),
                              Text('Chief Complaint: ${enc.chiefComplaint}'),
                              const SizedBox(height: 8),
                              ...enc.vitals.map(
                                (v) => Container(
                                  margin: const EdgeInsets.only(bottom: 6),
                                  padding: const EdgeInsets.all(8),
                                  decoration: BoxDecoration(
                                    color: AppColors.clinicalBackground,
                                    borderRadius: BorderRadius.circular(8),
                                  ),
                                  child: Text(
                                    'Vitals: BP ${v.bpSystolic ?? '-'} / ${v.bpDiastolic ?? '-'} ${AppStrings.unitBp} · '
                                    'HR ${v.heartRate ?? '-'} ${AppStrings.unitHr} · '
                                    'Temp ${v.temperatureC ?? '-'} ${AppStrings.unitTemp} · '
                                    'SpO₂ ${v.spo2Pct ?? '-'} ${AppStrings.unitSpo2}\n'
                                    '${v.derivedBmi != null ? "${AppStrings.t(widget.lang, 'derived_bmi_label')}: ${v.derivedBmi} ${AppStrings.unitBmi}" : ""}',
                                  ),
                                ),
                              ),
                              ...enc.notes.map(
                                (n) => Text('Note [${n['note_type'] ?? 'NOTE'}]: ${n['content'] ?? ''}'),
                              ),
                              ...enc.diagnoses.map(
                                (d) => Text('Diagnosis: ${d['description']} (${d['icd10_code'] ?? '-'})'),
                              ),
                              ...enc.treatmentPlans.map(
                                (tp) => Text('Plan: ${tp['plan_text'] ?? ''}'),
                              ),
                              ...enc.amendments.map(
                                (am) => Text('Amendment (v${am['new_version']}): ${am['reason']}'),
                              ),
                              const SizedBox(height: 10),
                              Wrap(
                                spacing: 8,
                                runSpacing: 6,
                                children: [
                                  if (enc.status != 'FINALIZED')
                                    OutlinedButton.icon(
                                      onPressed: () => _recordVitalsDialog(enc),
                                      icon: const Icon(Icons.monitor_heart),
                                      label: const Text('Vitals'),
                                    ),
                                  if (enc.status != 'FINALIZED')
                                    OutlinedButton.icon(
                                      onPressed: () => _addNoteDialog(enc),
                                      icon: const Icon(Icons.note_add_outlined),
                                      label: const Text('Add Note'),
                                    ),
                                  if (isDoctor && enc.status != 'FINALIZED')
                                    OutlinedButton.icon(
                                      onPressed: () => _diagnosisOrAmendDialog(enc, isAmend: false),
                                      icon: const Icon(Icons.assignment),
                                      label: const Text('Diagnosis & Plan'),
                                    ),
                                  if (isDoctor && enc.status == 'FINALIZED')
                                    OutlinedButton.icon(
                                      onPressed: () => _diagnosisOrAmendDialog(enc, isAmend: true),
                                      icon: const Icon(Icons.history_edu),
                                      label: const Text('Amend'),
                                    ),
                                  if (isDoctor)
                                    FilledButton.icon(
                                      onPressed: () => _createPrescriptionDialog(enc),
                                      icon: const Icon(Icons.medication),
                                      label: const Text('Prescribe'),
                                    ),
                                ],
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ],
                );
              }
              return const SizedBox.shrink();
            },
          ),
          const SizedBox(height: 12),
          Text(
            AppStrings.t(widget.lang, 'prescriptions'),
            style: Theme.of(context).textTheme.titleMedium,
          ),
          const SizedBox(height: 6),
          BlocBuilder<PrescriptionCubit, PrescriptionState>(
            builder: (context, state) {
              if (state is PrescriptionError) {
                return Text(state.message, style: const TextStyle(color: AppColors.dangerRed));
              }
              if (state is PrescriptionLoaded) {
                return Column(
                  children: state.prescriptions
                      .map(
                        (rx) => Card(
                          margin: const EdgeInsets.only(bottom: 8),
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  'Rx ${AppStrings.shortId(rx.id)} · ${rx.status}',
                                  style: const TextStyle(fontWeight: FontWeight.bold),
                                ),
                                if (rx.allergyWarnings.isNotEmpty)
                                  Container(
                                    margin: const EdgeInsets.symmetric(vertical: 6),
                                    padding: const EdgeInsets.all(8),
                                    color: AppColors.dangerBg,
                                    child: Text(
                                      '${rx.allergyWarnings.map((w) => w['message'] ?? w.toString()).join('\n')}'
                                      '${rx.allergyDisclaimer.isNotEmpty ? '\n${rx.allergyDisclaimer}' : ''}',
                                      style: const TextStyle(color: AppColors.dangerRed, fontSize: 12),
                                    ),
                                  ),
                                Wrap(
                                  spacing: 8,
                                  children: [
                                    if (isDoctor && rx.status == 'DRAFT')
                                      TextButton(
                                        onPressed: () => context
                                            .read<PrescriptionCubit>()
                                            .authorize(rx.id, widget.patient.id),
                                        child: const Text('Authorize'),
                                      ),
                                    if ((isDoctor || widget.currentUser.hasRole('NURSE')) &&
                                        rx.status == 'AUTHORIZED')
                                      FilledButton(
                                        onPressed: () => context
                                            .read<PrescriptionCubit>()
                                            .dispense(rx.id, widget.patient.id),
                                        child: const Text('Dispense (ACID)'),
                                      ),
                                    if (isDoctor &&
                                        (rx.status == 'AUTHORIZED' || rx.status == 'DISPENSED'))
                                      TextButton(
                                        style: TextButton.styleFrom(
                                          foregroundColor: AppColors.dangerRed,
                                        ),
                                        onPressed: () => _voidPrescriptionDialog(rx),
                                        child: const Text('Void Rx'),
                                      ),
                                  ],
                                ),
                              ],
                            ),
                          ),
                        ),
                      )
                      .toList(),
                );
              }
              return const SizedBox.shrink();
            },
          ),
        ],
      ),
      ),
    );
  }
}
