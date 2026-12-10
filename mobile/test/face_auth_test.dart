import 'dart:typed_data';

import 'package:bloc_test/bloc_test.dart';
import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mocktail/mocktail.dart';
import 'package:smart_clinic_emr/logic/face_auth/face_auth_bloc.dart';
import 'package:smart_clinic_emr/logic/face_auth/face_auth_event.dart';
import 'package:smart_clinic_emr/logic/face_auth/face_auth_state.dart';
import 'package:smart_clinic_emr/models/user_model.dart';
import 'package:smart_clinic_emr/repositories/face_auth_repository.dart';
import 'package:smart_clinic_emr/services/dio_client_service.dart';
import 'package:smart_clinic_emr/services/secure_storage_service.dart';

class MockFaceAuthRepository extends Mock implements FaceAuthRepository {}

void main() {
  late MockFaceAuthRepository repo;

  final testUser = UserModel(
    id: '11111111-1111-1111-1111-111111111111',
    email: 'doctor@clinic.mm',
    fullName: 'Dr. Kyaw',
    isActive: true,
    roles: const ['DOCTOR'],
    permissions: const [],
  );

  setUp(() {
    repo = MockFaceAuthRepository();
  });

  group('FaceAuthBloc', () {
    blocTest<FaceAuthBloc, FaceAuthState>(
      'emits FaceChallengeReady on FaceChallengeRequested',
      build: () {
        when(
          () => repo.requestChallenge(purpose: 'VERIFY', userHint: 'doctor@clinic.mm'),
        ).thenAnswer(
          (_) async => const FaceChallengeModel(
            challengeId: 'ch-1',
            purpose: 'VERIFY',
            actions: ['blink', 'turn_left'],
            expiresInSeconds: 60,
          ),
        );
        return FaceAuthBloc(repository: repo);
      },
      act: (bloc) => bloc.add(
        const FaceChallengeRequested(purpose: 'VERIFY', userHint: 'doctor@clinic.mm'),
      ),
      expect: () => [
        const FaceAuthBusy(),
        const FaceChallengeReady(
          FaceChallengeModel(
            challengeId: 'ch-1',
            purpose: 'VERIFY',
            actions: ['blink', 'turn_left'],
            expiresInSeconds: 60,
          ),
        ),
      ],
    );

    blocTest<FaceAuthBloc, FaceAuthState>(
      'emits FaceVerifySuccess on valid 1:1 face verification',
      build: () {
        when(
          () => repo.verifyFace(
            userHint: 'doctor@clinic.mm',
            challengeId: 'ch-1',
            frames: any(named: 'frames'),
            password: null,
          ),
        ).thenAnswer((_) async => testUser);
        return FaceAuthBloc(repository: repo);
      },
      act: (bloc) => bloc.add(
        FaceVerifySubmitted(
          userHint: 'doctor@clinic.mm',
          challengeId: 'ch-1',
          frames: [Uint8List.fromList([1, 2, 3])],
        ),
      ),
      expect: () => [
        const FaceAuthBusy(),
        FaceVerifySuccess(testUser),
      ],
    );

    blocTest<FaceAuthBloc, FaceAuthState>(
      'emits FaceAdminPasswordRequired when backend returns ADMIN_PASSWORD_REQUIRED',
      build: () {
        when(
          () => repo.verifyFace(
            userHint: 'admin@clinic.mm',
            challengeId: 'ch-2',
            frames: any(named: 'frames'),
            password: null,
          ),
        ).thenThrow(
          ApiException(
            statusCode: 403,
            code: 'ADMIN_PASSWORD_REQUIRED',
            message: 'ADMIN requires Face + Password',
          ),
        );
        return FaceAuthBloc(repository: repo);
      },
      act: (bloc) => bloc.add(
        FaceVerifySubmitted(
          userHint: 'admin@clinic.mm',
          challengeId: 'ch-2',
          frames: [Uint8List.fromList([1, 2, 3])],
        ),
      ),
      expect: () => [
        const FaceAuthBusy(),
        const FaceAdminPasswordRequired(message: 'ADMIN requires Face + Password'),
      ],
    );

    blocTest<FaceAuthBloc, FaceAuthState>(
      'grants consent and enrolls frames on FaceEnrollSubmitted',
      build: () {
        when(() => repo.grantConsent()).thenAnswer((_) async {});
        when(
          () => repo.enrollFace(
            challengeId: 'ch-3',
            currentPassword: 'Password123!',
            frames: any(named: 'frames'),
          ),
        ).thenAnswer(
          (_) async => const FaceEnrollmentStatus(
            enrolled: true,
            hasConsent: true,
            enrollmentId: 'enr-1',
            templateCount: 3,
          ),
        );
        return FaceAuthBloc(repository: repo);
      },
      act: (bloc) => bloc.add(
        FaceEnrollSubmitted(
          challengeId: 'ch-3',
          currentPassword: 'Password123!',
          frames: [
            Uint8List.fromList([1]),
            Uint8List.fromList([2]),
            Uint8List.fromList([3]),
          ],
          grantConsentFirst: true,
        ),
      ),
      expect: () => [
        const FaceAuthBusy(),
        const FaceEnrollSuccess(
          FaceEnrollmentStatus(
            enrolled: true,
            hasConsent: true,
            enrollmentId: 'enr-1',
            templateCount: 3,
          ),
        ),
      ],
    );
  });

  group('DioClientService 401 refresh exclusion', () {
    test('does not trigger session expiration on 401 from /face/verify', () async {
      final memory = <String, String>{};
      final storage = SecureStorageService(inMemoryFallback: memory);
      await storage.saveSession(
        accessToken: 'existing-at',
        refreshToken: 'existing-rt',
        user: testUser,
      );

      final dio = Dio(BaseOptions(baseUrl: 'http://localhost:8000'));
      dio.interceptors.add(
        InterceptorsWrapper(
          onRequest: (options, handler) {
            handler.reject(
              DioException(
                requestOptions: options,
                response: Response<Map<String, dynamic>>(
                  requestOptions: options,
                  statusCode: 401,
                  data: {
                    'error': {
                      'code': 'FACE_VERIFICATION_FAILED',
                      'message': 'Verification failed',
                    },
                  },
                ),
                type: DioExceptionType.badResponse,
              ),
            );
          },
        ),
      );

      final clientService = DioClientService(secureStorage: storage, dio: dio);
      var expiredFired = false;
      final sub = clientService.onSessionExpired.listen((_) => expiredFired = true);

      await expectLater(
        () => clientService.client.post<dynamic>('/api/v1/face/verify'),
        throwsA(isA<DioException>()),
      );
      await Future<void>.delayed(const Duration(milliseconds: 20));
      expect(expiredFired, isFalse);
      expect(await storage.getAccessToken(), equals('existing-at'));
      await sub.cancel();
    });
  });
}
