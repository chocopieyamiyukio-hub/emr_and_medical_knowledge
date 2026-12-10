import 'package:equatable/equatable.dart';

import '../../models/user_model.dart';
import '../../repositories/face_auth_repository.dart';

sealed class FaceAuthState extends Equatable {
  const FaceAuthState();
  @override
  List<Object?> get props => [];
}

class FaceAuthIdle extends FaceAuthState {
  const FaceAuthIdle({this.status});
  final FaceEnrollmentStatus? status;
  @override
  List<Object?> get props => [status?.enrolled, status?.templateCount];
}

class FaceAuthBusy extends FaceAuthState {
  const FaceAuthBusy({this.message});
  final String? message;
  @override
  List<Object?> get props => [message];
}

class FaceChallengeReady extends FaceAuthState {
  const FaceChallengeReady(this.challenge);
  final FaceChallengeModel challenge;
  @override
  List<Object?> get props => [challenge.challengeId, challenge.actions];
}

class FaceEnrollSuccess extends FaceAuthState {
  const FaceEnrollSuccess(this.status);
  final FaceEnrollmentStatus status;
  @override
  List<Object?> get props => [status.enrollmentId, status.templateCount];
}

class FaceVerifySuccess extends FaceAuthState {
  const FaceVerifySuccess(this.user);
  final UserModel user;
  @override
  List<Object?> get props => [user.id];
}

class FaceAdminPasswordRequired extends FaceAuthState {
  const FaceAdminPasswordRequired({required this.message});
  final String message;
  @override
  List<Object?> get props => [message];
}

class FaceAuthFailure extends FaceAuthState {
  const FaceAuthFailure({required this.code, required this.message});
  final String code;
  final String message;
  @override
  List<Object?> get props => [code, message];
}
