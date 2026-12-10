import 'package:equatable/equatable.dart';

import '../../models/user_model.dart';

/// Authentication BLoC Events (FR-AUTH-001..009)။
sealed class AuthEvent extends Equatable {
  const AuthEvent();
  @override
  List<Object?> get props => [];
}

class AuthSessionChecked extends AuthEvent {
  const AuthSessionChecked();
}

class AuthLoginRequested extends AuthEvent {
  const AuthLoginRequested({required this.email, required this.password});
  final String email;
  final String password;
  @override
  List<Object?> get props => [email, password];
}

class AuthRegisterRequested extends AuthEvent {
  const AuthRegisterRequested({
    required this.email,
    required this.password,
    required this.fullName,
    this.phone,
  });
  final String email;
  final String password;
  final String fullName;
  final String? phone;
  @override
  List<Object?> get props => [email, fullName, phone];
}

class AuthLogoutRequested extends AuthEvent {
  const AuthLogoutRequested();
}

class AuthSessionExpired extends AuthEvent {
  const AuthSessionExpired();
}

class AuthFaceAuthenticated extends AuthEvent {
  const AuthFaceAuthenticated(this.user);
  final UserModel user;
  @override
  List<Object?> get props => [user];
}
