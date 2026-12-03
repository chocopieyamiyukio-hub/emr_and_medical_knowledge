import 'package:equatable/equatable.dart';

import '../../models/user_model.dart';

/// Authentication States (Authenticated, Unauthenticated, Offline Session Expired Lock - TC-024)။
sealed class AuthState extends Equatable {
  const AuthState();
  @override
  List<Object?> get props => [];
}

class AuthInitial extends AuthState {
  const AuthInitial();
}

class AuthLoading extends AuthState {
  const AuthLoading();
}

class AuthAuthenticated extends AuthState {
  const AuthAuthenticated(this.user);
  final UserModel user;
  @override
  List<Object?> get props => [user];
}

class AuthUnauthenticated extends AuthState {
  const AuthUnauthenticated({this.errorMessage, this.offlineSessionExpired = false});
  final String? errorMessage;
  final bool offlineSessionExpired;
  @override
  List<Object?> get props => [errorMessage, offlineSessionExpired];
}
