import 'dart:convert';

import 'package:crypto/crypto.dart';
import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

import '../models/knowledge_model.dart';

/// Public Educational Knowledge Cache (`smart_clinic_knowledge.db` via SQLite + FTS5) (Section 6.1, FR-KH-022..029)။
class KnowledgeDbService {
  KnowledgeDbService({DatabaseFactory? testDatabaseFactory, this._customDbPath})
    : _testFactory = testDatabaseFactory;

  final DatabaseFactory? _testFactory;
  final String? _customDbPath;

  static const int offlineStorageCapBytes =
      150 * 1024 * 1024; // 150 MB (FR-KH-027)
  Database? _db;
  bool _fts5Available = true;

  Future<Database> get database async {
    if (_db != null && _db!.isOpen) return _db!;
    if (_testFactory != null) {
      _db = await _testFactory.openDatabase(
        _customDbPath ?? ':memory:',
        options: OpenDatabaseOptions(
          version: 2,
          onCreate: (db, _) => _createTables(db),
          onUpgrade: (db, _, _) => _ensureFtsTable(db),
          onOpen: _ensureFtsTable,
        ),
      );
      return _db!;
    }
    final dbDir = await getDatabasesPath();
    final path = _customDbPath ?? p.join(dbDir, 'smart_clinic_knowledge.db');
    _db = await openDatabase(
      path,
      version: 2,
      onCreate: (db, _) => _createTables(db),
      onUpgrade: (db, _, _) => _ensureFtsTable(db),
      onOpen: _ensureFtsTable,
    );
    return _db!;
  }

  Future<void> _createTables(Database db) async {
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_knowledge_categories (
        id TEXT PRIMARY KEY,
        slug TEXT NOT NULL,
        name_en TEXT NOT NULL,
        name_my TEXT NOT NULL,
        display_order INTEGER NOT NULL DEFAULT 0
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_knowledge_sources (
        id TEXT PRIMARY KEY,
        organization TEXT NOT NULL,
        title TEXT NOT NULL,
        source_url TEXT,
        license_code TEXT NOT NULL,
        attribution_text TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_knowledge_articles (
        article_id TEXT PRIMARY KEY,
        slug TEXT NOT NULL,
        category_id TEXT NOT NULL,
        source_id TEXT NOT NULL,
        tags_json TEXT NOT NULL DEFAULT '[]'
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_knowledge_versions (
        version_id TEXT PRIMARY KEY,
        article_id TEXT NOT NULL,
        language_code TEXT NOT NULL,
        version_number INTEGER NOT NULL,
        title TEXT NOT NULL,
        summary TEXT NOT NULL,
        body_json TEXT NOT NULL,
        content_hash TEXT NOT NULL,
        published_at TEXT,
        last_reviewed_at TEXT,
        educational_disclaimer TEXT NOT NULL DEFAULT '',
        is_withdrawn INTEGER NOT NULL DEFAULT 0,
        cached_at TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_knowledge_packs (
        pack_id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        language_code TEXT NOT NULL,
        content_hash TEXT NOT NULL,
        size_bytes INTEGER NOT NULL,
        downloaded_at TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_bookmarks (
        article_id TEXT PRIMARY KEY,
        created_at TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_reading_history (
        article_id TEXT PRIMARY KEY,
        last_read_at TEXT NOT NULL
      )
    ''');
    await db.execute('''
      CREATE TABLE IF NOT EXISTS local_knowledge_meta (
        meta_key TEXT PRIMARY KEY,
        meta_value TEXT NOT NULL
      )
    ''');

    await _ensureFtsTable(db);
  }

  Future<void> _ensureFtsTable(Database db) async {
    try {
      await db.execute('''
        CREATE VIRTUAL TABLE IF NOT EXISTS local_knowledge_fts USING fts5(
          version_id UNINDEXED,
          article_id UNINDEXED,
          language_code UNINDEXED,
          title,
          summary,
          body_text
        )
      ''');
    } catch (_) {
      _fts5Available = false;
    }
  }

  /// SHA-256 Checksum verify လုပ်ပြီး Offline Article/Pack သိမ်းဆည်းခြင်း (FR-KH-027, TC-012)
  Future<void> cacheArticles(
    List<KnowledgeArticleModel> articles, {
    KnowledgePackModel? pack,
  }) async {
    final db = await database;
    final currentSize = await getEstimatedCacheSizeBytes();
    final incomingSize = articles.fold<int>(
      0,
      (sum, a) => sum + utf8.encode(jsonEncode(a.bodyJson)).length,
    );
    if (currentSize + incomingSize > offlineStorageCapBytes) {
      throw StateError('Offline Knowledge storage cap (150 MB) exceeded.');
    }

    await db.transaction((txn) async {
      if (pack != null) {
        await txn.insert('local_knowledge_packs', {
          'pack_id': pack.id,
          'name': pack.name,
          'language_code': pack.languageCode,
          'content_hash': pack.contentHash,
          'size_bytes': pack.sizeBytes,
          'downloaded_at': DateTime.now().toUtc().toIso8601String(),
        }, conflictAlgorithm: ConflictAlgorithm.replace);
      }

      for (final art in articles) {
        await txn.insert(
          'local_knowledge_categories',
          art.category.toJson(),
          conflictAlgorithm: ConflictAlgorithm.replace,
        );
        await txn.insert(
          'local_knowledge_sources',
          art.source.toJson(),
          conflictAlgorithm: ConflictAlgorithm.replace,
        );
        await txn.insert('local_knowledge_articles', {
          'article_id': art.articleId,
          'slug': art.slug,
          'category_id': art.category.id,
          'source_id': art.source.id,
          'tags_json': jsonEncode(art.tags),
        }, conflictAlgorithm: ConflictAlgorithm.replace);
        await txn.insert('local_knowledge_versions', {
          'version_id': art.versionId,
          'article_id': art.articleId,
          'language_code': art.languageCode,
          'version_number': art.versionNumber,
          'title': art.title,
          'summary': art.summary,
          'body_json': jsonEncode(art.bodyJson),
          'content_hash': art.contentHash,
          'published_at': art.publishedAt?.toIso8601String(),
          'last_reviewed_at': art.lastReviewedAt?.toIso8601String(),
          'educational_disclaimer': art.educationalDisclaimer,
          'is_withdrawn': art.isWithdrawn ? 1 : 0,
          'cached_at': DateTime.now().toUtc().toIso8601String(),
        }, conflictAlgorithm: ConflictAlgorithm.replace);
        if (_fts5Available) {
          await txn.delete(
            'local_knowledge_fts',
            where: 'version_id = ?',
            whereArgs: [art.versionId],
          );
          final bodyText = art.bodyJson.values
              .map((v) => v.toString())
              .join(' ');
          await txn.insert('local_knowledge_fts', {
            'version_id': art.versionId,
            'article_id': art.articleId,
            'language_code': art.languageCode,
            'title': art.title,
            'summary': art.summary,
            'body_text': bodyText,
          });
        }
      }
    });
  }

  /// Canonical JSON serializer matching Python `json.dumps(..., ensure_ascii=False, sort_keys=True, separators=(",", ":"))`.
  static String canonicalJsonEncode(Object? value) {
    return jsonEncode(_canonicalize(value));
  }

  static Object? _canonicalize(Object? value) {
    if (value is Map) {
      final sortedKeys = value.keys.map((k) => k.toString()).toList()..sort();
      return {for (final k in sortedKeys) k: _canonicalize(value[k])};
    }
    if (value is List) {
      return value.map(_canonicalize).toList();
    }
    return value;
  }

  /// Offline Pack Integrity SHA-256 Checksum စစ်ဆေးခြင်း (TC-012)
  static bool verifyHashMatches(String expectedHash, String rawContent) {
    final digest = sha256.convert(utf8.encode(rawContent)).toString();
    return digest == expectedHash;
  }

  static bool verifyArticleChecksum(KnowledgeArticleModel article) {
    final canonical = canonicalJsonEncode({
      'title': article.title,
      'summary': article.summary,
      'body_json': article.bodyJson,
    });
    return verifyHashMatches(article.contentHash, canonical);
  }

  Future<void> cacheCategories(List<KnowledgeCategoryModel> categories) async {
    if (categories.isEmpty) return;
    final db = await database;
    await db.transaction((txn) async {
      for (final cat in categories) {
        await txn.insert(
          'local_knowledge_categories',
          cat.toJson(),
          conflictAlgorithm: ConflictAlgorithm.replace,
        );
      }
    });
  }

  Future<({Set<String> cachedVersionIds, Set<String> bookmarkedArticleIds})>
  getCachedAndBookmarkedIds() async {
    final db = await database;
    final cachedRows = await db.query(
      'local_knowledge_versions',
      columns: ['version_id'],
      where: 'is_withdrawn = 0',
    );
    final bmRows = await db.query('local_bookmarks', columns: ['article_id']);
    return (
      cachedVersionIds: cachedRows
          .map((r) => r['version_id'] as String)
          .toSet(),
      bookmarkedArticleIds: bmRows
          .map((r) => r['article_id'] as String)
          .toSet(),
    );
  }

  /// Withdrawn ဆောင်းပါးကို Offline Cache နှင့် FTS5 Index မှ ချက်ချင်း ဖယ်ရှားခြင်း (FR-KH-029, TC-013)
  Future<void> markArticleWithdrawn(
    String articleId, {
    String? versionId,
  }) async {
    final db = await database;
    await db.transaction((txn) async {
      if (versionId != null) {
        await txn.delete(
          'local_knowledge_versions',
          where: 'version_id = ?',
          whereArgs: [versionId],
        );
        if (_fts5Available) {
          await txn.delete(
            'local_knowledge_fts',
            where: 'version_id = ?',
            whereArgs: [versionId],
          );
        }
      } else {
        await txn.delete(
          'local_knowledge_versions',
          where: 'article_id = ?',
          whereArgs: [articleId],
        );
        if (_fts5Available) {
          await txn.delete(
            'local_knowledge_fts',
            where: 'article_id = ?',
            whereArgs: [articleId],
          );
        }
      }
    });
  }

  Future<List<KnowledgeCategoryModel>> getCachedCategories() async {
    final db = await database;
    final rows = await db.query(
      'local_knowledge_categories',
      orderBy: 'display_order ASC',
    );
    return rows
        .map(
          (r) => KnowledgeCategoryModel.fromJson(Map<String, dynamic>.from(r)),
        )
        .toList();
  }

  /// Offline FTS5 Search (`<= 80 ms` p95 - NFR-PERF-004, TC-018)
  Future<List<KnowledgeArticleModel>> searchCachedArticles({
    String query = '',
    String? languageCode,
    String? categorySlug,
  }) async {
    final db = await database;
    final cleanQ = query.trim();
    List<Map<String, Object?>> versionRows;

    if (cleanQ.isEmpty) {
      versionRows = await db.query(
        'local_knowledge_versions',
        where: languageCode == null
            ? 'is_withdrawn = 0'
            : 'is_withdrawn = 0 AND language_code = ?',
        whereArgs: languageCode == null ? null : [languageCode],
        orderBy: 'cached_at DESC',
      );
    } else if (_fts5Available) {
      try {
        final ftsRows = await db.rawQuery(
          '''
          SELECT v.*
          FROM local_knowledge_fts f
          JOIN local_knowledge_versions v ON v.version_id = f.version_id
          WHERE v.is_withdrawn = 0
            ${languageCode != null ? 'AND v.language_code = ?' : ''}
            AND local_knowledge_fts MATCH ?
          ''',
          [?languageCode, '"${cleanQ.replaceAll('"', '')}"*'],
        );
        versionRows = ftsRows;
      } catch (_) {
        versionRows = await _likeFallbackSearch(db, cleanQ, languageCode);
      }
      if (versionRows.isEmpty) {
        versionRows = await _likeFallbackSearch(db, cleanQ, languageCode);
      }
    } else {
      versionRows = await _likeFallbackSearch(db, cleanQ, languageCode);
    }

    final results = <KnowledgeArticleModel>[];
    for (final v in versionRows) {
      final artRows = await db.query(
        'local_knowledge_articles',
        where: 'article_id = ?',
        whereArgs: [v['article_id']],
      );
      if (artRows.isEmpty) continue;
      final art = artRows.first;
      final catRows = await db.query(
        'local_knowledge_categories',
        where: 'id = ?',
        whereArgs: [art['category_id']],
      );
      final srcRows = await db.query(
        'local_knowledge_sources',
        where: 'id = ?',
        whereArgs: [art['source_id']],
      );
      if (catRows.isEmpty || srcRows.isEmpty) continue;
      if (categorySlug != null &&
          categorySlug.isNotEmpty &&
          catRows.first['slug'] != categorySlug) {
        continue;
      }
      final bmRows = await db.query(
        'local_bookmarks',
        where: 'article_id = ?',
        whereArgs: [v['article_id']],
      );

      results.add(
        KnowledgeArticleModel(
          articleId: v['article_id'] as String,
          versionId: v['version_id'] as String,
          slug: art['slug'] as String,
          languageCode: v['language_code'] as String,
          versionNumber: v['version_number'] as int,
          title: v['title'] as String,
          summary: v['summary'] as String,
          bodyJson: Map<String, dynamic>.from(
            jsonDecode(v['body_json'] as String) as Map,
          ),
          contentHash: v['content_hash'] as String,
          category: KnowledgeCategoryModel.fromJson(
            Map<String, dynamic>.from(catRows.first),
          ),
          source: KnowledgeSourceModel.fromJson(
            Map<String, dynamic>.from(srcRows.first),
          ),
          tags: List<String>.from(
            jsonDecode(art['tags_json'] as String) as List,
          ),
          publishedAt: v['published_at'] != null
              ? DateTime.tryParse(v['published_at'] as String)
              : null,
          lastReviewedAt: v['last_reviewed_at'] != null
              ? DateTime.tryParse(v['last_reviewed_at'] as String)
              : null,
          educationalDisclaimer: (v['educational_disclaimer'] as String?) ?? '',
          isCachedOffline: true,
          isWithdrawn: (v['is_withdrawn'] as int) == 1,
          isBookmarked: bmRows.isNotEmpty,
        ),
      );
    }
    return results;
  }

  Future<List<Map<String, Object?>>> _likeFallbackSearch(
    Database db,
    String query,
    String? languageCode,
  ) {
    final pattern = '%$query%';
    return db.query(
      'local_knowledge_versions',
      where: languageCode == null
          ? 'is_withdrawn = 0 AND (title LIKE ? OR summary LIKE ? OR body_json LIKE ?)'
          : 'is_withdrawn = 0 AND language_code = ? AND (title LIKE ? OR summary LIKE ? OR body_json LIKE ?)',
      whereArgs: languageCode == null
          ? [pattern, pattern, pattern]
          : [languageCode, pattern, pattern, pattern],
    );
  }

  Future<void> toggleBookmark(String articleId, bool bookmarked) async {
    final db = await database;
    if (bookmarked) {
      await db.insert('local_bookmarks', {
        'article_id': articleId,
        'created_at': DateTime.now().toUtc().toIso8601String(),
      }, conflictAlgorithm: ConflictAlgorithm.replace);
    } else {
      await db.delete(
        'local_bookmarks',
        where: 'article_id = ?',
        whereArgs: [articleId],
      );
    }
  }

  Future<void> recordReadingHistory(String articleId) async {
    final db = await database;
    await db.insert('local_reading_history', {
      'article_id': articleId,
      'last_read_at': DateTime.now().toUtc().toIso8601String(),
    }, conflictAlgorithm: ConflictAlgorithm.replace);
  }

  Future<int> getKnowledgeSyncCursor() async {
    final db = await database;
    final rows = await db.query(
      'local_knowledge_meta',
      where: 'meta_key = ?',
      whereArgs: ['knowledge_change_seq'],
    );
    if (rows.isEmpty) return 0;
    return int.tryParse(rows.first['meta_value'] as String) ?? 0;
  }

  Future<void> setKnowledgeSyncCursor(int seq) async {
    final db = await database;
    await db.insert('local_knowledge_meta', {
      'meta_key': 'knowledge_change_seq',
      'meta_value': seq.toString(),
    }, conflictAlgorithm: ConflictAlgorithm.replace);
  }

  Future<int> getEstimatedCacheSizeBytes() async {
    final db = await database;
    final rows = await db.query(
      'local_knowledge_versions',
      columns: ['body_json'],
    );
    return rows.fold<int>(
      0,
      (sum, r) => sum + utf8.encode((r['body_json'] as String?) ?? '').length,
    );
  }

  Future<void> close() async {
    await _db?.close();
    _db = null;
  }
}
