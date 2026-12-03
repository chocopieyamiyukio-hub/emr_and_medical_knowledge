import 'package:dio/dio.dart';

import '../constants/api_endpoints.dart';
import '../models/user_model.dart';
import '../services/clinical_db_service.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';
import '../services/secure_storage_service.dart';

/// Authentication, Rotating Tokens နှင့် 72h Offline Session TTL Repository (FR-AUTH)။
class AuthRepository {
  AuthRepository({
    required this._dioClient,
    required this._secureStorage,
    required this._clinicalDb,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final SecureStorageService _secureStorage;
  final ClinicalDbService _clinicalDb;
  final ConnectivityService _connectivity;

  Future<UserModel> login(String email, String password) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.login,
        data: {
          'email': email.trim(),
          'password': password,
          'device_name': 'Flutter Mobile Client',
        },
      );
      final data = res.data!;
      final user = UserModel.fromJson(
        Map<String, dynamic>.from(data['user'] as Map),
      );
      await _secureStorage.saveSession(
        accessToken: data['access_token'] as String,
        refreshToken: data['refresh_token'] as String,
        user: user,
        offlineTtlHours: (data['offline_session_max_hours'] as int?) ?? 72,
      );
      return user;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  Future<UserModel> registerPatient({
    required String email,
    required String password,
    required String fullName,
    String? phone,
  }) async {
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.register,
        data: {
          'email': email.trim(),
          'password': password,
          'full_name': fullName.trim(),
          if (phone != null && phone.trim().isNotEmpty) 'phone': phone.trim(),
        },
      );
      final data = res.data!;
      final user = UserModel.fromJson(
        Map<String, dynamic>.from(data['user'] as Map),
      );
      await _secureStorage.saveSession(
        accessToken: data['access_token'] as String,
        refreshToken: data['refresh_token'] as String,
        user: user,
        offlineTtlHours: (data['offline_session_max_hours'] as int?) ?? 72,
      );
      return user;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  /// App Startup တွင် Session နှင့် Offline 72h TTL စစ်ဆေးခြင်း (FR-AUTH-009, TC-024)
  Future<({UserModel? user, bool sessionLockedExpired})> restoreSession() async {
    final savedUser = await _secureStorage.getSavedUser();
    if (savedUser == null) {
      return (user: null, sessionLockedExpired: false);
    }

    final online = await _connectivity.isOnline();
    if (online) {
      try {
        final res = await _dioClient.client.get<Map<String, dynamic>>(ApiEndpoints.me);
        final freshUser = UserModel.fromJson(res.data!);
        final at = await _secureStorage.getAccessToken();
        final rt = await _secureStorage.getRefreshToken();
        if (at != null && rt != null) {
          await _secureStorage.saveSession(
            accessToken: at,
            refreshToken: rt,
            user: freshUser,
          );
        }
        return (user: freshUser, sessionLockedExpired: false);
      } catch (_) {
        // Network error ဖြစ်ပါက Offline TTL စစ်ဆေးမှုသို့ ဆက်လက်ဝင်ရောက်သည်
      }
    }

    final validOffline = await _secureStorage.isOfflineSessionValid();
    if (!validOffline) {
      return (user: null, sessionLockedExpired: true);
    }
    return (user: savedUser, sessionLockedExpired: false);
  }

  Future<List<Map<String, dynamic>>> fetchDoctors() async {
    try {
      final res = await _dioClient.client.get<List<dynamic>>(ApiEndpoints.doctors);
      return (res.data ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  /// Logout တွင် Server Token Family Revocation နှင့် Local Clinical Cache ရှင်းလင်းခြင်း (FR-AUTH-006)
  Future<void> logout() async {
    try {
      final rt = await _secureStorage.getRefreshToken();
      if (await _connectivity.isOnline()) {
        await _dioClient.client.post<void>(
          ApiEndpoints.logout,
          data: {'refresh_token': rt},
        );
      }
    } catch (_) {
      // Offline logout တွင် Local cache ကို မဖြစ်မနေ ရှင်းလင်းသည်
    } finally {
      await _secureStorage.clearSession();
      await _clinicalDb.clearClinicalCache();
    }
  }
}
