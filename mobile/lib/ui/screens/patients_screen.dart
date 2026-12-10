import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:uuid/uuid.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/emr/encounter_bloc.dart';
import '../../logic/emr/encounter_event.dart';
import '../../logic/emr/encounter_state.dart';
import '../../logic/patient/patient_bloc.dart';
import '../../logic/patient/patient_event.dart';
import '../../logic/patient/patient_state.dart';
import '../../logic/pharmacy/prescription_cubit.dart';
import '../../logic/pharmacy/prescription_state.dart';
import '../../logic/sync/sync_bloc.dart';
import '../../logic/sync/sync_event.dart';
import '../../models/patient_model.dart';
import '../../models/user_model.dart';
import '../../repositories/patient_repository.dart';
import '../../services/dio_client_service.dart';
import '../widgets/allergy_banner.dart';
import 'encounter_screen.dart';

/// Patient Search, Offline UUIDv4 Registration, Duplicate Guard (Staff) နှင့် Patient Own Records Portal (FR-PAT, FR-EMR-013)။
class PatientsScreen extends StatefulWidget {
  const PatientsScreen({
    super.key,
    required this.currentUser,
    required this.lang,
  });

  final UserModel currentUser;
  final String lang;

  @override
  State<PatientsScreen> createState() => _PatientsScreenState();
}

class _PatientsScreenState extends State<PatientsScreen> {
  final _searchCtrl = TextEditingController();
  bool _loadedOwnDetails = false;

  bool get _isPatientOnly =>
      widget.currentUser.hasRole('PATIENT') && !widget.currentUser.isStaff;

  @override
  void initState() {
    super.initState();
    if (_isPatientOnly) {
      context.read<PatientBloc>().add(const MyPatientProfileRequested());
    } else {
      context.read<PatientBloc>().add(const PatientsSearched());
    }
  }

  @override
  void dispose() {
    _searchCtrl.dispose();
    super.dispose();
  }

  Future<void> _openRegisterDialog() async {
    final formKey = GlobalKey<FormState>();
    final nameCtrl = TextEditingController();
    final dobCtrl = TextEditingController(text: '1990-01-01');
    final phoneCtrl = TextEditingController();
    final addressCtrl = TextEditingController();
    final allergyCtrl = TextEditingController();
    var gender = 'MALE';

    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(AppStrings.t(widget.lang, 'register_patient')),
        content: SingleChildScrollView(
          child: Form(
            key: formKey,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextFormField(
                  controller: nameCtrl,
                  decoration: InputDecoration(labelText: AppStrings.t(widget.lang, 'full_name')),
                  validator: (v) => (v == null || v.trim().length < 2) ? 'အမည်ထည့်ပါ' : null,
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: dobCtrl,
                  decoration: const InputDecoration(labelText: 'DOB (YYYY-MM-DD)'),
                  validator: (v) =>
                      !AppStrings.isValidIsoDate(v) ? 'YYYY-MM-DD ပုံစံမှန်ကန်စွာ ထည့်ပါ' : null,
                ),
                const SizedBox(height: 8),
                DropdownButtonFormField<String>(
                  initialValue: gender,
                  decoration: const InputDecoration(labelText: 'Gender'),
                  items: const [
                    DropdownMenuItem(value: 'MALE', child: Text('MALE')),
                    DropdownMenuItem(value: 'FEMALE', child: Text('FEMALE')),
                    DropdownMenuItem(value: 'OTHER', child: Text('OTHER')),
                  ],
                  onChanged: (v) => gender = v ?? 'MALE',
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: phoneCtrl,
                  decoration: InputDecoration(labelText: AppStrings.t(widget.lang, 'phone')),
                  validator: (v) => (v == null || v.trim().length < 5) ? 'ဖုန်းနံပါတ်ထည့်ပါ' : null,
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: addressCtrl,
                  decoration: const InputDecoration(labelText: 'Address'),
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: allergyCtrl,
                  decoration: const InputDecoration(
                    labelText: 'Known Allergy (optional, e.g. Penicillin)',
                  ),
                ),
              ],
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text(AppStrings.t(widget.lang, 'cancel')),
          ),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
            },
            child: Text(AppStrings.t(widget.lang, 'save')),
          ),
        ],
      ),
    );

    if (confirmed == true && mounted) {
      final allergies = allergyCtrl.text.trim().isEmpty
          ? const <PatientAllergyModel>[]
          : [
              PatientAllergyModel(
                id: const Uuid().v4(),
                allergenName: allergyCtrl.text.trim(),
                severity: 'SEVERE',
              ),
            ];
      context.read<PatientBloc>().add(
            PatientRegistered(
              fullName: nameCtrl.text,
              dob: dobCtrl.text.trim(),
              gender: gender,
              phone: phoneCtrl.text,
              address: addressCtrl.text,
              allergies: allergies,
            ),
          );
    }
  }

  Future<void> _openLinkUserDialog(PatientModel patient) async {
    final my = widget.lang == 'my';
    final formKey = GlobalKey<FormState>();
    final emailCtrl = TextEditingController();

    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(my ? 'လူနာအကောင့် ချိတ်ဆက်ရန်' : 'Link Patient Account'),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '${patient.fullName} (${patient.clinicPatientNo})',
                style: const TextStyle(fontWeight: FontWeight.w600),
              ),
              const SizedBox(height: 10),
              TextFormField(
                controller: emailCtrl,
                keyboardType: TextInputType.emailAddress,
                decoration: InputDecoration(
                  labelText: my ? 'လူနာ၏ Portal Email' : 'Patient Portal Email',
                  hintText: 'patient@clinic.mm',
                  prefixIcon: const Icon(Icons.email_outlined),
                ),
                validator: (v) => (v == null || !v.trim().contains('@'))
                    ? (my ? 'မှန်ကန်သော Email ထည့်သွင်းပါ' : 'Enter a valid email')
                    : null,
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text(AppStrings.t(widget.lang, 'cancel')),
          ),
          FilledButton(
            onPressed: () {
              if (formKey.currentState!.validate()) Navigator.pop(ctx, true);
            },
            child: Text(my ? 'ချိတ်ဆက်မည်' : 'Link'),
          ),
        ],
      ),
    );

    if (confirmed != true || !mounted) return;
    final repo = context.read<PatientRepository>();
    try {
      await repo.linkPatientUser(
        patientId: patient.id,
        email: emailCtrl.text.trim(),
      );
      if (!mounted) return;
      context.read<PatientBloc>().add(PatientsSearched(query: _searchCtrl.text));
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            my
                ? 'လူနာအကောင့် ချိတ်ဆက်ပြီးပါပြီ'
                : 'Patient portal account linked successfully',
          ),
        ),
      );
    } on ApiException catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          backgroundColor: AppColors.dangerRed,
          content: Text(e.message),
        ),
      );
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          backgroundColor: AppColors.dangerRed,
          content: Text(e.toString()),
        ),
      );
    }
  }

  Widget _buildPatientOwnPortal(PatientModel p) {
    if (!_loadedOwnDetails) {
      _loadedOwnDetails = true;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted) return;
        context.read<EncounterBloc>().add(PatientEncountersRequested(p.id));
        context.read<PrescriptionCubit>().loadPatientPrescriptions(p.id);
      });
    }

    return ListView(
      padding: const EdgeInsets.all(14),
      children: [
        AllergyBanner(
          allergies: p.allergies.map((a) => a.allergenName).toList(),
          lang: widget.lang,
        ),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(p.fullName, style: Theme.of(context).textTheme.titleLarge),
                Text('${p.clinicPatientNo} · ${p.gender} · DOB: ${p.dob}'),
                Text('Phone: ${p.phone} · Blood Type: ${p.bloodType ?? "-"}'),
              ],
            ),
          ),
        ),
        const SizedBox(height: 10),
        Text(
          'Visit Summaries & Vitals (EMR)',
          style: Theme.of(context).textTheme.titleMedium,
        ),
        BlocBuilder<EncounterBloc, EncounterState>(
          builder: (context, encState) {
            if (encState is EncounterLoading) {
              return const Padding(
                padding: EdgeInsets.all(12),
                child: Center(child: CircularProgressIndicator()),
              );
            }
            if (encState is EncounterLoaded) {
              if (encState.encounters.isEmpty) {
                return const Card(
                  child: ListTile(title: Text('ဆေးကုသမှုမှတ်တမ်း မရှိသေးပါ။')),
                );
              }
              return Column(
                children: encState.encounters
                    .map(
                      (enc) => Card(
                        child: Padding(
                          padding: const EdgeInsets.all(12),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                '${enc.chiefComplaint} (${enc.status})',
                                style: const TextStyle(fontWeight: FontWeight.bold),
                              ),
                              ...enc.vitals.map(
                                (v) => Text(
                                  'BP: ${v.bpSystolic ?? "-"}/${v.bpDiastolic ?? "-"} ${AppStrings.unitBp} · '
                                  'Temp: ${v.temperatureC ?? "-"} ${AppStrings.unitTemp}'
                                  '${v.derivedBmi != null ? " · BMI: ${v.derivedBmi} ${AppStrings.unitBmi}" : ""}',
                                ),
                              ),
                              ...enc.diagnoses.map(
                                (d) => Text('Diagnosis: ${d['description']}'),
                              ),
                              ...enc.treatmentPlans.map(
                                (tp) => Text('Plan: ${tp['plan_text']}'),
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
        const SizedBox(height: 10),
        Text(
          AppStrings.t(widget.lang, 'prescriptions'),
          style: Theme.of(context).textTheme.titleMedium,
        ),
        BlocBuilder<PrescriptionCubit, PrescriptionState>(
          builder: (context, rxState) {
            if (rxState is PrescriptionLoaded) {
              if (rxState.prescriptions.isEmpty) {
                return const Card(
                  child: ListTile(title: Text('ဆေးညွှန်းမှတ်တမ်း မရှိသေးပါ။')),
                );
              }
              return Column(
                children: rxState.prescriptions
                    .map(
                      (rx) => Card(
                        child: ListTile(
                          leading: const Icon(Icons.medication_outlined),
                          title: Text('Rx · ${rx.status}'),
                          subtitle: Text(
                            rx.items
                                .map((i) => '${i.medicineName ?? i.medicineId}: ${i.dosageInstructions}')
                                .join('\n'),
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
    );
  }

  @override
  Widget build(BuildContext context) {
    final canOpenEmr = widget.currentUser.hasRole('DOCTOR') ||
        widget.currentUser.hasRole('NURSE');

    return Column(
      children: [
        if (!_isPatientOnly)
          Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _searchCtrl,
                    decoration: InputDecoration(
                      hintText: 'Name, Phone သို့မဟုတ် Patient No ဖြင့် ရှာရန်...',
                      prefixIcon: const Icon(Icons.search),
                      suffixIcon: IconButton(
                        icon: const Icon(Icons.clear),
                        onPressed: () {
                          _searchCtrl.clear();
                          context.read<PatientBloc>().add(const PatientsSearched());
                        },
                      ),
                    ),
                    onSubmitted: (q) =>
                        context.read<PatientBloc>().add(PatientsSearched(query: q)),
                  ),
                ),
                const SizedBox(width: 8),
                FilledButton.icon(
                  onPressed: _openRegisterDialog,
                  icon: const Icon(Icons.person_add),
                  label: const Text('New'),
                ),
              ],
            ),
          ),
        Expanded(
          child: BlocConsumer<PatientBloc, PatientState>(
            listener: (context, state) {
              if (state is PatientListLoaded) {
                context.read<SyncBloc>().add(const SyncOutboxRefreshed());
              }
            },
            builder: (context, state) {
              if (state is PatientLoading) {
                return const Center(child: CircularProgressIndicator());
              }
              if (state is PatientError) {
                return Center(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Text(
                          state.message,
                          style: const TextStyle(color: AppColors.dangerRed),
                          textAlign: TextAlign.center,
                        ),
                        const SizedBox(height: 12),
                        FilledButton.icon(
                          onPressed: () {
                            context.read<PatientBloc>().add(
                                  _isPatientOnly
                                      ? const MyPatientProfileRequested()
                                      : PatientsSearched(query: _searchCtrl.text),
                                );
                          },
                          icon: const Icon(Icons.refresh),
                          label: const Text('Retry'),
                        ),
                      ],
                    ),
                  ),
                );
              }
              if (state is PatientListLoaded) {
                if (_isPatientOnly && state.patients.isNotEmpty) {
                  return _buildPatientOwnPortal(state.patients.first);
                }
                return ListView(
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  children: [
                    if (state.duplicateWarningMessage != null)
                      Container(
                        padding: const EdgeInsets.all(12),
                        margin: const EdgeInsets.only(bottom: 10),
                        decoration: BoxDecoration(
                          color: AppColors.offlineBg,
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: AppColors.offlineAmber),
                        ),
                        child: Row(
                          children: [
                            const Icon(Icons.content_copy, color: AppColors.offlineAmber),
                            const SizedBox(width: 8),
                            Expanded(child: Text(state.duplicateWarningMessage!)),
                          ],
                        ),
                      ),
                    ...state.patients.map(
                      (p) => Card(
                        margin: const EdgeInsets.only(bottom: 10),
                        child: Padding(
                          padding: const EdgeInsets.all(12),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              AllergyBanner(
                                allergies: p.allergies.map((a) => a.allergenName).toList(),
                                lang: widget.lang,
                              ),
                              Row(
                                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                children: [
                                  Expanded(
                                    child: Text(
                                      p.fullName,
                                      style: Theme.of(context).textTheme.titleMedium,
                                    ),
                                  ),
                                  Chip(
                                    avatar: Icon(
                                      p.syncStatus == 'SYNCED'
                                          ? Icons.cloud_done
                                          : Icons.hourglass_top,
                                      size: 16,
                                    ),
                                    label: Text(p.syncStatus),
                                  ),
                                ],
                              ),
                              Text('${p.clinicPatientNo} · ${p.gender} · DOB: ${p.dob} · ${p.phone}'),
                              Wrap(
                                alignment: WrapAlignment.end,
                                spacing: 8,
                                children: [
                                  TextButton.icon(
                                    onPressed: () => _openLinkUserDialog(p),
                                    icon: Icon(
                                      p.userId != null ? Icons.link : Icons.person_add_alt_1,
                                      size: 18,
                                      color: p.userId != null
                                          ? AppColors.clinicalPrimary
                                          : null,
                                    ),
                                    label: Text(
                                      p.userId != null
                                          ? (widget.lang == 'my' ? 'ချိတ်ဆက်ပြီး (ပြင်ရန်)' : 'Linked (Change)')
                                          : (widget.lang == 'my' ? 'အကောင့်ချိတ်မည်' : 'Link Account'),
                                    ),
                                  ),
                                  if (canOpenEmr)
                                    TextButton.icon(
                                      onPressed: () {
                                        Navigator.push(
                                          context,
                                          MaterialPageRoute<void>(
                                            builder: (_) => EncounterScreen(
                                              patient: p,
                                              currentUser: widget.currentUser,
                                              lang: widget.lang,
                                            ),
                                          ),
                                        );
                                      },
                                      icon: const Icon(Icons.medical_information),
                                      label: Text(AppStrings.t(widget.lang, 'encounters')),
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
        ),
      ],
    );
  }
}
