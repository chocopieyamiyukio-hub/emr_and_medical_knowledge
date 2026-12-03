import 'package:equatable/equatable.dart';

import '../../models/sync_outbox_model.dart';

/// Offline/Online, Pending, Synced, Failed & Conflict Counts State (FR-SYNC-012, NFR-USE-004)။
class SyncState extends Equatable {
  const SyncState({
    this.isOnline = true,
    this.isSyncing = false,
    this.pendingCount = 0,
    this.syncedCount = 0,
    this.failedCount = 0,
    this.conflictCount = 0,
    this.conflicts = const [],
    this.failedItems = const [],
    this.lastError,
  });

  final bool isOnline;
  final bool isSyncing;
  final int pendingCount;
  final int syncedCount;
  final int failedCount;
  final int conflictCount;
  final List<SyncOutboxModel> conflicts;
  final List<SyncOutboxModel> failedItems;
  final String? lastError;

  SyncState copyWith({
    bool? isOnline,
    bool? isSyncing,
    int? pendingCount,
    int? syncedCount,
    int? failedCount,
    int? conflictCount,
    List<SyncOutboxModel>? conflicts,
    List<SyncOutboxModel>? failedItems,
    String? lastError,
  }) {
    return SyncState(
      isOnline: isOnline ?? this.isOnline,
      isSyncing: isSyncing ?? this.isSyncing,
      pendingCount: pendingCount ?? this.pendingCount,
      syncedCount: syncedCount ?? this.syncedCount,
      failedCount: failedCount ?? this.failedCount,
      conflictCount: conflictCount ?? this.conflictCount,
      conflicts: conflicts ?? this.conflicts,
      failedItems: failedItems ?? this.failedItems,
      lastError: lastError,
    );
  }

  @override
  List<Object?> get props => [
        isOnline,
        isSyncing,
        pendingCount,
        syncedCount,
        failedCount,
        conflictCount,
        conflicts,
        failedItems,
        lastError,
      ];
}
