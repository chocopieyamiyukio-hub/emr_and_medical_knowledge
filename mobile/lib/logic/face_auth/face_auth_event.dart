import 'dart:typed_data';

import 'package:equatable/equatable.dart';

sealed class FaceAuthEvent extends Equatable {
  const FaceAuthEvent();
  @override
  List<Object?> get props => [];
}

class FaceStatusRequested extends FaceAuthEvent {
  const FaceStatusRequested();
}

class FaceChallengeRequested extends FaceAuthEvent {
  const FaceChallengeRequested({required this.purpose, this.userHint});
  final String purpose;
  final String? userHint;
  @override
  List<Object?> get props => [purpose, userHint];
}

class FaceEnrollSubmitted extends FaceAuthEvent {
  const FaceEnrollSubmitted({
    required this.challengeId,
    required this.currentPassword,
    required this.frames,
    required this.grantConsentFirst,
  });
  final String challengeId;
  final String currentPassword;
  final List<Uint8List> frames;
  final bool grantConsentFirst;
  @override
  List<Object?> get props => [challengeId, frames.length, grantConsentFirst];
}

class FaceVerifySubmitted extends FaceAuthEvent {
  const FaceVerifySubmitted({
    required this.userHint,
    required this.challengeId,
    required this.frames,
    this.password,
  });
  final String userHint;
  final String challengeId;
  final List<Uint8List> frames;
  final String? password;
  @override
  List<Object?> get props => [userHint, challengeId, frames.length];
}

class FaceEnrollmentDeleted extends FaceAuthEvent {
  const FaceEnrollmentDeleted({this.revokeConsent = false});
  final bool revokeConsent;
  @override
  List<Object?> get props => [revokeConsent];
}

class FaceAuthReset extends FaceAuthEvent {
  const FaceAuthReset();
}
