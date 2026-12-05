import 'dart:convert';
import 'dart:math';

import 'package:crypto/crypto.dart';
import 'package:dio/dio.dart';
import 'package:uuid/uuid.dart';

import '../constants/api_endpoints.dart';
import '../models/sync_outbox_model.dart';
import '../services/clinical_db_service.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';
import '../services/secure_storage_service.dart';

/// Atomic Outbox Push (Bounded Exponential Backoff) နှင့် Monotonic `change_seq` Pull Repository (FR-SYNC)။
class SyncRepository {
  SyncRepository({
    required this._dioClient,
    required this._clinicalDb,
    required this._secureStorage,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final ClinicalDbService _clinicalDb;
  final SecureStorageService _secureStorage;
  final ConnectivityService _connectivity;
  final Uuid _uuid = const Uuid();

  // Bounded Exponential Backoff Schedule (Section 3.3.2): 5s, 15s, 45s, 2m, 5m
  static const List<int> backoffSeconds = [5, 15, 45, 120, 300];
  static const int maxRetriesPerCycle = 5;

  static const Map<String, int> _priority = {
    'PATIENT': 1,
    'APPOINTMENT': 2,
    'CLINICAL_ENCOUNTER': 3,
    'VITAL_SIGN': 4,
    'CLINICAL_NOTE': 5,
    'PRESCRIPTION': 6,
  };

  Future<String> _getOrCreateDeviceId() async {
    final existing = await _secureStorage.getDeviceId();
    if (existing != null && existing.isNotEmpty) return existing;
    final generated = _uuid.v4();
    await _secureStorage.saveDeviceId(generated);
    return generated;
  }

  Future<List<SyncOutboxModel>> getAllOutbox() => _clinicalDb.getOutboxEvents();

  static const int maxBatchSize = 100;

  static String deriveBatchIdempotencyKey(List<SyncOutboxModel> chunk) {
    if (chunk.length == 1) return chunk.first.idempotencyKey;
    final bytes = List<int>.from(
      sha256
          .convert(utf8.encode(chunk.map((e) => e.idempotencyKey).join(':')))
          .bytes
          .sublist(0, 16),
    );
    bytes[6] = (bytes[6] & 0x0f) | 0x40;
    bytes[8] = (bytes[8] & 0x3f) | 0x80;
    final hex = bytes.map((b) => b.toRadixString(16).padLeft(2, '0')).join();
    return '${hex.substring(0, 8)}-${hex.substring(8, 12)}-${hex.substring(12, 16)}-${hex.substring(16, 20)}-${hex.substring(20, 32)}';
  }

  /// Outbox Push + Delta Pull Synchronizer (Parent-before-Child, Idempotency & Backoff)
  Future<({int syncedCount, int conflictCount, int failedCount})> runSyncCycle() async {
    if (!await _connectivity.isOnline()) {
      return (syncedCount: 0, conflictCount: 0, failedCount: 0);
    }
    final token = await _secureStorage.getAccessToken();
    if (token == null || token.isEmpty) {
      return (syncedCount: 0, conflictCount: 0, failedCount: 0);
    }

    final deviceId = await _getOrCreateDeviceId();
    final pending = await _clinicalDb.getOutboxEvents(statusFilter: 'PENDING');
    final now = DateTime.now().toUtc();

    final dueItems = pending
        .where(
          (e) =>
              e.retryCount < maxRetriesPerCycle &&
              (e.nextRetryAt == null || !e.nextRetryAt!.isAfter(now)),
        )
        .toList()
      ..sort(
        (a, b) => (_priority[a.entityType] ?? 99).compareTo(_priority[b.entityType] ?? 99),
      );

    var syncedCount = 0;
    var conflictCount = 0;
    var failedCount = 0;

    for (var offset = 0; offset < dueItems.length; offset += maxBatchSize) {
      final chunk = dueItems.sublist(
        offset,
        min(offset + maxBatchSize, dueItems.length),
      );
      final batchKey = deriveBatchIdempotencyKey(chunk);
      try {
        final res = await _dioClient.client.post<Map<String, dynamic>>(
          ApiEndpoints.syncPush,
          data: {
            'device_id': deviceId,
            'idempotency_key': batchKey,
            'items': chunk
                .map(
                  (e) => {
                    'entity_type': e.entityType,
                    'entity_id': e.entityId,
                    'operation': e.operation,
                    'base_version': e.baseVersion,
                    'payload': e.decodedPayload,
                  },
                )
                .toList(),
          },
        );
        final results = (res.data?['results'] as List?) ?? const [];
        final resultByKey = <String, Map<String, dynamic>>{};
        for (final raw in results) {
          final r = Map<String, dynamic>.from(raw as Map);
          resultByKey['${r['entity_type']}::${r['entity_id']}'] = r;
        }
        for (final item in chunk) {
          final r = resultByKey['${item.entityType}::${item.entityId}'];
          if (r == null) continue;
          final status = r['status'] as String;
          if (status == 'SYNCED') {
            syncedCount++;
            await _clinicalDb.updateOutboxStatus(
              outboxId: item.id,
              status: 'SYNCED',
              serverVersion: r['server_version'] as int?,
            );
          } else if (status == 'CONFLICT') {
            conflictCount++;
            await _clinicalDb.updateOutboxStatus(
              outboxId: item.id,
              status: 'CONFLICT',
              errorMessage: r['error_message'] as String?,
              conflictSnapshotJson: r['conflict_server_snapshot'] != null
                  ? jsonEncode(r['conflict_server_snapshot'])
                  : null,
            );
          } else {
            failedCount++;
            await _clinicalDb.updateOutboxStatus(
              outboxId: item.id,
              status: 'FAILED_PERMANENT',
              errorMessage: r['error_message'] as String?,
            );
          }
        }
      } on DioException catch (e) {
        final status = e.response?.statusCode ?? 0;
        for (final item in chunk) {
          if (status == 403 || status == 422) {
            failedCount++;
            await _clinicalDb.updateOutboxStatus(
              outboxId: item.id,
              status: 'FAILED_PERMANENT',
              errorMessage: e.message,
            );
          } else {
            // Bounded exponential backoff (5s, 15s, 45s, 120s, 300s)
            final nextRetryCount = item.retryCount + 1;
            final delayIdx = min(nextRetryCount - 1, backoffSeconds.length - 1);
            await _clinicalDb.updateOutboxStatus(
              outboxId: item.id,
              status: 'PENDING',
              retryCount: nextRetryCount,
              nextRetryAt: DateTime.now().toUtc().add(
                    Duration(seconds: backoffSeconds[delayIdx]),
                  ),
              errorMessage: e.message ?? 'Transient network failure',
            );
          }
        }
        if (status == 401) break;
      }
    }

    // Incremental Monotonic Cursor Pull (FR-SYNC-010)
    await pullServerDelta(deviceId: deviceId);

    return (
      syncedCount: syncedCount,
      conflictCount: conflictCount,
      failedCount: failedCount,
    );
  }

  Future<void> pullServerDelta({String? deviceId}) async {
    if (!await _connectivity.isOnline()) return;
    final token = await _secureStorage.getAccessToken();
    if (token == null || token.isEmpty) return;

    var cursor = await _clinicalDb.getClinicChangeCursor();
    while (true) {
      final res = await _dioClient.client.get<Map<String, dynamic>>(
        ApiEndpoints.syncPull,
        queryParameters: {
          'cursor': cursor,
          'limit': 100,
          'device_id': ?deviceId,
        },
      );
      final data = res.data!;
      final changes = ((data['changes'] as List?) ?? const [])
          .map((raw) => Map<String, dynamic>.from(raw as Map))
          .toList();
      if (changes.isNotEmpty) {
        await _clinicalDb.applySyncPullChanges(changes);
      }
      cursor = (data['next_cursor'] as int?) ?? cursor;
      await _clinicalDb.setClinicChangeCursor(cursor);
      if (data['has_more'] != true) break;
    }
  }

  /// Conflict Resolution UI: Accept Server Version (FR-SYNC-009, Section 3.3.3)
  Future<void> resolveAcceptServer(SyncOutboxModel conflictItem) async {
    int? serverVersion;
    if (conflictItem.conflictServerSnapshotJson != null) {
      final decoded = jsonDecode(conflictItem.conflictServerSnapshotJson!);
      if (decoded is Map && decoded['version'] is int) {
        serverVersion = decoded['version'] as int;
      }
    }
    await _clinicalDb.applyServerConflictSnapshot(
      entityType: conflictItem.entityType,
      entityId: conflictItem.entityId,
      conflictSnapshotJson: conflictItem.conflictServerSnapshotJson,
      serverVersion: serverVersion,
    );
    await _clinicalDb.updateOutboxStatus(
      outboxId: conflictItem.id,
      status: 'SYNCED',
    );
    await pullServerDelta();
  }

  /// Conflict Resolution UI: Keep Local (Re-queue with updated Server base_version)
  Future<void> resolveKeepLocal(SyncOutboxModel conflictItem, int serverVersion) async {
    final db = await _clinicalDb.database;
    await db.update(
      'outbox_events',
      {
        'status': 'PENDING',
        'base_version': serverVersion,
        'idempotency_key': _uuid.v4(),
        'retry_count': 0,
        'next_retry_at': null,
      },
      where: 'id = ?',
      whereArgs: [conflictItem.id],
    );
  }
}
