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

  bool get _isMy => widget.lang == 'my';
  String _t(String my, String en) => _isMy ? my : en;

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
    final dioClient = context.read<DioClientService>();
    final dio = dioClient.client;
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
    } on DioException catch (e) {
      if (!mounted) return;
      setState(() {
        _error = dioClient.parseError(e).message;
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
    const permOptions = ['CONTENT_AUTHOR', 'CONTENT_REVIEW', 'CONTENT_PUBLISH'];

    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: Text(_t('အကောင့်သစ် ဖန်တီးရန်', 'Create User & Role')),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                TextField(
                  controller: nameCtrl,
                  decoration: InputDecoration(labelText: _t('အမည်အပြည့်အစုံ *', 'Full Name *')),
                ),
                const SizedBox(height: 10),
                TextField(
                  controller: emailCtrl,
                  keyboardType: TextInputType.emailAddress,
                  decoration: InputDecoration(labelText: _t('အီးမေးလ် (Email) *', 'Email *')),
                ),
                const SizedBox(height: 10),
                TextField(
                  controller: passCtrl,
                  obscureText: true,
                  decoration: InputDecoration(
                    labelText: _t('စကားဝှက် (အနည်းဆုံး ၈ လုံး) *', 'Password (min 8 chars) *'),
                  ),
                ),
                const SizedBox(height: 10),
                TextField(
                  controller: phoneCtrl,
                  keyboardType: TextInputType.phone,
                  decoration: InputDecoration(labelText: _t('ဖုန်းနံပါတ် (Optional)', 'Phone (Optional)')),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: selectedRole,
                  decoration: InputDecoration(labelText: _t('အခန်းကဏ္ဍ (Role)', 'Primary Role')),
                  items: roleOptions
                      .map((r) => DropdownMenuItem<String>(value: r, child: Text(r)))
                      .toList(),
                  onChanged: (v) {
                    if (v != null) setLocal(() => selectedRole = v);
                  },
                ),
                const SizedBox(height: 12),
                Text(
                  _t('စာကြည့်တိုက် ခွင့်ပြုချက်များ (Optional):', 'Content Permissions (Optional):'),
                  style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13),
                ),
                const SizedBox(height: 6),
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
            TextButton(
              onPressed: () => Navigator.pop(ctx, false),
              child: Text(_t('ပယ်ဖျက်မည်', 'Cancel')),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(ctx, true),
              child: Text(_t('ဖန်တီးမည်', 'Create')),
            ),
          ],
        ),
      ),
    );

    if (ok != true || !mounted) return;
    if (emailCtrl.text.trim().isEmpty || passCtrl.text.length < 8 || nameCtrl.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            _t(
              'အမည်၊ Email နှင့် Password (အနည်းဆုံး ၈ လုံး) ပြည့်စုံစွာ ဖြည့်ပါ။',
              'Please enter Full Name, Email, and Password (>= 8 chars).',
            ),
          ),
        ),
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
      messenger.showSnackBar(
        SnackBar(content: Text(_t('User အကောင့်အသစ် ဖန်တီးပြီးပါပြီ။', 'User created successfully.'))),
      );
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
        title: Text(_t('ဆေးခန်း ဆက်တင်', 'Clinic Setting')),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: keyCtrl,
              readOnly: initialKey != null,
              decoration: InputDecoration(
                labelText: _t('Setting Key (ဥပမာ clinic_name)', 'Setting Key (e.g. clinic_name)'),
              ),
            ),
            const SizedBox(height: 10),
            TextField(
              controller: valCtrl,
              decoration: InputDecoration(labelText: _t('တန်ဖိုး (Value)', 'Setting Value')),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx, false),
            child: Text(_t('ပယ်ဖျက်မည်', 'Cancel')),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(ctx, true),
            child: Text(_t('သိမ်းဆည်းမည်', 'Save')),
          ),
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
      messenger.showSnackBar(
        SnackBar(
          content: Text(_t('Setting "$key" သိမ်းဆည်းပြီးပါပြီ။', 'Setting "$key" saved.')),
        ),
      );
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
        SnackBar(
          content: Text(
            _t(
              'ကျန်းမာရေးဆောင်းပါးများ ထည့်သွင်းပြီး: အသစ် $created (စုစုပေါင်း $total)',
              'Knowledge articles loaded: $created new ($total total)',
            ),
          ),
        ),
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
        SnackBar(
          content: Text(
            _t(
              'သက်တမ်းလွန်ဆောင်းပါး $cnt ခု စစ်ဆေးပြင်ဆင်ပြီးပါပြီ။',
              'Checked overdue articles: $cnt updated.',
            ),
          ),
        ),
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
      messenger.showSnackBar(
        SnackBar(
          content: Text(_t('User အခြေအနေ ပြင်ဆင်ပြီးပါပြီ။', 'User status updated.')),
        ),
      );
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
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.error_outline, color: AppColors.dangerRed, size: 36),
              const SizedBox(height: 8),
              Text(
                _error!,
                textAlign: TextAlign.center,
                style: const TextStyle(color: AppColors.dangerRed),
              ),
              const SizedBox(height: 12),
              FilledButton.icon(
                onPressed: _loadAdminData,
                icon: const Icon(Icons.refresh),
                label: Text(_t('ပြန်စမ်းမည်', 'Retry')),
              ),
            ],
          ),
        ),
      );
    }

    final lowStockCount = (_opsReport?['low_stock_medicine_count'] as num?)?.toInt() ?? 0;
    final expiredCount = (_opsReport?['expired_batch_count'] as num?)?.toInt() ?? 0;
    final safetyEvents = (_opsReport?['ai_safety_event_count'] as num?)?.toInt() ?? 0;
    final overdueReview = (_knowledgeReport?['overdue_review_count'] as num?)?.toInt() ?? 0;

    return RefreshIndicator(
      onRefresh: _loadAdminData,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(12, 12, 12, 24),
        children: [
          _SectionCard(
            title: _t('အမြန်လုပ်ဆောင်ချက်များ', 'Quick Actions'),
            icon: Icons.bolt_rounded,
            child: Column(
              children: [
                Row(
                  children: [
                    Expanded(
                      child: _QuickActionButton(
                        icon: Icons.person_add_alt_1,
                        label: _t('အကောင့်သစ်ဖွင့်', 'Create User'),
                        isPrimary: true,
                        onPressed: _createUserDialog,
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: _QuickActionButton(
                        icon: Icons.tune,
                        label: _t('ဆေးခန်းဆက်တင်', 'Clinic Settings'),
                        onPressed: () => _editSettingDialog(),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Row(
                  children: [
                    Expanded(
                      child: _QuickActionButton(
                        icon: Icons.auto_stories,
                        label: _t('စာကြည့်တိုက်ဖြည့်', 'Load Articles'),
                        onPressed: _seedMvpKnowledge,
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: _QuickActionButton(
                        icon: Icons.event_busy,
                        label: _t('သက်တမ်းလွန်စစ်', 'Check Overdue'),
                        onPressed: _expireOverdueKnowledge,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          if (_opsReport != null) ...[
            const SizedBox(height: 10),
            _SectionCard(
              title: _t('ဆေးခန်းလုပ်ငန်းစဉ် အကျဉ်းချုပ်', 'Clinic Operations Overview'),
              icon: Icons.analytics_outlined,
              badgeText: _t('PII မပါ', 'No PII'),
              child: Column(
                children: [
                  _KpiRow(
                    first: _KpiTile(
                      label: _t('ရက်ချိန်း', 'Appointments'),
                      value: '${_opsReport!['total_appointments']}',
                      icon: Icons.calendar_today,
                    ),
                    second: _KpiTile(
                      label: _t('ကုသမှုမှတ်တမ်း', 'Encounters'),
                      value: '${_opsReport!['total_encounters']}',
                      icon: Icons.medical_information_outlined,
                    ),
                  ),
                  const SizedBox(height: 8),
                  _KpiRow(
                    first: _KpiTile(
                      label: _t('ဆေးဝါးအမျိုးအစား', 'Medicines'),
                      value: '${_opsReport!['total_medicines']}',
                      icon: Icons.medication_outlined,
                    ),
                    second: _KpiTile(
                      label: _t('လက်ကျန်နည်းဆေး', 'Low Stock'),
                      value: '$lowStockCount',
                      icon: Icons.warning_amber_rounded,
                      accentColor: lowStockCount > 0 ? AppColors.offlineAmber : null,
                      bgColor: lowStockCount > 0 ? AppColors.offlineBg : null,
                    ),
                  ),
                  const SizedBox(height: 8),
                  _KpiRow(
                    first: _KpiTile(
                      label: _t('သက်တမ်းလွန်အသုတ်', 'Expired Batches'),
                      value: '$expiredCount',
                      icon: Icons.report_gmailerrorred_outlined,
                      accentColor: expiredCount > 0 ? AppColors.dangerRed : null,
                      bgColor: expiredCount > 0 ? AppColors.dangerBg : null,
                    ),
                    second: _KpiTile(
                      label: _t('AI သတိပေးဖြစ်စဉ်', 'AI Safety Events'),
                      value: '$safetyEvents',
                      icon: Icons.health_and_safety_outlined,
                      accentColor: safetyEvents > 0 ? AppColors.pendingBlue : null,
                      bgColor: safetyEvents > 0 ? AppColors.pendingBg : null,
                    ),
                  ),
                  const SizedBox(height: 10),
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
                    decoration: BoxDecoration(
                      color: AppColors.clinicalBackground,
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(color: AppColors.clinicalBorder),
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Expanded(
                          child: Text(
                            _t('စုစုပေါင်း ဆေးလက်ကျန်တန်ဖိုး', 'Inventory Valuation'),
                            style: const TextStyle(
                              fontSize: 13,
                              fontWeight: FontWeight.w600,
                              color: AppColors.neutralSlate,
                            ),
                          ),
                        ),
                        const SizedBox(width: 8),
                        Flexible(
                          child: Text(
                            '${_opsReport!['total_inventory_valuation']} MMK',
                            textAlign: TextAlign.end,
                            style: const TextStyle(
                              fontSize: 15,
                              fontWeight: FontWeight.w700,
                              color: AppColors.clinicalPrimaryDark,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ],
          if (_knowledgeReport != null) ...[
            const SizedBox(height: 10),
            _SectionCard(
              title: _t('ကျန်းမာရေးစာကြည့်တိုက် စီမံမှု', 'Knowledge Governance'),
              icon: Icons.menu_book_outlined,
              child: Row(
                children: [
                  Expanded(
                    child: _KpiTile(
                      label: _t('ဆောင်းပါး', 'Articles'),
                      value: '${_knowledgeReport!['total_articles']}',
                      icon: Icons.article_outlined,
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: _KpiTile(
                      label: _t('ပြန်စစ်ရန်လို', 'Overdue'),
                      value: '$overdueReview',
                      icon: Icons.schedule,
                      accentColor: overdueReview > 0 ? AppColors.offlineAmber : null,
                      bgColor: overdueReview > 0 ? AppColors.offlineBg : null,
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: _KpiTile(
                      label: _t('အကြံပြုချက်', 'Feedback'),
                      value: '${_knowledgeReport!['open_feedback_count']}',
                      icon: Icons.feedback_outlined,
                    ),
                  ),
                ],
              ),
            ),
          ],
          const SizedBox(height: 10),
          _SectionCard(
            title: '${_t('ဝန်ထမ်းနှင့် အသုံးပြုသူများ', 'Staff & Users')} (${_users.length})',
            icon: Icons.people_outline,
            child: Column(
              children: _users.map((u) {
                final active = (u['is_active'] as bool?) ?? true;
                final roles = ((u['roles'] as List?) ?? const []).join(', ');
                final perms = ((u['permissions'] as List?) ?? const []).join(', ');
                return Container(
                  margin: const EdgeInsets.only(bottom: 8),
                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
                  decoration: BoxDecoration(
                    color: AppColors.neutralLight,
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(color: Colors.black12),
                  ),
                  child: Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '${u['full_name']}',
                              style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
                            ),
                            Text(
                              '${u['email']}',
                              style: const TextStyle(fontSize: 12, color: AppColors.neutralSlate),
                            ),
                            const SizedBox(height: 4),
                            Wrap(
                              spacing: 6,
                              runSpacing: 4,
                              children: [
                                _SmallTag(label: roles.isEmpty ? '-' : roles),
                                if (perms.isNotEmpty)
                                  _SmallTag(
                                    label: perms,
                                    color: AppColors.pendingBlue,
                                    bg: AppColors.pendingBg,
                                  ),
                              ],
                            ),
                          ],
                        ),
                      ),
                      const SizedBox(width: 8),
                      OutlinedButton(
                        style: OutlinedButton.styleFrom(
                          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
                          minimumSize: Size.zero,
                          foregroundColor: active ? AppColors.onlineGreen : AppColors.dangerRed,
                          side: BorderSide(
                            color: active ? AppColors.onlineGreen : AppColors.dangerRed,
                          ),
                        ),
                        onPressed: () => _toggleUserActive(u),
                        child: Text(
                          active ? _t('အသုံးပြုဆဲ', 'ACTIVE') : _t('ပိတ်ထား', 'INACTIVE'),
                          style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w700),
                        ),
                      ),
                    ],
                  ),
                );
              }).toList(),
            ),
          ),
          const SizedBox(height: 10),
          _SectionCard(
            title: '${_t('ဆေးခန်း ဆက်တင်များ', 'Clinic Settings')} (${_settings.length})',
            icon: Icons.settings_outlined,
            child: _settings.isEmpty
                ? Text(
                    _t(
                      'ဆေးခန်းဆက်တင် မရှိသေးပါ ("ဆေးခန်းဆက်တင်" ခလုတ်မှ ထည့်နိုင်ပါသည်)။',
                      'No clinic settings configured yet. Use "Clinic Settings" above to add one.',
                    ),
                    style: const TextStyle(fontSize: 13, color: AppColors.neutralSlate),
                  )
                : Column(
                    children: _settings
                        .map(
                          (s) => ListTile(
                            dense: true,
                            contentPadding: EdgeInsets.zero,
                            title: Text(
                              '${s['setting_key']}',
                              style: const TextStyle(fontWeight: FontWeight.w600),
                            ),
                            subtitle: Text('${s['setting_value']}'),
                            trailing: IconButton(
                              icon: const Icon(Icons.edit_outlined, size: 18),
                              onPressed: () => _editSettingDialog(
                                initialKey: s['setting_key'] as String?,
                                initialVal: s['setting_value']?.toString(),
                              ),
                            ),
                          ),
                        )
                        .toList(),
                  ),
          ),
          if (_duplicates.isNotEmpty) ...[
            const SizedBox(height: 10),
            Card(
              color: AppColors.offlineBg,
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${_t('တူညီနိုင်သော လူနာမှတ်တမ်းများ', 'Duplicate Patient Candidates')} (${_duplicates.length})',
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                    const SizedBox(height: 6),
                    ..._duplicates.map(
                      (d) => ListTile(
                        contentPadding: EdgeInsets.zero,
                        title: Text('${d['primary_name']} <-> ${d['duplicate_name']}'),
                        subtitle: Text('DOB: ${d['dob']} · ${d['reason']}'),
                        trailing: FilledButton(
                          onPressed: () async {
                            final patRepo = context.read<PatientRepository>();
                            final messenger = ScaffoldMessenger.of(context);
                            try {
                              await patRepo.mergePatients(
                                sourcePatientId: d['duplicate_patient_id'] as String,
                                targetPatientId: d['primary_patient_id'] as String,
                                reason: 'Admin verified manual merge',
                              );
                              await _loadAdminData();
                              if (mounted) {
                                messenger.showSnackBar(
                                  SnackBar(
                                    content: Text(_t('လူနာမှတ်တမ်း ပေါင်းစည်းပြီးပါပြီ။', 'Patients merged successfully.')),
                                  ),
                                );
                              }
                            } on ApiException catch (e) {
                              if (mounted) {
                                messenger.showSnackBar(SnackBar(content: Text(e.message)));
                              }
                            } catch (e) {
                              if (mounted) {
                                messenger.showSnackBar(SnackBar(content: Text(e.toString())));
                              }
                            }
                          },
                          child: Text(_t('ပေါင်းစည်းမည်', 'Merge')),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
          const SizedBox(height: 10),
          _SectionCard(
            title: _t('စနစ် Audit မှတ်တမ်းများ (ဖတ်ရှုရန်သာ)', 'Immutable Audit Logs'),
            icon: Icons.security,
            child: _auditLogs.isEmpty
                ? Text(
                    _t('Audit မှတ်တမ်း မရှိသေးပါ။', 'No audit logs yet.'),
                    style: const TextStyle(fontSize: 13, color: AppColors.neutralSlate),
                  )
                : Column(
                    children: _auditLogs.take(15).map(
                          (log) => ListTile(
                            dense: true,
                            contentPadding: EdgeInsets.zero,
                            leading: const Icon(
                              Icons.verified_user_outlined,
                              size: 18,
                              color: AppColors.clinicalPrimary,
                            ),
                            title: Text(
                              '${log['action']} · ${log['entity_type']}',
                              style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                            ),
                            subtitle: Text(
                              '${log['created_at']}',
                              style: const TextStyle(fontSize: 11, color: AppColors.neutralSlate),
                            ),
                          ),
                        ).toList(),
                  ),
          ),
        ],
      ),
    );
  }
}

class _SectionCard extends StatelessWidget {
  const _SectionCard({
    required this.title,
    required this.icon,
    required this.child,
    this.badgeText,
  });

  final String title;
  final IconData icon;
  final Widget child;
  final String? badgeText;

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: EdgeInsets.zero,
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, size: 18, color: AppColors.clinicalPrimary),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    title,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(fontSize: 15),
                  ),
                ),
                if (badgeText != null)
                  _SmallTag(
                    label: badgeText!,
                    color: AppColors.clinicalPrimaryDark,
                    bg: AppColors.clinicalBackground,
                  ),
              ],
            ),
            const SizedBox(height: 10),
            child,
          ],
        ),
      ),
    );
  }
}

class _QuickActionButton extends StatelessWidget {
  const _QuickActionButton({
    required this.icon,
    required this.label,
    required this.onPressed,
    this.isPrimary = false,
  });

  final IconData icon;
  final String label;
  final VoidCallback onPressed;
  final bool isPrimary;

  @override
  Widget build(BuildContext context) {
    final style = ElevatedButton.styleFrom(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      elevation: 0,
      backgroundColor: isPrimary ? AppColors.clinicalPrimary : AppColors.clinicalBackground,
      foregroundColor: isPrimary ? Colors.white : AppColors.clinicalPrimaryDark,
      side: isPrimary ? null : const BorderSide(color: AppColors.clinicalBorder),
    );
    return ElevatedButton.icon(
      style: style,
      onPressed: onPressed,
      icon: Icon(icon, size: 18),
      label: Text(
        label,
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
        style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600),
      ),
    );
  }
}

class _KpiRow extends StatelessWidget {
  const _KpiRow({required this.first, required this.second});

  final Widget first;
  final Widget second;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Expanded(child: first),
        const SizedBox(width: 8),
        Expanded(child: second),
      ],
    );
  }
}

class _KpiTile extends StatelessWidget {
  const _KpiTile({
    required this.label,
    required this.value,
    required this.icon,
    this.accentColor,
    this.bgColor,
  });

  final String label;
  final String value;
  final IconData icon;
  final Color? accentColor;
  final Color? bgColor;

  @override
  Widget build(BuildContext context) {
    final fg = accentColor ?? AppColors.clinicalPrimaryDark;
    final bg = bgColor ?? AppColors.neutralLight;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 10),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(
          color: accentColor != null ? accentColor!.withValues(alpha: 0.35) : Colors.black12,
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(icon, size: 15, color: fg),
              const SizedBox(width: 6),
              Expanded(
                child: Text(
                  value,
                  textAlign: TextAlign.end,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: fg),
                ),
              ),
            ],
          ),
          const SizedBox(height: 4),
          Text(
            label,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(fontSize: 12, color: AppColors.neutralSlate),
          ),
        ],
      ),
    );
  }
}

class _SmallTag extends StatelessWidget {
  const _SmallTag({
    required this.label,
    this.color = AppColors.clinicalPrimaryDark,
    this.bg = AppColors.clinicalBackground,
  });

  final String label;
  final Color color;
  final Color bg;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
      decoration: BoxDecoration(
        color: bg,
        borderRadius: BorderRadius.circular(6),
      ),
      child: Text(
        label,
        style: TextStyle(fontSize: 11, fontWeight: FontWeight.w600, color: color),
      ),
    );
  }
}
