import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/api_endpoints.dart';
import '../../constants/app_colors.dart';
import '../../repositories/patient_repository.dart';
import '../../services/dio_client_service.dart';

/// Admin Users/RBAC, Clinic Settings, MVP Seeding, Operations Reports နှင့် Audit Logs Screen (FR-ADMIN)။
class AdminScreen extends StatefulWidget {
  const AdminScreen({super.key, required this.lang});

  final String lang;

  @override
  State<AdminScreen> createState() => _AdminScreenState();
}

class _AdminScreenState extends State<AdminScreen> {
  Map<String, dynamic>? _opsReport;
  Map<String, dynamic>? _knowledgeReport;
  List<Map<String, dynamic>> _auditLogs = const [];
  List<Map<String, dynamic>> _duplicates = const [];
  List<Map<String, dynamic>> _users = const [];
  List<Map<String, dynamic>> _settings = const [];
  String? _error;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadAdminData();
  }

  Future<void> _loadAdminData() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    final dio = context.read<DioClientService>().client;
    final patRepo = context.read<PatientRepository>();
    try {
      final ops = await dio.get<Map<String, dynamic>>(ApiEndpoints.adminReportsOperations);
      final kgov = await dio.get<Map<String, dynamic>>(ApiEndpoints.adminReportsKnowledge);
      final logs = await dio.get<List<dynamic>>(ApiEndpoints.adminAuditLogs);
      final usersRes = await dio.get<List<dynamic>>(ApiEndpoints.adminUsers);
      final settingsRes = await dio.get<List<dynamic>>(ApiEndpoints.adminSettings);
      final dups = await patRepo.fetchDuplicates();
      if (!mounted) return;
      setState(() {
        _opsReport = ops.data;
        _knowledgeReport = kgov.data;
        _auditLogs = (logs.data ?? const [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _users = (usersRes.data ?? const [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _settings = (settingsRes.data ?? const [])
            .map((e) => Map<String, dynamic>.from(e as Map))
            .toList();
        _duplicates = dups;
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = e.toString();
        _loading = false;
      });
    }
  }

  Future<void> _createUserDialog() async {
    final emailCtrl = TextEditingController();
    final passCtrl = TextEditingController();
    final nameCtrl = TextEditingController();
    final phoneCtrl = TextEditingController();
    var selectedRole = 'DOCTOR';
    final selectedPerms = <String>{};
    const roleOptions = ['ADMIN', 'DOCTOR', 'NURSE', 'RECEPTIONIST', 'PATIENT'];
    const permOptions = ['CONTENT_AUTHOR', 'CONTENT_REVIEW', 'CONTENT_PUBLISH', 'AI_MODERATION'];

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: const Text('Create User & Assign RBAC / PBAC'),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'Full Name *')),
                TextField(controller: emailCtrl, decoration: const InputDecoration(labelText: 'Email *')),
                TextField(
                  controller: passCtrl,
                  obscureText: true,
                  decoration: const InputDecoration(labelText: 'Password (min 8 chars) *'),
                ),
                TextField(controller: phoneCtrl, decoration: const InputDecoration(labelText: 'Phone (Optional)')),
                const SizedBox(height: 8),
                DropdownButtonFormField<String>(
                  initialValue: selectedRole,
                  decoration: const InputDecoration(labelText: 'Primary Role (FR-AUTH-002)'),
                  items: roleOptions
                      .map((r) => DropdownMenuItem<String>(value: r, child: Text(r)))
                      .toList(),
                  onChanged: (v) {
                    if (v != null) setLocal(() => selectedRole = v);
                  },
                ),
                const SizedBox(height: 10),
                const Text('Optional PBAC Content Permissions:', style: TextStyle(fontWeight: FontWeight.w600)),
                const SizedBox(height: 4),
                Wrap(
                  spacing: 6,
                  runSpacing: 4,
                  children: permOptions
                      .map(
                        (p) => FilterChip(
                          label: Text(p, style: const TextStyle(fontSize: 11)),
                          selected: selectedPerms.contains(p),
                          onSelected: (on) => setLocal(() {
                            if (on) {
                              selectedPerms.add(p);
                            } else {
                              selectedPerms.remove(p);
                            }
                          }),
                        ),
                      )
                      .toList(),
                ),
              ],
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
            FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Create User')),
          ],
        ),
      ),
    );

    if (ok != true || !mounted) return;
    if (emailCtrl.text.trim().isEmpty || passCtrl.text.length < 8 || nameCtrl.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Full Name, Email နှင့် Password (>=8 chars) ဖြည့်ပါ။')),
      );
      return;
    }

    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    try {
      final phone = phoneCtrl.text.trim();
      await dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.adminUsers,
        data: {
          'email': emailCtrl.text.trim(),
          'password': passCtrl.text,
          'full_name': nameCtrl.text.trim(),
          if (phone.isNotEmpty) 'phone': phone,
          'roles': [selectedRole],
          'permissions': selectedPerms.toList(),
          'is_active': true,
        },
      );
      if (!mounted) return;
      messenger.showSnackBar(const SnackBar(content: Text('User အကောင့်အသစ် ဖန်တီးပြီးပါပြီ။')));
      await _loadAdminData();
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(dioClient.parseError(e).message)));
    }
  }

  Future<void> _editSettingDialog({String? initialKey, String? initialVal}) async {
    final keyCtrl = TextEditingController(text: initialKey ?? '');
    final valCtrl = TextEditingController(text: initialVal ?? '');

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Clinic Setting (FR-ADMIN-004)'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: keyCtrl,
              readOnly: initialKey != null,
              decoration: const InputDecoration(labelText: 'Setting Key (e.g. clinic_name)'),
            ),
            TextField(
              controller: valCtrl,
              decoration: const InputDecoration(labelText: 'Setting Value'),
            ),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(ctx, true), child: const Text('Save')),
        ],
      ),
    );

    if (ok != true || !mounted) return;
    final key = keyCtrl.text.trim();
    final val = valCtrl.text.trim();
    if (key.isEmpty || val.isEmpty) return;

    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    try {
      await dioClient.client.patch<Map<String, dynamic>>(
        ApiEndpoints.adminSettingByKey(key),
        data: {'setting_value': val},
      );
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text('Setting "$key" သိမ်းဆည်းပြီးပါပြီ။')));
      await _loadAdminData();
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(dioClient.parseError(e).message)));
    }
  }

  Future<void> _seedMvpKnowledge() async {
    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    try {
      final res = await dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.adminKnowledgeSeedMvp,
      );
      if (!mounted) return;
      final created = res.data?['created_versions'] ?? 0;
      final total = res.data?['total_mvp_articles'] ?? 0;
      messenger.showSnackBar(
        SnackBar(content: Text('Thesis MVP Knowledge Seeded: $created new ($total total EN/MY).')),
      );
      await _loadAdminData();
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(dioClient.parseError(e).message)));
    }
  }

  Future<void> _expireOverdueKnowledge() async {
    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    try {
      final res = await dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.adminKnowledgeExpireOverdue,
      );
      if (!mounted) return;
      final cnt = res.data?['expired_count'] ?? 0;
      messenger.showSnackBar(
        SnackBar(content: Text('Expired overdue articles checked: $cnt updated.')),
      );
      await _loadAdminData();
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(dioClient.parseError(e).message)));
    }
  }

  Future<void> _toggleUserActive(Map<String, dynamic> user) async {
    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    final isActive = (user['is_active'] as bool?) ?? true;
    try {
      await dioClient.client.patch<Map<String, dynamic>>(
        ApiEndpoints.adminUserById(user['id'] as String),
        data: {'is_active': !isActive},
      );
      if (!mounted) return;
      messenger.showSnackBar(const SnackBar(content: Text('User status ပြင်ဆင်ပြီးပါပြီ။')));
      await _loadAdminData();
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(SnackBar(content: Text(dioClient.parseError(e).message)));
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    if (_error != null) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(_error!, style: const TextStyle(color: AppColors.dangerRed)),
            TextButton(onPressed: _loadAdminData, child: const Text('Retry')),
          ],
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _loadAdminData,
      child: ListView(
        padding: const EdgeInsets.all(14),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  FilledButton.icon(
                    onPressed: _createUserDialog,
                    icon: const Icon(Icons.person_add),
                    label: const Text('Create User / Role'),
                  ),
                  OutlinedButton.icon(
                    onPressed: () => _editSettingDialog(),
                    icon: const Icon(Icons.settings),
                    label: const Text('Set Clinic Setting'),
                  ),
                  FilledButton.tonalIcon(
                    onPressed: _seedMvpKnowledge,
                    icon: const Icon(Icons.auto_stories),
                    label: const Text('Seed Thesis MVP Knowledge'),
                  ),
                  OutlinedButton.icon(
                    onPressed: _expireOverdueKnowledge,
                    icon: const Icon(Icons.event_busy),
                    label: const Text('Expire Overdue'),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 8),
          if (_opsReport != null)
            Card(
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Clinic Operations Report (No PII)', style: Theme.of(context).textTheme.titleMedium),
                    const SizedBox(height: 6),
                    Text('Appointments: ${_opsReport!['total_appointments']} · Encounters: ${_opsReport!['total_encounters']}'),
                    Text('Medicines: ${_opsReport!['total_medicines']} · Low Stock: ${_opsReport!['low_stock_medicine_count']}'),
                    Text('Inventory Valuation: ${_opsReport!['total_inventory_valuation']} MMK'),
                    Text('Expired Batches: ${_opsReport!['expired_batch_count']} · AI Safety Events: ${_opsReport!['ai_safety_event_count']}'),
                  ],
                ),
              ),
            ),
          if (_knowledgeReport != null)
            Card(
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Knowledge Governance Report', style: Theme.of(context).textTheme.titleMedium),
                    Text('Total Articles: ${_knowledgeReport!['total_articles']} · Overdue Review: ${_knowledgeReport!['overdue_review_count']}'),
                    Text('Open Feedback: ${_knowledgeReport!['open_feedback_count']}'),
                  ],
                ),
              ),
            ),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Staff & Users (${_users.length})', style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 6),
                  ..._users.map(
                    (u) => ListTile(
                      dense: true,
                      contentPadding: EdgeInsets.zero,
                      title: Text('${u['full_name']} (${u['email']})'),
                      subtitle: Text(
                        'Roles: ${((u['roles'] as List?) ?? const []).join(', ')} · '
                        'Perms: ${((u['permissions'] as List?) ?? const []).join(', ')}',
                      ),
                      trailing: TextButton(
                        onPressed: () => _toggleUserActive(u),
                        child: Text((u['is_active'] as bool? ?? true) ? 'ACTIVE' : 'INACTIVE'),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Clinic Settings (${_settings.length})', style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 6),
                  if (_settings.isEmpty)
                    const Text('Clinic settings မရှိသေးပါ ("Set Clinic Setting" ဖြင့် ထည့်နိုင်သည်)။')
                  else
                    ..._settings.map(
                      (s) => ListTile(
                        dense: true,
                        contentPadding: EdgeInsets.zero,
                        title: Text('${s['setting_key']}'),
                        subtitle: Text('${s['setting_value']}'),
                        trailing: IconButton(
                          icon: const Icon(Icons.edit, size: 18),
                          onPressed: () => _editSettingDialog(
                            initialKey: s['setting_key'] as String?,
                            initialVal: s['setting_value']?.toString(),
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            ),
          ),
          if (_duplicates.isNotEmpty)
            Card(
              color: AppColors.offlineBg,
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Duplicate Patient Candidates (${_duplicates.length})', style: Theme.of(context).textTheme.titleMedium),
                    ..._duplicates.map(
                      (d) => ListTile(
                        title: Text('${d['primary_name']} <-> ${d['duplicate_name']}'),
                        subtitle: Text('DOB: ${d['dob']} · ${d['reason']}'),
                        trailing: FilledButton(
                          onPressed: () async {
                            await context.read<PatientRepository>().mergePatients(
                                  sourcePatientId: d['duplicate_patient_id'] as String,
                                  targetPatientId: d['primary_patient_id'] as String,
                                  reason: 'Admin verified manual merge',
                                );
                            await _loadAdminData();
                          },
                          child: const Text('Merge'),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          const SizedBox(height: 8),
          Text('Immutable Audit Logs (Read-Only)', style: Theme.of(context).textTheme.titleMedium),
          ..._auditLogs.take(25).map(
                (log) => Card(
                  child: ListTile(
                    leading: const Icon(Icons.security, size: 18),
                    title: Text('${log['action']} (${log['entity_type']})'),
                    subtitle: Text('${log['created_at']}'),
                  ),
                ),
              ),
        ],
      ),
    );
  }
}
