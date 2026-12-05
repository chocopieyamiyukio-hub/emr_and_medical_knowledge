import 'dart:async';

import 'package:flutter_bloc/flutter_bloc.dart';

import '../../repositories/knowledge_repository.dart';
import '../../repositories/sync_repository.dart';
import '../../services/connectivity_service.dart';
import 'sync_event.dart';
import 'sync_state.dart';

/// Transactional Outbox Recovery, Bounded Exponential Backoff နှင့် Conflict Resolution BLoC။
class SyncBloc extends Bloc<SyncEvent, SyncState> {
  SyncBloc({
    required SyncRepository syncRepository,
    required KnowledgeRepository knowledgeRepository,
    required ConnectivityService connectivityService,
  })  : _syncRepo = syncRepository,
        _knowledgeRepo = knowledgeRepository,
        _connectivity = connectivityService,
        super(const SyncState()) {
    on<SyncInitialized>(_onInit);
    on<SyncConnectivityUpdated>(_onConnectivityChanged);
    on<SyncCycleTriggered>(_onRunCycle);
    on<SyncOutboxRefreshed>(_onRefreshCounts);
    on<SyncConflictKeepLocalSelected>(_onKeepLocal);
    on<SyncConflictAcceptServerSelected>(_onAcceptServer);
  }

  final SyncRepository _syncRepo;
  final KnowledgeRepository _knowledgeRepo;
  final ConnectivityService _connectivity;
  StreamSubscription<bool>? _connSub;

  Future<void> _onInit(SyncInitialized event, Emitter<SyncState> emit) async {
    final online = await _connectivity.isOnline();
    emit(state.copyWith(isOnline: online));
    await _refreshOutboxState(emit);
    await _connSub?.cancel();
    _connSub = _connectivity.onOnlineChanged.listen((isOnline) {
      add(SyncConnectivityUpdated(isOnline));
    });
    if (online && state.pendingCount > 0) {
      add(const SyncCycleTriggered());
    }
  }

  Future<void> _onConnectivityChanged(
    SyncConnectivityUpdated event,
    Emitter<SyncState> emit,
  ) async {
    emit(state.copyWith(isOnline: event.isOnline));
    if (event.isOnline) {
      add(const SyncCycleTriggered());
    }
  }

  Future<void> _onRunCycle(
    SyncCycleTriggered event,
    Emitter<SyncState> emit,
  ) async {
    if (state.isSyncing) return;
    emit(state.copyWith(isSyncing: true, lastError: null));
    try {
      await _syncRepo.runSyncCycle();
      await _knowledgeRepo.syncKnowledgeDelta();
      await _refreshOutboxState(emit);
      emit(state.copyWith(isSyncing: false));
    } catch (e) {
      await _refreshOutboxState(emit);
      emit(state.copyWith(isSyncing: false, lastError: e.toString()));
    }
  }

  Future<void> _onRefreshCounts(
    SyncOutboxRefreshed event,
    Emitter<SyncState> emit,
  ) async {
    try {
      await _refreshOutboxState(emit);
    } catch (e) {
      emit(state.copyWith(lastError: e.toString()));
    }
  }

  Future<void> _refreshOutboxState(Emitter<SyncState> emit) async {
    final all = await _syncRepo.getAllOutbox();
    final pending = all.where((e) => e.status == 'PENDING').length;
    final synced = all.where((e) => e.status == 'SYNCED').length;
    final failed = all.where((e) => e.status == 'FAILED_PERMANENT').toList();
    final conflicts = all.where((e) => e.status == 'CONFLICT').toList();
    emit(state.copyWith(
      pendingCount: pending,
      syncedCount: synced,
      failedCount: failed.length,
      conflictCount: conflicts.length,
      conflicts: conflicts,
      failedItems: failed,
    ));
  }

  Future<void> _onKeepLocal(
    SyncConflictKeepLocalSelected event,
    Emitter<SyncState> emit,
  ) async {
    try {
      await _syncRepo.resolveKeepLocal(event.item, event.serverVersion);
      await _refreshOutboxState(emit);
      add(const SyncCycleTriggered());
    } catch (e) {
      emit(state.copyWith(lastError: e.toString()));
    }
  }

  Future<void> _onAcceptServer(
    SyncConflictAcceptServerSelected event,
    Emitter<SyncState> emit,
  ) async {
    try {
      await _syncRepo.resolveAcceptServer(event.item);
      await _refreshOutboxState(emit);
    } catch (e) {
      emit(state.copyWith(lastError: e.toString()));
    }
  }

  @override
  Future<void> close() async {
    await _connSub?.cancel();
    return super.close();
  }
}
