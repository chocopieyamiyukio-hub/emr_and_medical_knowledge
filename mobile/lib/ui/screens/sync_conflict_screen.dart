import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/sync/sync_bloc.dart';
import '../../logic/sync/sync_event.dart';
import '../../logic/sync/sync_state.dart';

/// Data Conflict Resolution Diff UI (Silent Overwrite လုံးဝမပြုပါ - FR-SYNC-009, Section 3.3.3)။
class SyncConflictScreen extends StatelessWidget {
  const SyncConflictScreen({super.key, required this.lang});

  final String lang;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(AppStrings.t(lang, 'sync_conflict'))),
      body: BlocBuilder<SyncBloc, SyncState>(
        builder: (context, state) {
          if (state.conflicts.isEmpty &&
              state.failedItems.isEmpty &&
              state.lastError == null) {
            return const Center(
              child: Text('Sync Conflict သို့မဟုတ် Failed items မရှိပါ။'),
            );
          }

          return ListView(
            padding: const EdgeInsets.all(12),
            children: [
              if (state.lastError != null)
                Card(
                  color: AppColors.dangerBg,
                  margin: const EdgeInsets.only(bottom: 12),
                  child: ListTile(
                    leading: const Icon(Icons.warning_amber_rounded, color: AppColors.dangerRed),
                    title: const Text('Sync Error'),
                    subtitle: Text(state.lastError!),
                  ),
                ),
              ...state.conflicts.map((item) {
                final serverSnap = item.decodedServerSnapshot ?? const {};
                final serverVersion = (serverSnap['version'] as int?) ?? (item.baseVersion + 1);
                return Card(
                  margin: const EdgeInsets.only(bottom: 12),
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            const Icon(Icons.merge_type, color: AppColors.dangerRed),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                '${item.entityType} (${AppStrings.shortId(item.entityId)})',
                                style: const TextStyle(fontWeight: FontWeight.bold),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 8),
                        Text('Local Payload (base v${item.baseVersion}):\n${item.payloadJson}'),
                        const Divider(height: 16),
                        Text('Server Snapshot (v$serverVersion):\n$serverSnap'),
                        const SizedBox(height: 12),
                        Wrap(
                          spacing: 8,
                          children: [
                            OutlinedButton(
                              onPressed: () => context
                                  .read<SyncBloc>()
                                  .add(SyncConflictAcceptServerSelected(item)),
                              child: Text(AppStrings.t(lang, 'accept_server')),
                            ),
                            FilledButton(
                              onPressed: () => context
                                  .read<SyncBloc>()
                                  .add(SyncConflictKeepLocalSelected(item, serverVersion)),
                              child: Text(AppStrings.t(lang, 'keep_local')),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                );
              }),
              ...state.failedItems.map(
                (f) => Card(
                  color: AppColors.dangerBg,
                  child: ListTile(
                    leading: const Icon(Icons.error_outline, color: AppColors.dangerRed),
                    title: Text('${f.entityType} (${f.status})'),
                    subtitle: Text(f.errorMessage ?? 'Permanent validation/auth failure'),
                  ),
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}
