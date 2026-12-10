import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/auth_repository.dart';
import '../../services/dio_client_service.dart';
import 'auth_event.dart';
import 'auth_state.dart';

/// Authentication နှင့် 72h Offline Session TTL BLoC။
class AuthBloc extends Bloc<AuthEvent, AuthState> {
  AuthBloc({required this._authRepository})
      : super(const AuthInitial()) {
    on<AuthSessionChecked>(_onSessionChecked);
    on<AuthLoginRequested>(_onLogin);
    on<AuthRegisterRequested>(_onRegister);
    on<AuthLogoutRequested>(_onLogout);
    on<AuthSessionExpired>(_onSessionExpired);
    on<AuthFaceAuthenticated>(_onFaceAuthenticated);
  }

  final AuthRepository _authRepository;

  Future<void> _onSessionChecked(
    AuthSessionChecked event,
    Emitter<AuthState> emit,
  ) async {
    emit(const AuthLoading());
    final res = await _authRepository.restoreSession();
    if (res.user != null) {
      emit(AuthAuthenticated(res.user!));
    } else {
      emit(AuthUnauthenticated(offlineSessionExpired: res.sessionLockedExpired));
    }
  }

  Future<void> _onLogin(
    AuthLoginRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(const AuthLoading());
    try {
      final user = await _authRepository.login(event.email, event.password);
      emit(AuthAuthenticated(user));
    } on ApiException catch (e) {
      emit(AuthUnauthenticated(errorMessage: e.message));
    } catch (e) {
      emit(AuthUnauthenticated(errorMessage: e.toString()));
    }
  }

  Future<void> _onRegister(
    AuthRegisterRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(const AuthLoading());
    try {
      final user = await _authRepository.registerPatient(
        email: event.email,
        password: event.password,
        fullName: event.fullName,
        phone: event.phone,
      );
      emit(AuthAuthenticated(user));
    } on ApiException catch (e) {
      emit(AuthUnauthenticated(errorMessage: e.message));
    } catch (e) {
      emit(AuthUnauthenticated(errorMessage: e.toString()));
    }
  }

  Future<void> _onLogout(
    AuthLogoutRequested event,
    Emitter<AuthState> emit,
  ) async {
    emit(const AuthLoading());
    await _authRepository.logout();
    emit(const AuthUnauthenticated());
  }

  Future<void> _onSessionExpired(
    AuthSessionExpired event,
    Emitter<AuthState> emit,
  ) async {
    emit(const AuthUnauthenticated(
      errorMessage: 'Session သက်တမ်းကုန်ဆုံးသွားပါသဖြင့် ပြန်လည် Login ဝင်ပါ။',
    ));
  }

  void _onFaceAuthenticated(
    AuthFaceAuthenticated event,
    Emitter<AuthState> emit,
  ) {
    emit(AuthAuthenticated(event.user));
  }
}
