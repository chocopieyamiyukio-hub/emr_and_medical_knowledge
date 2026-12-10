import 'dart:async';

import 'package:dio/dio.dart';

import '../constants/api_endpoints.dart';
import 'secure_storage_service.dart';

/// Backend Error Envelope (`{"error": {"code", "message", ...}}`) ကို ဖတ်ရှုသည့် Exception။
class ApiException implements Exception {
  ApiException({
    required this.statusCode,
    required this.code,
    required this.message,
    this.details,
  });

  final int statusCode;
  final String code;
  final String message;
  final dynamic details;

  @override
  String toString() => 'ApiException($statusCode, $code): $message';
}

/// Bearer JWT, Auto-Refresh Queue နှင့် Retry ပါဝင်သော Dio HTTP Client Service (Section 3.4.1)။
class DioClientService {
  DioClientService({
    required this._secureStorage,
    Dio? dio,
  })  : _dio = dio ??
            Dio(
              BaseOptions(
                baseUrl: ApiEndpoints.baseUrl,
                connectTimeout: const Duration(seconds: 10),
                receiveTimeout: const Duration(seconds: 15),
                headers: {'Content-Type': 'application/json'},
              ),
            ) {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await _secureStorage.getAccessToken();
          if (token != null && token.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer $token';
          }
          handler.next(options);
        },
        onError: (error, handler) async {
          final status = error.response?.statusCode ?? 0;
          final reqPath = error.requestOptions.path;
          if (status == 401 &&
              !reqPath.contains('/auth/login') &&
              !reqPath.contains('/auth/refresh') &&
              !reqPath.contains('/face/verify') &&
              !reqPath.contains('/face/identify')) {
            final refreshed = await _tryRefreshTokens();
            if (refreshed) {
              final token = await _secureStorage.getAccessToken();
              error.requestOptions.headers['Authorization'] = 'Bearer $token';
              try {
                final retryRes = await _dio.fetch<dynamic>(error.requestOptions);
                handler.resolve(retryRes);
              } on DioException catch (retryErr) {
                handler.next(retryErr);
              }
              return;
            }
          }
          handler.next(error);
        },
      ),
    );
  }

  final SecureStorageService _secureStorage;
  final Dio _dio;
  final StreamController<void> _sessionExpiredController =
      StreamController<void>.broadcast();
  Completer<bool>? _refreshCompleter;

  Dio get client => _dio;
  Stream<void> get onSessionExpired => _sessionExpiredController.stream;

  Future<bool> _tryRefreshTokens() async {
    if (_refreshCompleter != null) {
      return _refreshCompleter!.future;
    }
    _refreshCompleter = Completer<bool>();
    try {
      final refreshToken = await _secureStorage.getRefreshToken();
      if (refreshToken == null || refreshToken.isEmpty) {
        await _secureStorage.clearSession();
        _sessionExpiredController.add(null);
        _refreshCompleter!.complete(false);
        return false;
      }
      final freshDio = Dio(BaseOptions(baseUrl: _dio.options.baseUrl));
      final res = await freshDio.post<Map<String, dynamic>>(
        ApiEndpoints.refresh,
        data: {'refresh_token': refreshToken},
      );
      final data = res.data;
      if (data != null &&
          data['access_token'] is String &&
          data['refresh_token'] is String) {
        await _secureStorage.updateTokens(
          accessToken: data['access_token'] as String,
          refreshToken: data['refresh_token'] as String,
        );
        _refreshCompleter!.complete(true);
        return true;
      }
      await _secureStorage.clearSession();
      _sessionExpiredController.add(null);
      _refreshCompleter!.complete(false);
      return false;
    } catch (_) {
      await _secureStorage.clearSession();
      _sessionExpiredController.add(null);
      _refreshCompleter!.complete(false);
      return false;
    } finally {
      _refreshCompleter = null;
    }
  }

  ApiException parseError(Object error) {
    if (error is ApiException) return error;
    if (error is DioException) {
      final status = error.response?.statusCode ?? 0;
      final data = error.response?.data;
      if (data is Map && data['error'] is Map) {
        final err = Map<String, dynamic>.from(data['error'] as Map);
        return ApiException(
          statusCode: status,
          code: (err['code'] as String?) ?? 'API_ERROR',
          message: (err['message'] as String?) ?? 'Request failed',
          details: err['details'],
        );
      }
      return ApiException(
        statusCode: status,
        code: 'NETWORK_ERROR',
        message: error.message ?? 'Network connection error',
      );
    }
    return ApiException(statusCode: 0, code: 'UNKNOWN', message: error.toString());
  }
}
