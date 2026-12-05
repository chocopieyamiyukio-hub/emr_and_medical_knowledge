import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/appointment/appointment_bloc.dart';
import '../../logic/appointment/appointment_event.dart';
import '../../logic/appointment/appointment_state.dart';
import '../../logic/sync/sync_bloc.dart';
import '../../logic/sync/sync_event.dart';
import '../../models/patient_model.dart';
import '../../models/user_model.dart';
import '../../repositories/appointment_repository.dart';
import '../../repositories/auth_repository.dart';
import '../../repositories/patient_repository.dart';
import '../../services/dio_client_service.dart';
import '../widgets/emergency_banner.dart';

/// Appointments, Clinic Waiting Queue နှင့် Tele-Health Launch Screen (FR-APT, FR-TELE)။
class AppointmentsScreen extends StatefulWidget {
  const AppointmentsScreen({
    super.key,
    required this.currentUser,
    required this.lang,
  });

  final UserModel currentUser;
  final String lang;

  @override
  State<AppointmentsScreen> createState() => _AppointmentsScreenState();
}

class _AppointmentsScreenState extends State<AppointmentsScreen> {
  bool _queueOnly = false;

  @override
  void initState() {
    super.initState();
    context.read<AppointmentBloc>().add(AppointmentsLoaded(queueOnly: _queueOnly));
  }

  Future<void> _openTelehealthSession(String appointmentId) async {
    final repo = context.read<AppointmentRepository>();
    try {
      final session = await repo.getOrCreateTelehealthSession(appointmentId);
      if (!mounted) return;
      showDialog<void>(
        context: context,
        builder: (ctx) => AlertDialog(
          title: Text(AppStrings.t(widget.lang, 'telehealth')),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              EmergencyBanner(
                title: 'Emergency Care Guidance',
                message: session.emergencyGuidance.isNotEmpty
                    ? session.emergencyGuidance
                    : AppStrings.t(widget.lang, 'telehealth_emergency_notice'),
              ),
              Row(
                children: [
                  const Icon(Icons.wifi, color: AppColors.pendingBlue),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      session.connectivityNotice.isNotEmpty
                          ? session.connectivityNotice
                          : AppStrings.t(widget.lang, 'telehealth_connectivity_notice'),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Text('Provider: ${session.providerName} · Status: ${session.status}'),
              const SizedBox(height: 6),
              SelectableText(
                session.meetingUrl,
                style: const TextStyle(
                  color: AppColors.knowledgePrimary,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
          actions: [
            FilledButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('OK'),
            ),
          ],
        ),
      );
    } on ApiException catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message)));
    }
  }

  Future<void> _openBookDialog() async {
    final patRepo = context.read<PatientRepository>();
    final authRepo = context.read<AuthRepository>();

    List<PatientModel> patients = const [];
    List<Map<String, dynamic>> doctors = const [];
    try {
      if (widget.currentUser.isStaff) {
        patients = await patRepo.searchPatients();
      } else {
        final own = await patRepo.getMyPatientProfile();
        patients = [own];
      }
    } catch (_) {}
    try {
      doctors = await authRepo.fetchDoctors();
    } catch (_) {}

    if (!mounted) return;

    var selectedPatientId = patients.isNotEmpty ? patients.first.id : '';
    var selectedDoctorId = doctors.isNotEmpty ? (doctors.first['id'] as String) : '';
    final patManualCtrl = TextEditingController(text: selectedPatientId);
    final docManualCtrl = TextEditingController(text: selectedDoctorId);
    final reasonCtrl = TextEditingController();
    var visitType = 'CLINIC';
    var scheduledLocal = DateTime.now().add(const Duration(hours: 2));

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: Text(AppStrings.t(widget.lang, 'appointments')),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (patients.isNotEmpty)
                  DropdownButtonFormField<String>(
                    initialValue: selectedPatientId,
                    decoration: const InputDecoration(labelText: 'Patient'),
                    items: patients
                        .map(
                          (p) => DropdownMenuItem(
                            value: p.id,
                            child: Text('${p.fullName} (${p.clinicPatientNo})'),
                          ),
                        )
                        .toList(),
                    onChanged: (v) => setLocal(() => selectedPatientId = v ?? ''),
                  )
                else
                  TextField(
                    controller: patManualCtrl,
                    decoration: const InputDecoration(labelText: 'Patient UUID'),
                  ),
                const SizedBox(height: 8),
                if (doctors.isNotEmpty)
                  DropdownButtonFormField<String>(
                    initialValue: selectedDoctorId,
                    decoration: const InputDecoration(labelText: 'Doctor'),
                    items: doctors
                        .map(
                          (d) => DropdownMenuItem(
                            value: d['id'] as String,
                            child: Text('${d['full_name']}'),
                          ),
                        )
                        .toList(),
                    onChanged: (v) => setLocal(() => selectedDoctorId = v ?? ''),
                  )
                else
                  TextField(
                    controller: docManualCtrl,
                    decoration: const InputDecoration(labelText: 'Doctor UUID'),
                  ),
                const SizedBox(height: 8),
                DropdownButtonFormField<String>(
                  initialValue: visitType,
                  decoration: const InputDecoration(labelText: 'Visit Type'),
                  items: const [
                    DropdownMenuItem(value: 'CLINIC', child: Text('CLINIC')),
                    DropdownMenuItem(value: 'TELEHEALTH', child: Text('TELEHEALTH')),
                  ],
                  onChanged: (v) => setLocal(() => visitType = v ?? 'CLINIC'),
                ),
                const SizedBox(height: 8),
                ListTile(
                  contentPadding: EdgeInsets.zero,
                  leading: const Icon(Icons.schedule),
                  title: const Text('Scheduled Time'),
                  subtitle: Text(scheduledLocal.toString().substring(0, 16)),
                  trailing: TextButton(
                    onPressed: () async {
                      final pickedDate = await showDatePicker(
                        context: ctx,
                        initialDate: scheduledLocal,
                        firstDate: DateTime.now().subtract(const Duration(days: 1)),
                        lastDate: DateTime.now().add(const Duration(days: 365)),
                      );
                      if (pickedDate == null || !ctx.mounted) return;
                      final pickedTime = await showTimePicker(
                        context: ctx,
                        initialTime: TimeOfDay.fromDateTime(scheduledLocal),
                      );
                      if (pickedTime == null) return;
                      setLocal(() {
                        scheduledLocal = DateTime(
                          pickedDate.year,
                          pickedDate.month,
                          pickedDate.day,
                          pickedTime.hour,
                          pickedTime.minute,
                        );
                      });
                    },
                    child: const Text('Pick'),
                  ),
                ),
                const SizedBox(height: 8),
                TextField(
                  controller: reasonCtrl,
                  decoration: const InputDecoration(labelText: 'Reason for visit'),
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
              onPressed: () => Navigator.pop(ctx, true),
              child: Text(AppStrings.t(widget.lang, 'confirm')),
            ),
          ],
        ),
      ),
    );

    final finalPatId = patients.isNotEmpty ? selectedPatientId : patManualCtrl.text.trim();
    final finalDocId = doctors.isNotEmpty ? selectedDoctorId : docManualCtrl.text.trim();

    if (ok == true && mounted && finalPatId.isNotEmpty && finalDocId.isNotEmpty) {
      context.read<AppointmentBloc>().add(
            AppointmentBooked(
              patientId: finalPatId,
              doctorId: finalDocId,
              scheduledAt: scheduledLocal.toUtc(),
              visitType: visitType,
              reasonForVisit: reasonCtrl.text.trim(),
            ),
          );
    }
  }

  @override
  Widget build(BuildContext context) {
    final isStaff = widget.currentUser.isStaff;
    final canTelehealth = !widget.currentUser.hasRole('RECEPTIONIST') ||
        widget.currentUser.hasRole('DOCTOR') ||
        widget.currentUser.hasRole('NURSE');

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(12),
          child: Row(
            children: [
              FilterChip(
                label: const Text('Waiting Queue Only'),
                selected: _queueOnly,
                onSelected: (val) {
                  setState(() => _queueOnly = val);
                  context.read<AppointmentBloc>().add(AppointmentsLoaded(queueOnly: val));
                },
              ),
              const Spacer(),
              FilledButton.icon(
                onPressed: _openBookDialog,
                icon: const Icon(Icons.add_box_outlined),
                label: const Text('Book'),
              ),
            ],
          ),
        ),
        Expanded(
          child: BlocConsumer<AppointmentBloc, AppointmentState>(
            listener: (context, state) {
              if (state is AppointmentListState) {
                context.read<SyncBloc>().add(const SyncOutboxRefreshed());
              }
            },
            builder: (context, state) {
              if (state is AppointmentLoading) {
                return const Center(child: CircularProgressIndicator());
              }
              if (state is AppointmentError) {
                return Center(
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(state.message, style: const TextStyle(color: AppColors.dangerRed)),
                      const SizedBox(height: 12),
                      FilledButton.icon(
                        onPressed: () => context
                            .read<AppointmentBloc>()
                            .add(AppointmentsLoaded(queueOnly: _queueOnly)),
                        icon: const Icon(Icons.refresh),
                        label: const Text('Retry'),
                      ),
                    ],
                  ),
                );
              }
              if (state is AppointmentListState) {
                return ListView(
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  children: [
                    if (state.noticeMessage != null)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 8),
                        child: Text(
                          state.noticeMessage!,
                          style: const TextStyle(
                            color: AppColors.clinicalPrimary,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                    ...state.appointments.map(
                      (a) => Card(
                        margin: const EdgeInsets.only(bottom: 10),
                        child: Padding(
                          padding: const EdgeInsets.all(12),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Icon(
                                    a.visitType == 'TELEHEALTH'
                                        ? Icons.video_call
                                        : Icons.local_hospital,
                                    color: AppColors.clinicalPrimary,
                                  ),
                                  const SizedBox(width: 10),
                                  Expanded(
                                    child: Column(
                                      crossAxisAlignment: CrossAxisAlignment.start,
                                      children: [
                                        Text(
                                          '${a.visitType} · ${a.status}'
                                          '${a.queueNumber != null ? ' (Queue #${a.queueNumber})' : ''}',
                                          style: const TextStyle(fontWeight: FontWeight.w600),
                                        ),
                                        const SizedBox(height: 2),
                                        Text(
                                          'Scheduled: ${a.scheduledAt.toLocal().toString().substring(0, 16)}'
                                          '${(a.reasonForVisit ?? '').isNotEmpty ? '\n${a.reasonForVisit}' : ''}',
                                          style: const TextStyle(fontSize: 13),
                                        ),
                                      ],
                                    ),
                                  ),
                                ],
                              ),
                              const SizedBox(height: 6),
                              Wrap(
                                spacing: 4,
                                runSpacing: 4,
                                children: [
                                  if (a.visitType == 'TELEHEALTH' && canTelehealth)
                                    IconButton(
                                      tooltip: 'Tele-Health Link',
                                      icon: const Icon(Icons.videocam),
                                      onPressed: () => _openTelehealthSession(a.id),
                                    ),
                                  if (isStaff && a.status == 'BOOKED')
                                    TextButton(
                                      onPressed: () => context.read<AppointmentBloc>().add(
                                            AppointmentStatusChanged(
                                              appointmentId: a.id,
                                              nextStatus: 'CHECKED_IN',
                                            ),
                                          ),
                                      child: const Text('Check-in'),
                                    ),
                                  if (isStaff && a.status == 'CHECKED_IN')
                                    TextButton(
                                      onPressed: () => context.read<AppointmentBloc>().add(
                                            AppointmentStatusChanged(
                                              appointmentId: a.id,
                                              nextStatus: 'IN_PROGRESS',
                                            ),
                                          ),
                                      child: const Text('Start'),
                                    ),
                                  if (isStaff && a.status == 'IN_PROGRESS')
                                    TextButton(
                                      onPressed: () => context.read<AppointmentBloc>().add(
                                            AppointmentStatusChanged(
                                              appointmentId: a.id,
                                              nextStatus: 'COMPLETED',
                                            ),
                                          ),
                                      child: const Text('Complete'),
                                    ),
                                  if (a.status == 'BOOKED' || a.status == 'CHECKED_IN')
                                    IconButton(
                                      tooltip: 'Cancel Appointment',
                                      icon: const Icon(
                                        Icons.cancel_outlined,
                                        color: AppColors.dangerRed,
                                      ),
                                      onPressed: () => context.read<AppointmentBloc>().add(
                                            AppointmentStatusChanged(
                                              appointmentId: a.id,
                                              nextStatus: 'CANCELLED',
                                            ),
                                          ),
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
