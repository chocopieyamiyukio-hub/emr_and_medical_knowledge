import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../logic/auth/auth_bloc.dart';
import '../../logic/auth/auth_event.dart';
import '../../models/user_model.dart';
import '../../services/face_capture_service.dart';
import '../widgets/sync_status_bar.dart';
import 'admin_screen.dart';
import 'ai_assistant_screen.dart';
import 'appointments_screen.dart';
import 'face_enrollment_screen.dart';
import 'knowledge_hub_screen.dart';
import 'patients_screen.dart';
import 'pharmacy_screen.dart';
import 'sync_conflict_screen.dart';

class _NavDestination {
  const _NavDestination({
    required this.id,
    required this.title,
    required this.navLabel,
    required this.icon,
    required this.builder,
  });
  final String id;
  final String title;
  final String navLabel;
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
        id: 'admin',
        title: AppStrings.t(lang, 'admin_panel'),
        navLabel: AppStrings.t(lang, 'nav_admin'),
        icon: Icons.admin_panel_settings,
        builder: (_) => AdminScreen(lang: lang),
      ));
    }
    if (u.isStaff) {
      items.add(_NavDestination(
        id: 'patients',
        title: AppStrings.t(lang, 'patients'),
        navLabel: AppStrings.t(lang, 'nav_patients'),
        icon: Icons.people_outline,
        builder: (_) => PatientsScreen(currentUser: u, lang: lang),
      ));
    } else {
      items.add(_NavDestination(
        id: 'patients',
        title: lang == 'my' ? 'ကိုယ်ပိုင်မှတ်တမ်း' : 'My Records',
        navLabel: AppStrings.t(lang, 'nav_my_records'),
        icon: Icons.folder_shared_outlined,
        builder: (_) => PatientsScreen(currentUser: u, lang: lang),
      ));
    }
    items.add(_NavDestination(
      id: 'appointments',
      title: AppStrings.t(lang, 'appointments'),
      navLabel: AppStrings.t(lang, 'nav_appointments'),
      icon: Icons.calendar_today,
      builder: (_) => AppointmentsScreen(currentUser: u, lang: lang),
    ));
    if (u.isStaff) {
      items.add(_NavDestination(
        id: 'pharmacy',
        title: AppStrings.t(lang, 'pharmacy'),
        navLabel: AppStrings.t(lang, 'nav_pharmacy'),
        icon: Icons.local_pharmacy_outlined,
        builder: (_) => PharmacyScreen(currentUser: u, lang: lang),
      ));
    }
    items.add(_NavDestination(
      id: 'knowledge_hub',
      title: AppStrings.t(lang, 'knowledge_hub'),
      navLabel: AppStrings.t(lang, 'nav_knowledge'),
      icon: Icons.menu_book_outlined,
      builder: (_) => KnowledgeHubScreen(lang: lang, currentUser: u),
    ));
    items.add(_NavDestination(
      id: 'ai_assistant',
      title: AppStrings.t(lang, 'ai_assistant'),
      navLabel: AppStrings.t(lang, 'nav_ai'),
      icon: Icons.smart_toy_outlined,
      builder: (_) => AiAssistantScreen(
        lang: lang,
        onJumpToKnowledgeHub: () {
          final khIdx = items.indexWhere((e) => e.id == 'knowledge_hub');
          if (khIdx >= 0) setState(() => _selectedIndex = khIdx);
        },
      ),
    ));
    return items;
  }

  Future<void> _openMoreSheet(
    List<_NavDestination> overflowItems,
    int offsetIndex,
    int currentIdx,
  ) async {
    final chosen = await showModalBottomSheet<int>(
      context: context,
      showDragHandle: true,
      builder: (ctx) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
                child: Align(
                  alignment: Alignment.centerLeft,
                  child: Text(
                    widget.lang == 'my' ? 'အခြားဝန်ဆောင်မှုများ' : 'More Features',
                    style: Theme.of(ctx).textTheme.titleMedium,
                  ),
                ),
              ),
              ...overflowItems.asMap().entries.map((entry) {
                final targetIdx = offsetIndex + entry.key;
                final item = entry.value;
                final isActive = targetIdx == currentIdx;
                return ListTile(
                  leading: Icon(
                    item.icon,
                    color: isActive ? AppColors.clinicalPrimary : null,
                  ),
                  title: Text(
                    item.title,
                    style: TextStyle(
                      fontWeight: isActive ? FontWeight.w700 : FontWeight.w500,
                      color: isActive ? AppColors.clinicalPrimary : null,
                    ),
                  ),
                  trailing: isActive
                      ? const Icon(Icons.check_circle, color: AppColors.clinicalPrimary, size: 18)
                      : const Icon(Icons.chevron_right),
                  onTap: () => Navigator.pop(ctx, targetIdx),
                );
              }),
            ],
          ),
        ),
      ),
    );
    if (chosen != null && mounted) {
      setState(() => _selectedIndex = chosen);
    }
  }

  @override
  Widget build(BuildContext context) {
    final destinations = _buildDestinations();
    final safeIdx = _selectedIndex.clamp(0, destinations.length - 1);
    final isCompactScreen = MediaQuery.sizeOf(context).width < 640;
    final collapseOverflow = isCompactScreen && destinations.length > 5;

    final visibleTabs = collapseOverflow ? destinations.sublist(0, 4) : destinations;
    final overflowTabs = collapseOverflow ? destinations.sublist(4) : const <_NavDestination>[];
    final barSelectedIdx = collapseOverflow && safeIdx >= 4 ? 4 : safeIdx;

    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              '${widget.user.fullName} (${widget.user.primaryRole})',
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
            ),
            Text(
              destinations[safeIdx].title,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontSize: 12, color: Colors.white70, height: 1.2),
            ),
          ],
        ),
        actions: [
          TextButton.icon(
            onPressed: widget.onToggleLanguage,
            icon: const Icon(Icons.translate, color: Colors.white, size: 18),
            label: Text(
              widget.lang == 'my' ? 'EN' : 'မြန်မာ',
              style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w600),
            ),
          ),
          IconButton(
            tooltip: AppStrings.t(widget.lang, 'logout'),
            icon: const Icon(Icons.logout),
            onPressed: _confirmLogout,
          ),
        ],
      ),
      drawer: Drawer(
        child: SafeArea(
          child: Column(
            children: [
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(16),
                color: AppColors.clinicalPrimaryDark,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(Icons.local_hospital_rounded, color: Colors.white, size: 32),
                    const SizedBox(height: 8),
                    Text(
                      widget.user.fullName,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 16,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      '${widget.user.email} · ${widget.user.primaryRole}',
                      style: const TextStyle(color: Colors.white70, fontSize: 12),
                    ),
                  ],
                ),
              ),
              Expanded(
                child: ListView(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  children: destinations.asMap().entries.map((entry) {
                    final idx = entry.key;
                    final d = entry.value;
                    final selected = idx == safeIdx;
                    return ListTile(
                      selected: selected,
                      selectedTileColor: AppColors.clinicalBackground,
                      leading: Icon(d.icon),
                      title: Text(d.title),
                      onTap: () {
                        Navigator.pop(context);
                        setState(() => _selectedIndex = idx);
                      },
                    );
                  }).toList(),
                ),
              ),
              const Divider(height: 1),
              if (isFaceAuthPlatformSupported())
                ListTile(
                  leading: const Icon(Icons.face_retouching_natural),
                  title: Text(
                    widget.lang == 'my'
                        ? 'Face Login မှတ်ပုံတင်ရန်'
                        : 'Face Login Setup',
                  ),
                  onTap: () {
                    Navigator.pop(context);
                    Navigator.of(context).push(
                      MaterialPageRoute<void>(
                        builder: (_) => FaceEnrollmentScreen(lang: widget.lang),
                      ),
                    );
                  },
                ),
              ListTile(
                leading: const Icon(Icons.logout, color: AppColors.dangerRed),
                title: Text(
                  AppStrings.t(widget.lang, 'logout'),
                  style: const TextStyle(color: AppColors.dangerRed),
                ),
                onTap: () {
                  Navigator.pop(context);
                  _confirmLogout();
                },
              ),
            ],
          ),
        ),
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
      bottomNavigationBar: NavigationBarTheme(
        data: NavigationBarThemeData(
          height: 68,
          labelTextStyle: WidgetStateProperty.resolveWith((states) {
            final isSel = states.contains(WidgetState.selected);
            return TextStyle(
              fontSize: 11,
              height: 1.25,
              fontWeight: isSel ? FontWeight.w700 : FontWeight.w500,
              color: isSel ? AppColors.clinicalPrimaryDark : AppColors.neutralSlate,
            );
          }),
        ),
        child: NavigationBar(
          selectedIndex: barSelectedIdx,
          labelBehavior: NavigationDestinationLabelBehavior.alwaysShow,
          onDestinationSelected: (idx) {
            if (collapseOverflow && idx == 4) {
              _openMoreSheet(overflowTabs, 4, safeIdx);
              return;
            }
            setState(() => _selectedIndex = idx);
          },
          destinations: [
            ...visibleTabs.map(
              (d) => NavigationDestination(
                icon: Icon(d.icon),
                label: d.navLabel,
                tooltip: d.title,
              ),
            ),
            if (collapseOverflow)
              NavigationDestination(
                icon: const Icon(Icons.apps_rounded),
                label: AppStrings.t(widget.lang, 'nav_more'),
                tooltip: widget.lang == 'my' ? 'အခြားဝန်ဆောင်မှုများ' : 'More Features',
              ),
          ],
        ),
      ),
    );
  }
}
