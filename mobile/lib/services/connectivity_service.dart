import 'dart:async';

import 'package:connectivity_plus/connectivity_plus.dart';

/// Online / Offline Connectivity State Stream နှင့် Reachability Service (FR-SYNC-001)။
class ConnectivityService {
  ConnectivityService({
    Connectivity? connectivity,
    bool? initialOnlineOverride,
  })  : _connectivity = connectivity ?? Connectivity(),
        _overrideOnline = initialOnlineOverride;

  final Connectivity _connectivity;
  bool? _overrideOnline;

  void setOnlineOverrideForTest(bool? online) {
    _overrideOnline = online;
  }

  Future<bool> isOnline() async {
    if (_overrideOnline != null) return _overrideOnline!;
    try {
      final results = await _connectivity.checkConnectivity();
      return results.any((r) => r != ConnectivityResult.none);
    } catch (_) {
      return false;
    }
  }

  Stream<bool> get onOnlineChanged {
    if (_overrideOnline != null) {
      return Stream<bool>.value(_overrideOnline!);
    }
    return _connectivity.onConnectivityChanged.map(
      (results) => results.any((r) => r != ConnectivityResult.none),
    );
  }
}
