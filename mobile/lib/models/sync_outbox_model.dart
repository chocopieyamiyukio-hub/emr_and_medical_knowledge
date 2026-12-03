import 'dart:convert';

import 'package:equatable/equatable.dart';

/// Transactional Outbox Event နှင့် Conflict Resolution Model (FR-SYNC-003..013)။
class SyncOutboxModel extends Equatable {
  const SyncOutboxModel({
    required this.id,
    required this.idempotencyKey,
    required this.entityType,
    required this.entityId,
    required this.operation,
    required this.baseVersion,
    required this.payloadJson,
    required this.requestHash,
    this.status = 'PENDING',
    this.retryCount = 0,
    this.nextRetryAt,
    this.errorMessage,
    this.conflictServerSnapshotJson,
    required this.createdAt,
  });

  final String id;
  final String idempotencyKey;
  final String entityType;
  final String entityId;
  final String operation; // UPSERT | DELETE
  final int baseVersion;
  final String payloadJson;
  final String requestHash;
  final String status; // PENDING | SYNCED | CONFLICT | FAILED_PERMANENT
  final int retryCount;
  final DateTime? nextRetryAt;
  final String? errorMessage;
  final String? conflictServerSnapshotJson;
  final DateTime createdAt;

  Map<String, dynamic> get decodedPayload =>
      Map<String, dynamic>.from(jsonDecode(payloadJson) as Map);

  Map<String, dynamic>? get decodedServerSnapshot => conflictServerSnapshotJson != null
      ? Map<String, dynamic>.from(jsonDecode(conflictServerSnapshotJson!) as Map)
      : null;

  factory SyncOutboxModel.fromDbMap(Map<String, dynamic> map) {
    return SyncOutboxModel(
      id: map['id'] as String,
      idempotencyKey: map['idempotency_key'] as String,
      entityType: map['entity_type'] as String,
      entityId: map['entity_id'] as String,
      operation: map['operation'] as String,
      baseVersion: (map['base_version'] as int?) ?? 0,
      payloadJson: map['payload_json'] as String,
      requestHash: map['request_hash'] as String,
      status: (map['status'] as String?) ?? 'PENDING',
      retryCount: (map['retry_count'] as int?) ?? 0,
      nextRetryAt: map['next_retry_at'] != null
          ? DateTime.tryParse(map['next_retry_at'] as String)
          : null,
      errorMessage: map['error_message'] as String?,
      conflictServerSnapshotJson: map['conflict_server_snapshot_json'] as String?,
      createdAt: DateTime.parse(map['created_at'] as String),
    );
  }

  Map<String, dynamic> toDbMap() => {
        'id': id,
        'idempotency_key': idempotencyKey,
        'entity_type': entityType,
        'entity_id': entityId,
        'operation': operation,
        'base_version': baseVersion,
        'payload_json': payloadJson,
        'request_hash': requestHash,
        'status': status,
        'retry_count': retryCount,
        'next_retry_at': nextRetryAt?.toUtc().toIso8601String(),
        'error_message': errorMessage,
        'conflict_server_snapshot_json': conflictServerSnapshotJson,
        'created_at': createdAt.toUtc().toIso8601String(),
      };

  @override
  List<Object?> get props => [
        id,
        idempotencyKey,
        entityType,
        entityId,
        status,
        retryCount,
        baseVersion,
        conflictServerSnapshotJson,
      ];
}
