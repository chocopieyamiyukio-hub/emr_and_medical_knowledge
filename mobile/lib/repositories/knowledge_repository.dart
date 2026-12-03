import 'package:dio/dio.dart';

import '../constants/api_endpoints.dart';
import '../models/knowledge_model.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';
import '../services/knowledge_db_service.dart';

/// Medical Knowledge Hub Repository (Online `pg_trgm` Search + Offline `FTS5` Packs & Withdrawal Sync)။
class KnowledgeRepository {
  KnowledgeRepository({
    required this._dioClient,
    required this._knowledgeDb,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final KnowledgeDbService _knowledgeDb;
  final ConnectivityService _connectivity;

  Future<List<KnowledgeCategoryModel>> listCategories() async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.knowledgeCategories,
        );
        return (res.data ?? const [])
            .map((e) => KnowledgeCategoryModel.fromJson(Map<String, dynamic>.from(e as Map)))
            .toList();
      } catch (_) {}
    }
    return _knowledgeDb.getCachedCategories();
  }

  Future<List<KnowledgeArticleModel>> listArticles({
    String? categorySlug,
    String? languageCode,
  }) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.knowledgeArticles,
          queryParameters: {
            'category_slug': ?categorySlug,
            'lang': ?languageCode,
          },
        );
        final list = (res.data ?? const [])
            .map((e) => KnowledgeArticleModel.fromApiJson(Map<String, dynamic>.from(e as Map)))
            .toList();
        return list;
      } catch (_) {}
    }
    return _knowledgeDb.searchCachedArticles(languageCode: languageCode);
  }

  /// Online Full-Text နှင့် Offline FTS5 ရှာဖွေမှု (FR-KH-022, NFR-PERF-004, TC-018)
  Future<List<KnowledgeArticleModel>> searchArticles({
    required String query,
    String? languageCode,
  }) async {
    if (await _connectivity.isOnline()) {
      try {
        final res = await _dioClient.client.get<List<dynamic>>(
          ApiEndpoints.knowledgeSearch,
          queryParameters: {
            'q': query.trim(),
            'lang': ?languageCode,
          },
        );
        return (res.data ?? const [])
            .map((e) => KnowledgeArticleModel.fromApiJson(Map<String, dynamic>.from(e as Map)))
            .toList();
      } catch (_) {}
    }
    return _knowledgeDb.searchCachedArticles(
      query: query,
      languageCode: languageCode,
    );
  }

  Future<List<KnowledgePackModel>> listPacks() async {
    if (!await _connectivity.isOnline()) return const [];
    try {
      final res = await _dioClient.client.get<List<dynamic>>(ApiEndpoints.knowledgePacks);
      return (res.data ?? const [])
          .map((e) => KnowledgePackModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList();
    } catch (_) {
      return const [];
    }
  }

  /// Offline Pack ဒေါင်းလုဒ်ဆွဲ၍ SQLite + FTS5 တွင် သိမ်းဆည်းခြင်း (TC-012)
  Future<int> downloadPack(String packId) async {
    try {
      final res = await _dioClient.client.get<Map<String, dynamic>>(
        ApiEndpoints.knowledgePackDownload(packId),
      );
      final data = res.data!;
      final pack = KnowledgePackModel.fromJson(
        Map<String, dynamic>.from(data['pack'] as Map),
      );
      final articles = ((data['articles'] as List?) ?? const [])
          .map((e) => KnowledgeArticleModel.fromApiJson(Map<String, dynamic>.from(e as Map)))
          .toList();
      await _knowledgeDb.cacheArticles(articles, pack: pack);
      return articles.length;
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }

  /// ဆောင်းပါးတစ်ပုဒ်ချင်း Offline Save လုပ်ခြင်း (FR-KH-027)
  Future<void> saveArticleOffline(KnowledgeArticleModel article) async {
    await _knowledgeDb.cacheArticles([article]);
  }

  /// Monotonic `knowledge_change_seq` Delta & Withdrawal Sync (FR-KH-029, TC-013)
  Future<int> syncKnowledgeDelta() async {
    if (!await _connectivity.isOnline()) return 0;
    var cursor = await _knowledgeDb.getKnowledgeSyncCursor();
    var processed = 0;

    while (true) {
      final res = await _dioClient.client.get<Map<String, dynamic>>(
        ApiEndpoints.knowledgeSync,
        queryParameters: {'cursor': cursor, 'limit': 100},
      );
      final data = res.data!;
      final events = (data['events'] as List?) ?? const [];
      for (final rawEv in events) {
        final ev = Map<String, dynamic>.from(rawEv as Map);
        final evType = ev['event_type'] as String;
        final artId = ev['article_id'] as String;
        final verId = ev['version_id'] as String;
        if (evType == 'WITHDRAWN' || evType == 'EXPIRED') {
          await _knowledgeDb.markArticleWithdrawn(artId, versionId: verId);
        } else if (ev['article_detail'] is Map) {
          final art = KnowledgeArticleModel.fromApiJson(
            Map<String, dynamic>.from(ev['article_detail'] as Map),
          );
          await _knowledgeDb.cacheArticles([art]);
        }
        processed++;
      }
      cursor = (data['next_cursor'] as int?) ?? cursor;
      await _knowledgeDb.setKnowledgeSyncCursor(cursor);
      if (data['has_more'] != true) break;
    }
    return processed;
  }

  Future<void> toggleBookmark(String articleId, bool bookmarked) async {
    await _knowledgeDb.toggleBookmark(articleId, bookmarked);
    if (await _connectivity.isOnline()) {
      try {
        if (bookmarked) {
          await _dioClient.client.post<void>(
            ApiEndpoints.knowledgeBookmarks,
            data: {'article_id': articleId},
          );
        } else {
          await _dioClient.client.delete<void>(
            ApiEndpoints.knowledgeBookmarkById(articleId),
          );
        }
      } catch (_) {}
    }
  }

  Future<void> recordRead(String articleId) async {
    await _knowledgeDb.recordReadingHistory(articleId);
    if (await _connectivity.isOnline()) {
      try {
        await _dioClient.client.put<void>(
          ApiEndpoints.knowledgeReadingHistory,
          data: {'article_id': articleId},
        );
      } catch (_) {}
    }
  }

  Future<void> submitFeedback({
    required String versionId,
    required String languageCode,
    required String message,
  }) async {
    try {
      await _dioClient.client.post<void>(
        ApiEndpoints.knowledgeFeedback,
        data: {
          'version_id': versionId,
          'language_code': languageCode,
          'message': message,
        },
      );
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }
}
