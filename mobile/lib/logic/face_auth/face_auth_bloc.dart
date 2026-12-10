import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/face_auth_repository.dart';
import '../../services/dio_client_service.dart';
import 'face_auth_event.dart';
import 'face_auth_state.dart';

/// Face Authentication BLoC (Challenge, Consent, Enrollment, 1:1 Verify)။
class FaceAuthBloc extends Bloc<FaceAuthEvent, FaceAuthState> {
  FaceAuthBloc({required this._repository}) : super(const FaceAuthIdle()) {
    on<FaceStatusRequested>(_onStatusRequested);
    on<FaceChallengeRequested>(_onChallengeRequested);
    on<FaceEnrollSubmitted>(_onEnrollSubmitted);
    on<FaceVerifySubmitted>(_onVerifySubmitted);
    on<FaceEnrollmentDeleted>(_onEnrollmentDeleted);
    on<FaceAuthReset>((_, emit) => emit(const FaceAuthIdle()));
  }

  final FaceAuthRepository _repository;

  Future<void> _onStatusRequested(
    FaceStatusRequested event,
    Emitter<FaceAuthState> emit,
  ) async {
    emit(const FaceAuthBusy());
    try {
      final status = await _repository.getEnrollmentStatus();
      emit(FaceAuthIdle(status: status));
    } on ApiException catch (e) {
      final reasons = (e.details is Map && (e.details as Map)['reasons'] is List)
          ? ((e.details as Map)['reasons'] as List).join(', ')
          : '';
      final msg = reasons.isNotEmpty ? '${e.message} ($reasons)' : e.message;
      emit(FaceAuthFailure(code: e.code, message: msg));
    } catch (e) {
      emit(FaceAuthFailure(code: 'UNKNOWN', message: e.toString()));
    }
  }

  Future<void> _onChallengeRequested(
    FaceChallengeRequested event,
    Emitter<FaceAuthState> emit,
  ) async {
    emit(const FaceAuthBusy());
    try {
      final challenge = await _repository.requestChallenge(
        purpose: event.purpose,
        userHint: event.userHint,
      );
      emit(FaceChallengeReady(challenge));
    } on ApiException catch (e) {
      final reasons = (e.details is Map && (e.details as Map)['reasons'] is List)
          ? ((e.details as Map)['reasons'] as List).join(', ')
          : '';
      final msg = reasons.isNotEmpty ? '${e.message} ($reasons)' : e.message;
      emit(FaceAuthFailure(code: e.code, message: msg));
    } catch (e) {
      emit(FaceAuthFailure(code: 'UNKNOWN', message: e.toString()));
    }
  }

  Future<void> _onEnrollSubmitted(
    FaceEnrollSubmitted event,
    Emitter<FaceAuthState> emit,
  ) async {
    emit(const FaceAuthBusy());
    try {
      if (event.grantConsentFirst) {
        await _repository.grantConsent();
      }
      final status = await _repository.enrollFace(
        challengeId: event.challengeId,
        currentPassword: event.currentPassword,
        frames: event.frames,
      );
      emit(FaceEnrollSuccess(status));
    } on ApiException catch (e) {
      final reasons = (e.details is Map && (e.details as Map)['reasons'] is List)
          ? ((e.details as Map)['reasons'] as List).join(', ')
          : '';
      final msg = reasons.isNotEmpty ? '${e.message} ($reasons)' : e.message;
      emit(FaceAuthFailure(code: e.code, message: msg));
    } catch (e) {
      emit(FaceAuthFailure(code: 'UNKNOWN', message: e.toString()));
    }
  }

  Future<void> _onVerifySubmitted(
    FaceVerifySubmitted event,
    Emitter<FaceAuthState> emit,
  ) async {
    emit(const FaceAuthBusy());
    try {
      final user = await _repository.verifyFace(
        userHint: event.userHint,
        challengeId: event.challengeId,
        frames: event.frames,
        password: event.password,
      );
      emit(FaceVerifySuccess(user));
    } on ApiException catch (e) {
      if (e.code == 'ADMIN_PASSWORD_REQUIRED') {
        emit(FaceAdminPasswordRequired(message: e.message));
      } else {
        emit(FaceAuthFailure(code: e.code, message: e.message));
      }
    } catch (e) {
      emit(FaceAuthFailure(code: 'UNKNOWN', message: e.toString()));
    }
  }

  Future<void> _onEnrollmentDeleted(
    FaceEnrollmentDeleted event,
    Emitter<FaceAuthState> emit,
  ) async {
    emit(const FaceAuthBusy());
    try {
      await _repository.deleteEnrollment(revokeConsent: event.revokeConsent);
      emit(const FaceAuthIdle(
        status: FaceEnrollmentStatus(enrolled: false, hasConsent: false),
      ));
    } on ApiException catch (e) {
      final reasons = (e.details is Map && (e.details as Map)['reasons'] is List)
          ? ((e.details as Map)['reasons'] as List).join(', ')
          : '';
      final msg = reasons.isNotEmpty ? '${e.message} ($reasons)' : e.message;
      emit(FaceAuthFailure(code: e.code, message: msg));
    } catch (e) {
      emit(FaceAuthFailure(code: 'UNKNOWN', message: e.toString()));
    }
  }
}
