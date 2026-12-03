import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/appointment_repository.dart';
import '../../services/dio_client_service.dart';
import 'appointment_event.dart';
import 'appointment_state.dart';

/// Appointment Scheduling နှင့် Waiting Queue BLoC။
class AppointmentBloc extends Bloc<AppointmentEvent, AppointmentState> {
  AppointmentBloc({required AppointmentRepository appointmentRepository})
      : _repo = appointmentRepository,
        super(const AppointmentInitial()) {
    on<AppointmentsLoaded>(_onLoad);
    on<AppointmentBooked>(_onBook);
    on<AppointmentStatusChanged>(_onStatusChange);
  }

  final AppointmentRepository _repo;

  Future<void> _onLoad(
    AppointmentsLoaded event,
    Emitter<AppointmentState> emit,
  ) async {
    emit(const AppointmentLoading());
    try {
      final items = await _repo.listAppointments(
        patientId: event.patientId,
        queueOnly: event.queueOnly,
      );
      emit(AppointmentListState(items));
    } on ApiException catch (e) {
      emit(AppointmentError(e.message));
    } catch (e) {
      emit(AppointmentError(e.toString()));
    }
  }

  Future<void> _onBook(
    AppointmentBooked event,
    Emitter<AppointmentState> emit,
  ) async {
    emit(const AppointmentLoading());
    try {
      final created = await _repo.createAppointment(
        patientId: event.patientId,
        doctorId: event.doctorId,
        scheduledAt: event.scheduledAt,
        durationMinutes: event.durationMinutes,
        visitType: event.visitType,
        reasonForVisit: event.reasonForVisit,
      );
      final items = await _repo.listAppointments();
      final msg = created.status == 'PENDING_SYNC'
          ? 'Offline ရက်ချိန်း PENDING_SYNC အဖြစ် သိမ်းဆည်းပြီးပါပြီ။'
          : 'ရက်ချိန်း အောင်မြင်စွာ မှတ်တမ်းတင်ပြီးပါပြီ။';
      emit(AppointmentListState(items, noticeMessage: msg));
    } on ApiException catch (e) {
      emit(AppointmentError(e.message));
    } catch (e) {
      emit(AppointmentError(e.toString()));
    }
  }

  Future<void> _onStatusChange(
    AppointmentStatusChanged event,
    Emitter<AppointmentState> emit,
  ) async {
    emit(const AppointmentLoading());
    try {
      await _repo.transitionStatus(event.appointmentId, event.nextStatus);
      final items = await _repo.listAppointments();
      emit(AppointmentListState(items, noticeMessage: 'Status Updated: ${event.nextStatus}'));
    } on ApiException catch (e) {
      emit(AppointmentError(e.message));
    } catch (e) {
      emit(AppointmentError(e.toString()));
    }
  }
}
