import 'dart:convert';
import 'dart:math';

import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../models/user_model.dart';

/// Platform Key Storage (`flutter_secure_storage`) ဖြင့် JWT Tokens, SQLCipher Key နှင့် 72h Offline TTL ထိန်းသိမ်းခြင်း (FR-AUTH-009, NFR-SEC-005)။
class SecureStorageService {
  SecureStorageService({
    FlutterSecureStorage? storage,
    Map<String, String>? inMemoryFallback,
  })  : _storage = storage ?? const FlutterSecureStorage(),
        _memory = inMemoryFallback;

  final FlutterSecureStorage _storage;
  final Map<String, String>? _memory;

  static const String _kAccessToken = 'sc_access_token';
  static const String _kRefreshToken = 'sc_refresh_token';
  static const String _kUserJson = 'sc_user_json';
  static const String _kSessionExpiresAt = 'sc_session_expires_at';
  static const String _kSqlCipherKey = 'sc_sqlcipher_key';
  static const String _kDeviceId = 'sc_device_id';
  static const String _kFaceUserHint = 'sc_face_user_hint';

  Future<void> _write(String key, String value) async {
    if (_memory != null) {
      _memory[key] = value;
      return;
    }
    await _storage.write(key: key, value: value);
  }

  Future<String?> _read(String key) async {
    if (_memory != null) return _memory[key];
    return _storage.read(key: key);
  }

  Future<void> _delete(String key) async {
    if (_memory != null) {
      _memory.remove(key);
      return;
    }
    await _storage.delete(key: key);
  }

  /// AES-256 SQLCipher Key ရယူခြင်း (မရှိသေးပါက 64-hex random key ထုတ်ပေးသည်)
  Future<String> getOrCreateSqlCipherKey() async {
    final existing = await _read(_kSqlCipherKey);
    if (existing != null && existing.length >= 32) {
      return existing;
    }
    final rng = Random.secure();
    final bytes = List<int>.generate(32, (_) => rng.nextInt(256));
    final hex = bytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();
    await _write(_kSqlCipherKey, hex);
    return hex;
  }

  Future<void> saveSession({
    required String accessToken,
    required String refreshToken,
    required UserModel user,
    int offlineTtlHours = 72,
  }) async {
    final expiresAt = DateTime.now().toUtc().add(Duration(hours: offlineTtlHours));
    await _write(_kAccessToken, accessToken);
    await _write(_kRefreshToken, refreshToken);
    await _write(_kUserJson, jsonEncode(user.toJson()));
    await _write(_kSessionExpiresAt, expiresAt.toIso8601String());
  }

  Future<void> updateTokens({
    required String accessToken,
    required String refreshToken,
  }) async {
    await _write(_kAccessToken, accessToken);
    await _write(_kRefreshToken, refreshToken);
  }

  Future<String?> getAccessToken() => _read(_kAccessToken);
  Future<String?> getRefreshToken() => _read(_kRefreshToken);

  Future<UserModel?> getSavedUser() async {
    final raw = await _read(_kUserJson);
    if (raw == null || raw.isEmpty) return null;
    return UserModel.fromJson(Map<String, dynamic>.from(jsonDecode(raw) as Map));
  }

  /// Offline 72-hour Session TTL စစ်ဆေးခြင်း (FR-AUTH-009, TC-024)
  Future<bool> isOfflineSessionValid({DateTime? nowOverride}) async {
    final rawExp = await _read(_kSessionExpiresAt);
    final user = await getSavedUser();
    if (rawExp == null || user == null) return false;
    final exp = DateTime.tryParse(rawExp);
    if (exp == null) return false;
    final now = nowOverride ?? DateTime.now().toUtc();
    return now.isBefore(exp);
  }

  Future<String?> getDeviceId() => _read(_kDeviceId);
  Future<void> saveDeviceId(String deviceId) => _write(_kDeviceId, deviceId);

  Future<String?> getFaceUserHint() => _read(_kFaceUserHint);
  Future<void> saveFaceUserHint(String emailOrId) =>
      _write(_kFaceUserHint, emailOrId.trim());
  Future<void> clearFaceUserHint() => _delete(_kFaceUserHint);

  /// Logout တွင် Tokens နှင့် Clinical Session Keys များ ရှင်းလင်းခြင်း (FR-AUTH-006)
  Future<void> clearSession() async {
    await _delete(_kAccessToken);
    await _delete(_kRefreshToken);
    await _delete(_kUserJson);
    await _delete(_kSessionExpiresAt);
  }
}
