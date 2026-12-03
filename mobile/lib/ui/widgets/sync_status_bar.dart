import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/sync/sync_bloc.dart';
import '../../logic/sync/sync_event.dart';
import '../../logic/sync/sync_state.dart';

/// Persistent Online/Offline, Pending, Synced, Failed နှင့် Conflict Status Bar (FR-SYNC-012, NFR-USE-004, 006)။
class SyncStatusBar extends StatelessWidget {
  const SyncStatusBar({
    super.key,
    required this.lang,
    this.onOpenConflicts,
  });

  final String lang;
  final VoidCallback? onOpenConflicts;

  @override
  Widget build(BuildContext context) {
    return BlocBuilder<SyncBloc, SyncState>(
      builder: (context, state) {
        final bg = !state.isOnline
            ? AppColors.offlineBg
            : (state.conflictCount > 0 || state.failedCount > 0)
                ? AppColors.dangerBg
                : state.pendingCount > 0
                    ? AppColors.pendingBg
                    : AppColors.onlineBg;
        final fg = !state.isOnline
            ? AppColors.offlineAmber
            : (state.conflictCount > 0 || state.failedCount > 0)
                ? AppColors.dangerRed
                : state.pendingCount > 0
                    ? AppColors.pendingBlue
                    : AppColors.onlineGreen;
        final icon = !state.isOnline
            ? Icons.cloud_off
            : (state.conflictCount > 0 || state.failedCount > 0)
                ? Icons.warning_amber_rounded
                : state.isSyncing
                    ? Icons.sync
                    : Icons.cloud_done;

        final isHealthyIdle = state.isOnline &&
            state.pendingCount == 0 &&
            state.conflictCount == 0 &&
            state.failedCount == 0;

        return Container(
          width: double.infinity,
          padding: EdgeInsets.symmetric(
            horizontal: 12,
            vertical: isHealthyIdle ? 4 : 8,
          ),
          decoration: BoxDecoration(
            color: bg,
            border: Border(bottom: BorderSide(color: fg.withValues(alpha: 0.3))),
          ),
          child: isHealthyIdle
              ? Row(
                  children: [
                    Icon(icon, size: 16, color: fg),
                    const SizedBox(width: 6),
                    Expanded(
                      child: Text(
                        state.syncedCount > 0
                            ? '${AppStrings.t(lang, 'online_synced_compact')} (${state.syncedCount})'
                            : AppStrings.t(lang, 'online_synced_compact'),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          color: fg,
                          fontSize: 12,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                    InkWell(
                      borderRadius: BorderRadius.circular(16),
                      onTap: state.isSyncing
                          ? null
                          : () => context.read<SyncBloc>().add(const SyncCycleTriggered()),
                      child: Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            state.isSyncing
                                ? SizedBox(
                                    width: 14,
                                    height: 14,
                                    child: CircularProgressIndicator(
                                      strokeWidth: 2,
                                      color: fg,
                                    ),
                                  )
                                : Icon(Icons.sync, size: 15, color: fg),
                            const SizedBox(width: 4),
                            Text(
                              lang == 'my' ? 'Sync' : 'Sync',
                              style: TextStyle(
                                color: fg,
                                fontSize: 12,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ],
                )
              : Wrap(
                  alignment: WrapAlignment.spaceBetween,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  spacing: 12,
                  runSpacing: 6,
                  children: [
                    Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(icon, size: 18, color: fg),
                        const SizedBox(width: 6),
                        Text(
                          state.isOnline
                              ? AppStrings.t(lang, 'online')
                              : AppStrings.t(lang, 'offline'),
                          style: TextStyle(color: fg, fontWeight: FontWeight.w700),
                        ),
                      ],
                    ),
                    Wrap(
                      spacing: 10,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        if (state.pendingCount > 0)
                          _StatChip(
                            icon: Icons.hourglass_top,
                            label: '${AppStrings.t(lang, 'pending_sync')}: ${state.pendingCount}',
                            color: AppColors.pendingBlue,
                          ),
                        if (state.syncedCount > 0)
                          _StatChip(
                            icon: Icons.check_circle_outline,
                            label: '${AppStrings.t(lang, 'synced')}: ${state.syncedCount}',
                            color: AppColors.onlineGreen,
                          ),
                        if (state.conflictCount > 0)
                          ActionChip(
                            avatar: const Icon(Icons.merge_type, size: 16, color: AppColors.dangerRed),
                            label: Text(
                              '${AppStrings.t(lang, 'sync_conflict')}: ${state.conflictCount}',
                              style: const TextStyle(color: AppColors.dangerRed, fontWeight: FontWeight.bold),
                            ),
                            onPressed: onOpenConflicts,
                          ),
                        if (state.failedCount > 0)
                          _StatChip(
                            icon: Icons.error_outline,
                            label: '${AppStrings.t(lang, 'sync_failed')}: ${state.failedCount}',
                            color: AppColors.dangerRed,
                          ),
                        if (state.isOnline)
                          TextButton.icon(
                            onPressed: state.isSyncing
                                ? null
                                : () => context.read<SyncBloc>().add(const SyncCycleTriggered()),
                            icon: state.isSyncing
                                ? const SizedBox(
                                    width: 14,
                                    height: 14,
                                    child: CircularProgressIndicator(strokeWidth: 2),
                                  )
                                : const Icon(Icons.sync, size: 16),
                            label: Text(AppStrings.t(lang, 'sync_now')),
                          ),
                      ],
                    ),
                  ],
                ),
        );
      },
    );
  }
}

class _StatChip extends StatelessWidget {
  const _StatChip({
    required this.icon,
    required this.label,
    required this.color,
  });

  final IconData icon;
  final String label;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 15, color: color),
        const SizedBox(width: 4),
        Text(label, style: TextStyle(color: color, fontSize: 12, fontWeight: FontWeight.w600)),
      ],
    );
  }
}
