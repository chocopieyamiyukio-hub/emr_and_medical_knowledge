import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/api_endpoints.dart';
import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../constants/app_theme.dart';
import '../../logic/knowledge/knowledge_bloc.dart';
import '../../logic/knowledge/knowledge_event.dart';
import '../../logic/knowledge/knowledge_state.dart';
import '../../models/knowledge_model.dart';
import '../../models/user_model.dart';
import '../../repositories/knowledge_repository.dart';
import '../../services/dio_client_service.dart';

/// Public Bilingual Medical Knowledge Hub (Categories, FTS5/pg_trgm Search, Offline Packs, Bookmarks, Governance) (FR-KH)။
class KnowledgeHubScreen extends StatefulWidget {
  const KnowledgeHubScreen({super.key, required this.lang, this.currentUser});

  final String lang;
  final UserModel? currentUser;

  @override
  State<KnowledgeHubScreen> createState() => _KnowledgeHubScreenState();
}

class _KnowledgeHubScreenState extends State<KnowledgeHubScreen> {
  final _searchCtrl = TextEditingController();
  String? _selectedCategory;

  bool get _hasGovernanceAccess {
    final u = widget.currentUser;
    if (u == null) return false;
    return u.hasRole('ADMIN') ||
        u.hasPermission('CONTENT_AUTHOR') ||
        u.hasPermission('CONTENT_REVIEW') ||
        u.hasPermission('CONTENT_PUBLISH');
  }

  Future<void> _openGovernanceDialog(
    List<KnowledgeCategoryModel> categories,
    List<KnowledgeArticleModel> loadedArticles,
  ) async {
    final dioClient = context.read<DioClientService>();
    final messenger = ScaffoldMessenger.of(context);
    final kBloc = context.read<KnowledgeBloc>();

    var sources = <Map<String, dynamic>>[];
    try {
      final res = await dioClient.client.get<List<dynamic>>(
        ApiEndpoints.adminKnowledgeSources,
      );
      sources = (res.data ?? const [])
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
    } on DioException catch (e) {
      if (!mounted) return;
      messenger.showSnackBar(
        SnackBar(content: Text(dioClient.parseError(e).message)),
      );
      return;
    }
    if (!mounted) return;

    var selectedCatId = categories.isNotEmpty ? categories.first.id : '';
    var selectedSourceId = sources.isNotEmpty
        ? sources.first['id'] as String
        : '';
    var draftLang = widget.lang == 'my' ? 'my' : 'en';
    String? activeArticleId = loadedArticles.isNotEmpty
        ? loadedArticles.first.articleId
        : null;
    String? activeVersionId = loadedArticles.isNotEmpty
        ? loadedArticles.first.versionId
        : null;
    var workflowStatus = loadedArticles.isNotEmpty ? 'PUBLISHED' : 'NONE';

    final orgCtrl = TextEditingController(text: 'WHO Primary Care');
    final srcTitleCtrl = TextEditingController(
      text: 'Essential Medicines & Health Guide',
    );
    final licenseCtrl = TextEditingController(text: 'CC-BY-4.0');
    final attribCtrl = TextEditingController(
      text: 'World Health Organization (CC-BY-4.0)',
    );

    final slugCtrl = TextEditingController();
    final titleCtrl = TextEditingController();
    final summaryCtrl = TextEditingController();
    final overviewCtrl = TextEditingController();
    final withdrawReasonCtrl = TextEditingController(
      text: 'Superseded by updated clinical guidance',
    );
    final articleIdCtrl = TextEditingController(text: activeArticleId ?? '');
    final versionIdCtrl = TextEditingController(text: activeVersionId ?? '');

    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) {
          final u = widget.currentUser!;
          final canAuthor =
              u.hasRole('ADMIN') || u.hasPermission('CONTENT_AUTHOR');
          final canReview =
              u.hasRole('ADMIN') || u.hasPermission('CONTENT_REVIEW');
          final canPublish =
              u.hasRole('ADMIN') || u.hasPermission('CONTENT_PUBLISH');

          final screen = MediaQuery.sizeOf(ctx);
          final dialogWidth = screen.width < 720 ? screen.width - 32 : 720.0;
          final dialogHeight = (screen.height * 0.76).clamp(420.0, 760.0);

          Widget sectionHeading(String number, String title) {
            return Padding(
              padding: const EdgeInsets.only(top: 4, bottom: 12),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    width: 30,
                    height: 30,
                    alignment: Alignment.center,
                    decoration: BoxDecoration(
                      color: AppColors.knowledgePrimary.withValues(alpha: 0.12),
                      borderRadius: BorderRadius.circular(15),
                    ),
                    child: Text(
                      number,
                      style: TextStyle(
                        color: AppColors.knowledgePrimaryDark,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      title,
                      style: Theme.of(ctx).textTheme.titleMedium
                          ?.copyWith(fontWeight: FontWeight.w700),
                    ),
                  ),
                ],
              ),
            );
          }

          return AlertDialog(
            insetPadding: const EdgeInsets.symmetric(
              horizontal: 16,
              vertical: 24,
            ),
            titlePadding: const EdgeInsets.fromLTRB(24, 22, 24, 8),
            contentPadding: const EdgeInsets.fromLTRB(24, 0, 24, 0),
            actionsPadding: const EdgeInsets.fromLTRB(24, 8, 24, 16),
            title: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Icon(
                  Icons.fact_check_outlined,
                  color: AppColors.knowledgePrimary,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    'Knowledge Governance',
                    style: Theme.of(ctx).textTheme.headlineSmall
                        ?.copyWith(fontWeight: FontWeight.w700),
                  ),
                ),
              ],
            ),
            content: SizedBox(
              width: dialogWidth,
              height: dialogHeight,
              child: Scrollbar(
                thumbVisibility: true,
                child: SingleChildScrollView(
                  padding: const EdgeInsets.only(right: 12, bottom: 12),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.stretch,
                    children: [
                      Text(
                        'Register sources, prepare drafts, and move articles through review.',
                        style: Theme.of(ctx).textTheme.bodyMedium?.copyWith(
                          color: Theme.of(ctx).colorScheme.onSurfaceVariant,
                        ),
                      ),
                      const SizedBox(height: 20),
                      if (canAuthor) ...[
                        sectionHeading('1', 'Register source and license'),
                        TextField(
                          controller: orgCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Organization',
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextField(
                          controller: srcTitleCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Source Title',
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextField(
                          controller: licenseCtrl,
                          decoration: const InputDecoration(
                            labelText: 'License Code',
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextField(
                          controller: attribCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Attribution Text',
                          ),
                        ),
                        const SizedBox(height: 14),
                        OutlinedButton(
                          onPressed: () async {
                            try {
                              final res = await dioClient.client
                                  .post<Map<String, dynamic>>(
                                    ApiEndpoints.adminKnowledgeSources,
                                    data: {
                                      'organization': orgCtrl.text.trim(),
                                      'title': srcTitleCtrl.text.trim(),
                                      'license_code': licenseCtrl.text.trim(),
                                      'reuse_status': 'APPROVED',
                                      'attribution_text': attribCtrl.text
                                          .trim(),
                                    },
                                  );
                              final created = res.data!;
                              setLocal(() {
                                sources = [created, ...sources];
                                selectedSourceId = created['id'] as String;
                              });
                              messenger.showSnackBar(
                                const SnackBar(
                                  content: Text('Source registered.'),
                                ),
                              );
                            } on DioException catch (e) {
                              messenger.showSnackBar(
                                SnackBar(
                                  content: Text(
                                    dioClient.parseError(e).message,
                                  ),
                                ),
                              );
                            }
                          },
                          child: const Text('Register Source'),
                        ),
                        const Divider(height: 32),
                        sectionHeading('2', 'Create bilingual draft article'),
                        if (categories.isNotEmpty)
                          DropdownButtonFormField<String>(
                            initialValue: selectedCatId,
                            isExpanded: true,
                            decoration: const InputDecoration(
                              labelText: 'Category',
                            ),
                            menuMaxHeight: 320,
                            items: categories
                                .map(
                                  (c) => DropdownMenuItem<String>(
                                    value: c.id,
                                    child: Text(c.localizedName(widget.lang)),
                                  ),
                                )
                                .toList(),
                            onChanged: (v) {
                              if (v != null) setLocal(() => selectedCatId = v);
                            },
                          ),
                        if (sources.isNotEmpty)
                          DropdownButtonFormField<String>(
                            initialValue: selectedSourceId,
                            isExpanded: true,
                            decoration: const InputDecoration(
                              labelText: 'Approved Source',
                            ),
                            menuMaxHeight: 320,
                            items: sources
                                .map(
                                  (s) => DropdownMenuItem<String>(
                                    value: s['id'] as String,
                                    child: Text(
                                      '${s['organization']} — ${s['license_code']}',
                                    ),
                                  ),
                                )
                                .toList(),
                            onChanged: (v) {
                              if (v != null) {
                                setLocal(() => selectedSourceId = v);
                              }
                            },
                          ),
                        DropdownButtonFormField<String>(
                          initialValue: draftLang,
                          decoration: const InputDecoration(
                            labelText: 'Language',
                          ),
                          menuMaxHeight: 160,
                          items: const [
                            DropdownMenuItem(
                              value: 'en',
                              child: Text('English (en)'),
                            ),
                            DropdownMenuItem(
                              value: 'my',
                              child: Text('Myanmar (my)'),
                            ),
                          ],
                          onChanged: (v) {
                            if (v != null) setLocal(() => draftLang = v);
                          },
                        ),
                        const SizedBox(height: 10),
                        TextField(
                          controller: slugCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Slug (lowercase a-z0-9-)',
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextField(
                          controller: titleCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Article Title (>=3 chars)',
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextField(
                          controller: summaryCtrl,
                          decoration: const InputDecoration(
                            labelText: 'Summary (>=10 chars)',
                          ),
                        ),
                        const SizedBox(height: 10),
                        TextField(
                          controller: overviewCtrl,
                          maxLines: 2,
                          decoration: const InputDecoration(
                            labelText: 'Overview Section (>=10 chars)',
                          ),
                        ),
                        const SizedBox(height: 14),
                        FilledButton(
                          onPressed: () async {
                            if (selectedCatId.isEmpty ||
                                selectedSourceId.isEmpty) {
                              return;
                            }
                            try {
                              final res = await dioClient.client
                                  .post<Map<String, dynamic>>(
                                    ApiEndpoints.adminKnowledgeArticles,
                                    data: {
                                      'category_id': selectedCatId,
                                      'source_id': selectedSourceId,
                                      'slug': slugCtrl.text.trim(),
                                      'language_code': draftLang,
                                      'title': titleCtrl.text.trim(),
                                      'summary': summaryCtrl.text.trim(),
                                      'body_json': {
                                        'overview': overviewCtrl.text.trim(),
                                      },
                                    },
                                  );
                              final d = res.data!;
                              final ver = Map<String, dynamic>.from(
                                d['version'] as Map,
                              );
                              setLocal(() {
                                activeArticleId = d['article_id'] as String;
                                activeVersionId = ver['id'] as String;
                                articleIdCtrl.text = activeArticleId!;
                                versionIdCtrl.text = activeVersionId!;
                                workflowStatus = ver['status'] as String;
                              });
                              messenger.showSnackBar(
                                const SnackBar(
                                  content: Text('Draft article created.'),
                                ),
                              );
                            } on DioException catch (e) {
                              messenger.showSnackBar(
                                SnackBar(
                                  content: Text(
                                    dioClient.parseError(e).message,
                                  ),
                                ),
                              );
                            }
                          },
                          child: const Text('Save Draft Article'),
                        ),
                        const Divider(height: 32),
                      ],
                      sectionHeading(
                        '3',
                        'Editorial workflow · $workflowStatus',
                      ),
                      if (loadedArticles.isNotEmpty)
                        DropdownButtonFormField<KnowledgeArticleModel>(
                          initialValue: loadedArticles.first,
                          isExpanded: true,
                          decoration: const InputDecoration(
                            labelText: 'Quick-Pick Published Article',
                          ),
                          menuMaxHeight: 320,
                          items: loadedArticles
                              .map(
                                (a) => DropdownMenuItem<KnowledgeArticleModel>(
                                  value: a,
                                  child: Text('${a.title} (${a.languageCode})'),
                                ),
                              )
                              .toList(),
                          onChanged: (art) {
                            if (art != null) {
                              setLocal(() {
                                activeArticleId = art.articleId;
                                activeVersionId = art.versionId;
                                articleIdCtrl.text = art.articleId;
                                versionIdCtrl.text = art.versionId;
                                workflowStatus = 'PUBLISHED';
                              });
                            }
                          },
                        ),
                      const SizedBox(height: 10),
                      TextField(
                        controller: articleIdCtrl,
                        decoration: const InputDecoration(
                          labelText: 'Target Article UUID',
                        ),
                      ),
                      const SizedBox(height: 10),
                      TextField(
                        controller: versionIdCtrl,
                        decoration: const InputDecoration(
                          labelText: 'Target Version UUID',
                        ),
                      ),
                      const SizedBox(height: 10),
                      TextField(
                        controller: withdrawReasonCtrl,
                        decoration: const InputDecoration(
                          labelText: 'Withdrawal Reason (for Withdraw)',
                        ),
                      ),
                      const SizedBox(height: 16),
                      Wrap(
                        spacing: 6,
                        runSpacing: 6,
                        children: [
                          if (canAuthor)
                            OutlinedButton(
                              onPressed: () async {
                                final aId = articleIdCtrl.text.trim();
                                final vId = versionIdCtrl.text.trim();
                                if (aId.isEmpty) return;
                                try {
                                  final res = await dioClient.client
                                      .post<Map<String, dynamic>>(
                                        ApiEndpoints.adminKnowledgeSubmitReview(
                                          aId,
                                        ),
                                        queryParameters: {
                                          if (vId.isNotEmpty) 'version_id': vId,
                                        },
                                      );
                                  setLocal(
                                    () => workflowStatus =
                                        res.data!['status'] as String,
                                  );
                                  messenger.showSnackBar(
                                    const SnackBar(
                                      content: Text(
                                        'Submitted for dual review.',
                                      ),
                                    ),
                                  );
                                } on DioException catch (e) {
                                  messenger.showSnackBar(
                                    SnackBar(
                                      content: Text(
                                        dioClient.parseError(e).message,
                                      ),
                                    ),
                                  );
                                }
                              },
                              child: const Text('Submit Review'),
                            ),
                          if (canReview) ...[
                            OutlinedButton(
                              onPressed: () async {
                                final aId = articleIdCtrl.text.trim();
                                final vId = versionIdCtrl.text.trim();
                                if (aId.isEmpty || vId.isEmpty) return;
                                try {
                                  final res = await dioClient.client
                                      .post<Map<String, dynamic>>(
                                        ApiEndpoints.adminKnowledgeApprove(aId),
                                        data: {
                                          'version_id': vId,
                                          'review_type': 'MEDICAL',
                                          'decision': 'APPROVED',
                                        },
                                      );
                                  setLocal(
                                    () => workflowStatus =
                                        res.data!['status'] as String,
                                  );
                                  messenger.showSnackBar(
                                    const SnackBar(
                                      content: Text('Medical review approved.'),
                                    ),
                                  );
                                } on DioException catch (e) {
                                  messenger.showSnackBar(
                                    SnackBar(
                                      content: Text(
                                        dioClient.parseError(e).message,
                                      ),
                                    ),
                                  );
                                }
                              },
                              child: const Text('Approve Medical'),
                            ),
                            OutlinedButton(
                              onPressed: () async {
                                final aId = articleIdCtrl.text.trim();
                                final vId = versionIdCtrl.text.trim();
                                if (aId.isEmpty || vId.isEmpty) return;
                                try {
                                  final res = await dioClient.client
                                      .post<Map<String, dynamic>>(
                                        ApiEndpoints.adminKnowledgeApprove(aId),
                                        data: {
                                          'version_id': vId,
                                          'review_type': 'TRANSLATION',
                                          'decision': 'APPROVED',
                                        },
                                      );
                                  setLocal(
                                    () => workflowStatus =
                                        res.data!['status'] as String,
                                  );
                                  messenger.showSnackBar(
                                    const SnackBar(
                                      content: Text(
                                        'Translation review approved.',
                                      ),
                                    ),
                                  );
                                } on DioException catch (e) {
                                  messenger.showSnackBar(
                                    SnackBar(
                                      content: Text(
                                        dioClient.parseError(e).message,
                                      ),
                                    ),
                                  );
                                }
                              },
                              child: const Text('Approve Translation'),
                            ),
                          ],
                          if (canPublish) ...[
                            FilledButton(
                              onPressed: () async {
                                final aId = articleIdCtrl.text.trim();
                                final vId = versionIdCtrl.text.trim();
                                if (aId.isEmpty || vId.isEmpty) return;
                                try {
                                  await dioClient.client
                                      .post<Map<String, dynamic>>(
                                        ApiEndpoints.adminKnowledgePublish(aId),
                                        data: {'version_id': vId},
                                      );
                                  setLocal(() => workflowStatus = 'PUBLISHED');
                                  kBloc.add(
                                    KnowledgeHubLoaded(
                                      languageCode: widget.lang,
                                    ),
                                  );
                                  messenger.showSnackBar(
                                    const SnackBar(content: Text('Published!')),
                                  );
                                } on DioException catch (e) {
                                  messenger.showSnackBar(
                                    SnackBar(
                                      content: Text(
                                        dioClient.parseError(e).message,
                                      ),
                                    ),
                                  );
                                }
                              },
                              child: const Text('Publish'),
                            ),
                            TextButton(
                              style: TextButton.styleFrom(
                                foregroundColor: AppColors.dangerRed,
                              ),
                              onPressed: () async {
                                final aId = articleIdCtrl.text.trim();
                                final vId = versionIdCtrl.text.trim();
                                if (aId.isEmpty) return;
                                try {
                                  await dioClient.client.post<
                                    Map<String, dynamic>
                                  >(
                                    ApiEndpoints.adminKnowledgeWithdraw(aId),
                                    data: {
                                      if (vId.isNotEmpty) 'version_id': vId,
                                      'reason': withdrawReasonCtrl.text.trim(),
                                    },
                                  );
                                  setLocal(() => workflowStatus = 'WITHDRAWN');
                                  kBloc.add(const KnowledgeDeltaSynced());
                                  messenger.showSnackBar(
                                    const SnackBar(
                                      content: Text(
                                        'Article withdrawn & sync delta queued.',
                                      ),
                                    ),
                                  );
                                } on DioException catch (e) {
                                  messenger.showSnackBar(
                                    SnackBar(
                                      content: Text(
                                        dioClient.parseError(e).message,
                                      ),
                                    ),
                                  );
                                }
                              },
                              child: const Text('Withdraw'),
                            ),
                          ],
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            ),
            actions: [
              TextButton.icon(
                onPressed: () => Navigator.pop(ctx),
                icon: const Icon(Icons.close),
                label: const Text('Close'),
              ),
            ],
          );
        },
      ),
    );
  }

  @override
  void initState() {
    super.initState();
    context.read<KnowledgeBloc>().add(
      KnowledgeHubLoaded(languageCode: widget.lang),
    );
  }

  @override
  void didUpdateWidget(covariant KnowledgeHubScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.lang != widget.lang) {
      final q = _searchCtrl.text.trim();
      if (q.isNotEmpty) {
        context.read<KnowledgeBloc>().add(
          KnowledgeSearched(query: q, languageCode: widget.lang),
        );
      } else {
        context.read<KnowledgeBloc>().add(
          KnowledgeHubLoaded(
            categorySlug: _selectedCategory,
            languageCode: widget.lang,
          ),
        );
      }
    }
  }

  @override
  void dispose() {
    _searchCtrl.dispose();
    super.dispose();
  }

  void _openArticleReader(KnowledgeArticleModel art) {
    context.read<KnowledgeRepository>().recordRead(art.articleId);
    final fbCtrl = TextEditingController();

    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (ctx) => Theme(
        data: AppTheme.knowledgeTheme,
        child: DraggableScrollableSheet(
          expand: false,
          initialChildSize: 0.85,
          builder: (_, scrollCtrl) => Padding(
            padding: const EdgeInsets.all(16),
            child: ListView(
              controller: scrollCtrl,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: Text(
                        art.title,
                        style: Theme.of(context).textTheme.titleLarge,
                      ),
                    ),
                    IconButton(
                      icon: Icon(
                        art.isBookmarked
                            ? Icons.bookmark
                            : Icons.bookmark_border,
                        color: AppColors.knowledgePrimary,
                      ),
                      onPressed: () {
                        context.read<KnowledgeBloc>().add(
                          KnowledgeBookmarkToggled(
                            art.articleId,
                            !art.isBookmarked,
                          ),
                        );
                        Navigator.pop(ctx);
                      },
                    ),
                  ],
                ),
                Wrap(
                  spacing: 8,
                  children: [
                    Chip(
                      label: Text(
                        'v${art.versionNumber} · ${art.languageCode.toUpperCase()}',
                      ),
                    ),
                    Chip(label: Text(art.source.organization)),
                    if (art.isCachedOffline)
                      Chip(
                        avatar: const Icon(Icons.offline_pin, size: 16),
                        label: Text(
                          AppStrings.t(widget.lang, 'knowledge_offline_badge'),
                        ),
                      ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  art.summary,
                  style: const TextStyle(fontWeight: FontWeight.w500),
                ),
                const Divider(height: 24),
                ...art.bodyJson.entries.map(
                  (entry) => Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          entry.key.replaceAll('_', ' ').toUpperCase(),
                          style: const TextStyle(
                            fontWeight: FontWeight.bold,
                            color: AppColors.knowledgePrimaryDark,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          entry.value is List
                              ? (entry.value as List).join('\n• ')
                              : entry.value.toString(),
                        ),
                      ],
                    ),
                  ),
                ),
                const Divider(height: 24),
                Text(
                  'Attribution: ${art.source.attributionText} (${art.source.licenseCode})',
                  style: const TextStyle(
                    fontSize: 12,
                    color: AppColors.neutralSlate,
                  ),
                ),
                if (art.lastReviewedAt != null)
                  Text(
                    'Last Reviewed: ${art.lastReviewedAt!.toIso8601String().substring(0, 10)}',
                    style: const TextStyle(
                      fontSize: 12,
                      color: AppColors.neutralSlate,
                    ),
                  ),
                const SizedBox(height: 8),
                Container(
                  padding: const EdgeInsets.all(10),
                  decoration: BoxDecoration(
                    color: AppColors.knowledgeBackground,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Text(
                    art.educationalDisclaimer.isNotEmpty
                        ? art.educationalDisclaimer
                        : AppStrings.t(widget.lang, 'ai_disclaimer'),
                    style: const TextStyle(fontSize: 12),
                  ),
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: fbCtrl,
                        decoration: const InputDecoration(
                          labelText: 'Article Feedback (Optional)',
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    FilledButton(
                      onPressed: () async {
                        final msg = fbCtrl.text.trim();
                        if (msg.length < 3) {
                          ScaffoldMessenger.of(context).showSnackBar(
                            const SnackBar(
                              content: Text(
                                'Feedback ကို အနည်းဆုံး ၃ လုံး ရေးသားပါ။',
                              ),
                            ),
                          );
                          return;
                        }
                        final repo = context.read<KnowledgeRepository>();
                        final messenger = ScaffoldMessenger.of(context);
                        try {
                          await repo.submitFeedback(
                            versionId: art.versionId,
                            languageCode: art.languageCode,
                            message: msg,
                          );
                          if (ctx.mounted) Navigator.pop(ctx);
                          messenger.showSnackBar(
                            const SnackBar(
                              content: Text('Feedback ပေးပို့ပြီးပါပြီ။'),
                            ),
                          );
                        } on ApiException catch (e) {
                          messenger.showSnackBar(
                            SnackBar(content: Text(e.message)),
                          );
                        } catch (e) {
                          messenger.showSnackBar(
                            SnackBar(content: Text(e.toString())),
                          );
                        }
                      },
                      child: const Text('Send'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    // Private Clinical EMR နှင့် Visual Theme သီးခြားခွဲခြားခြင်း (FR-KH-021)
    return Theme(
      data: AppTheme.knowledgeTheme,
      child: Container(
        color: AppColors.knowledgeBackground,
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _searchCtrl,
                      decoration: InputDecoration(
                        hintText: AppStrings.t(widget.lang, 'search_hint'),
                        prefixIcon: const Icon(Icons.search),
                      ),
                      onSubmitted: (q) => context.read<KnowledgeBloc>().add(
                        KnowledgeSearched(query: q, languageCode: widget.lang),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  if (_hasGovernanceAccess)
                    BlocBuilder<KnowledgeBloc, KnowledgeState>(
                      builder: (context, kState) => IconButton(
                        tooltip: 'Editorial Governance (Author/Review/Publish)',
                        icon: const Icon(Icons.edit_document),
                        onPressed: () => _openGovernanceDialog(
                          kState is KnowledgeLoaded
                              ? kState.categories
                              : const [],
                          kState is KnowledgeLoaded
                              ? kState.articles
                              : const [],
                        ),
                      ),
                    ),
                  IconButton(
                    tooltip: 'Sync Knowledge Delta & Withdrawals',
                    icon: const Icon(Icons.sync),
                    onPressed: () => context.read<KnowledgeBloc>().add(
                      const KnowledgeDeltaSynced(),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: BlocBuilder<KnowledgeBloc, KnowledgeState>(
                builder: (context, state) {
                  if (state is KnowledgeLoading) {
                    return const Center(child: CircularProgressIndicator());
                  }
                  if (state is KnowledgeError) {
                    return Center(
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Text(
                              state.message,
                              style: const TextStyle(
                                color: AppColors.dangerRed,
                              ),
                              textAlign: TextAlign.center,
                            ),
                            const SizedBox(height: 12),
                            FilledButton.icon(
                              onPressed: () =>
                                  context.read<KnowledgeBloc>().add(
                                    KnowledgeHubLoaded(
                                      categorySlug: _selectedCategory,
                                      languageCode: widget.lang,
                                    ),
                                  ),
                              icon: const Icon(Icons.refresh),
                              label: const Text('Retry'),
                            ),
                          ],
                        ),
                      ),
                    );
                  }
                  if (state is KnowledgeLoaded) {
                    return ListView(
                      padding: const EdgeInsets.symmetric(horizontal: 12),
                      children: [
                        if (state.noticeMessage != null)
                          Padding(
                            padding: const EdgeInsets.only(bottom: 8),
                            child: Text(
                              state.noticeMessage!,
                              style: const TextStyle(
                                color: AppColors.knowledgePrimaryDark,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                          ),
                        SizedBox(
                          height: 44,
                          child: ListView(
                            scrollDirection: Axis.horizontal,
                            children: [
                              Padding(
                                padding: const EdgeInsets.only(right: 6),
                                child: ChoiceChip(
                                  label: const Text('All'),
                                  selected: _selectedCategory == null,
                                  onSelected: (_) {
                                    setState(() => _selectedCategory = null);
                                    context.read<KnowledgeBloc>().add(
                                      KnowledgeHubLoaded(
                                        languageCode: widget.lang,
                                      ),
                                    );
                                  },
                                ),
                              ),
                              ...state.categories.map(
                                (c) => Padding(
                                  padding: const EdgeInsets.only(right: 6),
                                  child: ChoiceChip(
                                    label: Text(c.localizedName(widget.lang)),
                                    selected: _selectedCategory == c.slug,
                                    onSelected: (_) {
                                      setState(
                                        () => _selectedCategory = c.slug,
                                      );
                                      context.read<KnowledgeBloc>().add(
                                        KnowledgeHubLoaded(
                                          categorySlug: c.slug,
                                          languageCode: widget.lang,
                                        ),
                                      );
                                    },
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ),
                        if (state.packs.isNotEmpty) ...[
                          const SizedBox(height: 10),
                          Text(
                            'Offline Knowledge Packs',
                            style: Theme.of(context).textTheme.titleMedium,
                          ),
                          ...state.packs.map(
                            (p) => Card(
                              child: ListTile(
                                leading: const Icon(
                                  Icons.download_for_offline,
                                  color: AppColors.knowledgePrimary,
                                ),
                                title: Text(
                                  '${p.name} (${p.languageCode.toUpperCase()})',
                                ),
                                subtitle: Text(
                                  'v${p.versionTag} · ${(p.sizeBytes / 1024).toStringAsFixed(1)} KB',
                                ),
                                trailing: FilledButton(
                                  onPressed: () => context
                                      .read<KnowledgeBloc>()
                                      .add(KnowledgePackDownloaded(p.id)),
                                  child: const Text('Download'),
                                ),
                              ),
                            ),
                          ),
                        ],
                        const SizedBox(height: 10),
                        ...state.articles.map(
                          (art) => Card(
                            margin: const EdgeInsets.only(bottom: 10),
                            child: ListTile(
                              onTap: () => _openArticleReader(art),
                              title: Text(art.title),
                              subtitle: Text(
                                '${art.summary}\n${art.source.organization} · v${art.versionNumber}',
                                maxLines: 3,
                                overflow: TextOverflow.ellipsis,
                              ),
                              trailing: Wrap(
                                spacing: 4,
                                children: [
                                  if (art.isCachedOffline)
                                    const Icon(
                                      Icons.offline_pin,
                                      color: AppColors.onlineGreen,
                                    ),
                                  IconButton(
                                    icon: const Icon(Icons.download_outlined),
                                    tooltip: 'Save Offline',
                                    onPressed: () => context
                                        .read<KnowledgeBloc>()
                                        .add(KnowledgeArticleSavedOffline(art)),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),
                      ],
                    );
                  }
                  return const SizedBox.shrink();
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
