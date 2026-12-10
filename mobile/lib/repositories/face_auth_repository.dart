import 'dart:typed_data';

import 'package:dio/dio.dart';

import '../constants/api_endpoints.dart';
import '../models/user_model.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';
import '../services/secure_storage_service.dart';
import 'auth_repository.dart';

class FaceChallengeModel {
  const FaceChallengeModel({
    required this.challengeId,
    required this.purpose,
    required this.actions,
    required this.expiresInSeconds,
  });

  final String challengeId;
  final String purpose;
  final List<String> actions;
  final int expiresInSeconds;

  factory FaceChallengeModel.fromJson(Map<String, dynamic> json) {
    return FaceChallengeModel(
      challengeId: json['challenge_id'] as String,
      purpose: json['purpose'] as String,
      actions: List<String>.from(json['actions'] as List),
      expiresInSeconds: (json['expires_in_seconds'] as int?) ?? 60,
    );
  }
}

class FaceEnrollmentStatus {
  const FaceEnrollmentStatus({
    required this.enrolled,
    required this.hasConsent,
    this.enrollmentId,
    this.modelName,
    this.modelVersion,
    this.templateCount = 0,
  });

  final bool enrolled;
  final bool hasConsent;
  final String? enrollmentId;
  final String? modelName;
  final String? modelVersion;
  final int templateCount;

  factory FaceEnrollmentStatus.fromJson(Map<String, dynamic> json) {
    return FaceEnrollmentStatus(
      enrolled: json['enrolled'] as bool? ?? false,
      hasConsent: json['has_consent'] as bool? ?? false,
      enrollmentId: json['enrollment_id'] as String?,
      modelName: json['model_name'] as String?,
      modelVersion: json['model_version'] as String?,
      templateCount: (json['template_count'] as int?) ?? 0,
    );
  }
}

/// Face Authentication REST Repository (1:1 Verify, Consent, Enrollment)။
class FaceAuthRepository {
  FaceAuthRepository({
    required this._dioClient,
    required this._authRepository,
    required this._secureStorage,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final AuthRepository _authRepository;
  final SecureStorageService _secureStorage;
  final ConnectivityService _connectivity;

  Future<bool> isOnline() => _connectivity.isOnline();
  Future<String?> getSavedUserHint() => _secureStorage.getFaceUserHint();
  Future<void> saveUserHint(String hint) => _secureStorage.saveFaceUserHint(hint);

  Future<FaceChallengeModel> requestChallenge({
    required String purpose,
    String? userHint,
  }) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.faceChallenge,
        data: {
          'purpose': purpose,
          if (userHint != null && userHint.trim().isNotEmpty)
            'user_hint': userHint.trim(),
          'device_name': 'Flutter Mobile Client',
        },
      );
      return FaceChallengeModel.fromJson(res.data!);
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<void> grantConsent({String consentVersion = '1.0'}) async {
    try {
      await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.faceConsent,
        data: {
          'consent_version': consentVersion,
          'granted_via': 'mobile_app',
        },
      );
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<FaceEnrollmentStatus> getEnrollmentStatus() async {
    try {
      final res = await _dioClient.client.get<Map<String, dynamic>>(
        ApiEndpoints.faceEnrollment,
      );
      return FaceEnrollmentStatus.fromJson(res.data!);
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<FaceEnrollmentStatus> enrollFace({
    required String challengeId,
    required String currentPassword,
    required List<Uint8List> frames,
  }) async {
    final form = FormData.fromMap({
      'challenge_id': challengeId,
      'current_password': currentPassword,
      'frames': [
        for (var i = 0; i < frames.length; i++)
          MultipartFile.fromBytes(
            frames[i],
            filename: 'enroll_$i.jpg',
            contentType: DioMediaType('image', 'jpeg'),
          ),
      ],
    });
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.faceEnroll,
        data: form,
        options: Options(contentType: 'multipart/form-data'),
      );
      final data = res.data!;
      return FaceEnrollmentStatus(
        enrolled: true,
        hasConsent: true,
        enrollmentId: data['enrollment_id'] as String?,
        modelName: data['model_name'] as String?,
        modelVersion: data['model_version'] as String?,
        templateCount: (data['template_count'] as int?) ?? frames.length,
      );
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<UserModel> verifyFace({
    required String userHint,
    required String challengeId,
    required List<Uint8List> frames,
    String? password,
  }) async {
    final form = FormData.fromMap({
      'user_hint': userHint.trim(),
      'challenge_id': challengeId,
      'device_name': 'Flutter Mobile Client',
      if (password != null && password.isNotEmpty) 'password': password,
      'frames': [
        for (var i = 0; i < frames.length; i++)
          MultipartFile.fromBytes(
            frames[i],
            filename: 'verify_$i.jpg',
            contentType: DioMediaType('image', 'jpeg'),
          ),
      ],
    });
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.faceVerify,
        data: form,
        options: Options(contentType: 'multipart/form-data'),
      );
      return await _authRepository.persistTokenResponse(res.data!);
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<void> deleteEnrollment({bool revokeConsent = false}) async {
    try {
      await _dioClient.client.delete<void>(
        ApiEndpoints.faceEnrollment,
        queryParameters: {'revoke_consent': revokeConsent},
      );
      await _secureStorage.clearFaceUserHint();
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }
}
