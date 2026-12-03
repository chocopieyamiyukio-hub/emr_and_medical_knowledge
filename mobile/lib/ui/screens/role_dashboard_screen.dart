import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_strings.dart';
import '../../logic/auth/auth_bloc.dart';
import '../../logic/auth/auth_event.dart';
import '../../models/user_model.dart';
import '../widgets/sync_status_bar.dart';
import 'admin_screen.dart';
import 'ai_assistant_screen.dart';
import 'appointments_screen.dart';
import 'knowledge_hub_screen.dart';
import 'patients_screen.dart';
import 'pharmacy_screen.dart';
import 'sync_conflict_screen.dart';

class _NavDestination {
  const _NavDestination({
    required this.label,
    required this.icon,
    required this.builder,
  });
  final String label;
  final IconData icon;
  final WidgetBuilder builder;
}

/// Role-Based Navigation Router (Admin, Doctor, Nurse, Receptionist, Patient) နှင့် Global SyncStatusBar။
class RoleDashboardScreen extends StatefulWidget {
  const RoleDashboardScreen({
    super.key,
    required this.user,
    required this.lang,
    required this.onToggleLanguage,
  });

  final UserModel user;
  final String lang;
  final VoidCallback onToggleLanguage;

  @override
  State<RoleDashboardScreen> createState() => _RoleDashboardScreenState();
}

class _RoleDashboardScreenState extends State<RoleDashboardScreen> {
  int _selectedIndex = 0;

  Future<void> _confirmLogout() async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(AppStrings.t(widget.lang, 'logout')),
        content: Text(AppStrings.t(widget.lang, 'logout_confirm')),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text(AppStrings.t(widget.lang, 'cancel')),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(AppStrings.t(widget.lang, 'confirm')),
          ),
        ],
      ),
    );
    if (ok == true && mounted) {
      context.read<AuthBloc>().add(const AuthLogoutRequested());
    }
  }

  List<_NavDestination> _buildDestinations() {
    final u = widget.user;
    final lang = widget.lang;
    final items = <_NavDestination>[];

    if (u.hasRole('ADMIN')) {
      items.add(_NavDestination(
        label: AppStrings.t(lang, 'admin_panel'),
        icon: Icons.admin_panel_settings,
        builder: (_) => AdminScreen(lang: lang),
      ));
    }
    if (u.isStaff) {
      items.add(_NavDestination(
        label: AppStrings.t(lang, 'patients'),
        icon: Icons.people_outline,
        builder: (_) => PatientsScreen(currentUser: u, lang: lang),
      ));
    } else {
      items.add(_NavDestination(
        label: lang == 'my' ? 'ကိုယ်ပိုင်မှတ်တမ်း' : 'My Records',
        icon: Icons.folder_shared_outlined,
        builder: (_) => PatientsScreen(currentUser: u, lang: lang),
      ));
    }
    items.add(_NavDestination(
      label: AppStrings.t(lang, 'appointments'),
      icon: Icons.calendar_today,
      builder: (_) => AppointmentsScreen(currentUser: u, lang: lang),
    ));
    if (u.isStaff) {
      items.add(_NavDestination(
        label: AppStrings.t(lang, 'pharmacy'),
        icon: Icons.local_pharmacy_outlined,
        builder: (_) => PharmacyScreen(currentUser: u, lang: lang),
      ));
    }
    items.add(_NavDestination(
      label: AppStrings.t(lang, 'knowledge_hub'),
      icon: Icons.menu_book_outlined,
      builder: (_) => KnowledgeHubScreen(lang: lang, currentUser: u),
    ));
    items.add(_NavDestination(
      label: AppStrings.t(lang, 'ai_assistant'),
      icon: Icons.smart_toy_outlined,
      builder: (_) => AiAssistantScreen(
        lang: lang,
        onJumpToKnowledgeHub: () {
          final khIdx = items.indexWhere(
            (e) => e.label == AppStrings.t(lang, 'knowledge_hub'),
          );
          if (khIdx >= 0) setState(() => _selectedIndex = khIdx);
        },
      ),
    ));
    return items;
  }

  @override
  Widget build(BuildContext context) {
    final destinations = _buildDestinations();
    final safeIdx = _selectedIndex.clamp(0, destinations.length - 1);

    return Scaffold(
      appBar: AppBar(
        title: Text('${widget.user.fullName} (${widget.user.primaryRole})'),
        actions: [
          TextButton.icon(
            onPressed: widget.onToggleLanguage,
            icon: const Icon(Icons.translate, color: Colors.white),
            label: Text(
              widget.lang == 'my' ? 'EN' : 'မြန်မာ',
              style: const TextStyle(color: Colors.white),
            ),
          ),
          IconButton(
            tooltip: AppStrings.t(widget.lang, 'logout'),
            icon: const Icon(Icons.logout),
            onPressed: _confirmLogout,
          ),
        ],
      ),
      body: Column(
        children: [
          SyncStatusBar(
            lang: widget.lang,
            onOpenConflicts: () {
              Navigator.push(
                context,
                MaterialPageRoute<void>(
                  builder: (_) => SyncConflictScreen(lang: widget.lang),
                ),
              );
            },
          ),
          Expanded(child: destinations[safeIdx].builder(context)),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: safeIdx,
        onDestinationSelected: (idx) => setState(() => _selectedIndex = idx),
        destinations: destinations
            .map(
              (d) => NavigationDestination(
                icon: Icon(d.icon),
                label: d.label,
              ),
            )
            .toList(),
      ),
    );
  }
}
