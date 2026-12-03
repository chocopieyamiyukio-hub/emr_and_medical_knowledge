import 'package:equatable/equatable.dart';

import '../../models/sync_outbox_model.dart';

/// Offline Sync Engine Events (FR-SYNC-001..015)။
sealed class SyncEvent extends Equatable {
  const SyncEvent();
  @override
  List<Object?> get props => [];
}

class SyncInitialized extends SyncEvent {
  const SyncInitialized();
}

class SyncConnectivityUpdated extends SyncEvent {
  const SyncConnectivityUpdated(this.isOnline);
  final bool isOnline;
  @override
  List<Object?> get props => [isOnline];
}

class SyncCycleTriggered extends SyncEvent {
  const SyncCycleTriggered();
}

class SyncOutboxRefreshed extends SyncEvent {
  const SyncOutboxRefreshed();
}

class SyncConflictKeepLocalSelected extends SyncEvent {
  const SyncConflictKeepLocalSelected(this.item, this.serverVersion);
  final SyncOutboxModel item;
  final int serverVersion;
}

class SyncConflictAcceptServerSelected extends SyncEvent {
  const SyncConflictAcceptServerSelected(this.item);
  final SyncOutboxModel item;
}
