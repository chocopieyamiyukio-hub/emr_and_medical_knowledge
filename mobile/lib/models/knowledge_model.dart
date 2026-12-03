import 'package:equatable/equatable.dart';

/// ကျန်းမာရေးပညာပေး ကဏ္ဍ Model (FR-KH-001..008)။
class KnowledgeCategoryModel extends Equatable {
  const KnowledgeCategoryModel({
    required this.id,
    required this.slug,
    required this.nameEn,
    required this.nameMy,
    this.displayOrder = 0,
  });

  final String id;
  final String slug;
  final String nameEn;
  final String nameMy;
  final int displayOrder;

  String localizedName(String lang) => lang == 'my' ? nameMy : nameEn;

  factory KnowledgeCategoryModel.fromJson(Map<String, dynamic> json) {
    return KnowledgeCategoryModel(
      id: json['id'] as String,
      slug: (json['slug'] as String?) ?? '',
      nameEn: (json['name_en'] as String?) ?? '',
      nameMy: (json['name_my'] as String?) ?? '',
      displayOrder: (json['display_order'] as int?) ?? 0,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'slug': slug,
        'name_en': nameEn,
        'name_my': nameMy,
        'display_order': displayOrder,
      };

  @override
  List<Object?> get props => [id, slug, nameEn, nameMy, displayOrder];
}

/// Source Organization နှင့် License Attribution Model (FR-KH-012, 023)။
class KnowledgeSourceModel extends Equatable {
  const KnowledgeSourceModel({
    required this.id,
    required this.organization,
    required this.title,
    this.sourceUrl,
    required this.licenseCode,
    required this.attributionText,
  });

  final String id;
  final String organization;
  final String title;
  final String? sourceUrl;
  final String licenseCode;
  final String attributionText;

  factory KnowledgeSourceModel.fromJson(Map<String, dynamic> json) {
    return KnowledgeSourceModel(
      id: (json['id'] as String?) ?? '',
      organization: (json['organization'] as String?) ?? '',
      title: (json['title'] as String?) ?? '',
      sourceUrl: json['source_url'] as String?,
      licenseCode: (json['license_code'] as String?) ?? '',
      attributionText: (json['attribution_text'] as String?) ?? '',
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'organization': organization,
        'title': title,
        'source_url': sourceUrl,
        'license_code': licenseCode,
        'attribution_text': attributionText,
      };

  @override
  List<Object?> get props => [id, organization, title, sourceUrl, licenseCode];
}

/// Bilingual Structured Knowledge Article Model (`body_json`, `content_hash`, Offline status)။
class KnowledgeArticleModel extends Equatable {
  const KnowledgeArticleModel({
    required this.articleId,
    required this.versionId,
    required this.slug,
    required this.languageCode,
    required this.versionNumber,
    required this.title,
    required this.summary,
    required this.bodyJson,
    required this.contentHash,
    required this.category,
    required this.source,
    this.tags = const [],
    this.publishedAt,
    this.lastReviewedAt,
    this.educationalDisclaimer = '',
    this.isCachedOffline = false,
    this.isWithdrawn = false,
    this.isBookmarked = false,
  });

  final String articleId;
  final String versionId;
  final String slug;
  final String languageCode;
  final int versionNumber;
  final String title;
  final String summary;
  final Map<String, dynamic> bodyJson;
  final String contentHash;
  final KnowledgeCategoryModel category;
  final KnowledgeSourceModel source;
  final List<String> tags;
  final DateTime? publishedAt;
  final DateTime? lastReviewedAt;
  final String educationalDisclaimer;
  final bool isCachedOffline;
  final bool isWithdrawn;
  final bool isBookmarked;

  factory KnowledgeArticleModel.fromApiJson(Map<String, dynamic> json) {
    final ver = Map<String, dynamic>.from(json['version'] as Map);
    final cat = KnowledgeCategoryModel.fromJson(
      Map<String, dynamic>.from(json['category'] as Map),
    );
    final src = KnowledgeSourceModel.fromJson(
      Map<String, dynamic>.from(json['source'] as Map),
    );
    return KnowledgeArticleModel(
      articleId: json['article_id'] as String,
      versionId: ver['id'] as String,
      slug: (json['slug'] as String?) ?? '',
      languageCode: (ver['language_code'] as String?) ?? 'en',
      versionNumber: (ver['version_number'] as int?) ?? 1,
      title: (ver['title'] as String?) ?? '',
      summary: (ver['summary'] as String?) ?? '',
      bodyJson: Map<String, dynamic>.from((ver['body_json'] as Map?) ?? const {}),
      contentHash: (ver['content_hash'] as String?) ?? '',
      category: cat,
      source: src,
      tags: List<String>.from((json['tags'] as List?) ?? const []),
      publishedAt: ver['published_at'] != null
          ? DateTime.tryParse(ver['published_at'] as String)
          : null,
      lastReviewedAt: ver['last_reviewed_at'] != null
          ? DateTime.tryParse(ver['last_reviewed_at'] as String)
          : null,
      educationalDisclaimer: (json['educational_disclaimer'] as String?) ?? '',
      isWithdrawn: ver['withdrawn_at'] != null || ver['status'] == 'WITHDRAWN',
    );
  }

  KnowledgeArticleModel copyWith({
    bool? isCachedOffline,
    bool? isWithdrawn,
    bool? isBookmarked,
  }) {
    return KnowledgeArticleModel(
      articleId: articleId,
      versionId: versionId,
      slug: slug,
      languageCode: languageCode,
      versionNumber: versionNumber,
      title: title,
      summary: summary,
      bodyJson: bodyJson,
      contentHash: contentHash,
      category: category,
      source: source,
      tags: tags,
      publishedAt: publishedAt,
      lastReviewedAt: lastReviewedAt,
      educationalDisclaimer: educationalDisclaimer,
      isCachedOffline: isCachedOffline ?? this.isCachedOffline,
      isWithdrawn: isWithdrawn ?? this.isWithdrawn,
      isBookmarked: isBookmarked ?? this.isBookmarked,
    );
  }

  @override
  List<Object?> get props => [
        articleId,
        versionId,
        languageCode,
        versionNumber,
        title,
        contentHash,
        isCachedOffline,
        isWithdrawn,
        isBookmarked,
      ];
}

/// Offline Pack Summary Model (FR-KH-027)။
class KnowledgePackModel extends Equatable {
  const KnowledgePackModel({
    required this.id,
    required this.name,
    this.description,
    required this.languageCode,
    required this.contentHash,
    required this.sizeBytes,
    required this.versionTag,
  });

  final String id;
  final String name;
  final String? description;
  final String languageCode;
  final String contentHash;
  final int sizeBytes;
  final String versionTag;

  factory KnowledgePackModel.fromJson(Map<String, dynamic> json) {
    return KnowledgePackModel(
      id: json['id'] as String,
      name: (json['name'] as String?) ?? '',
      description: json['description'] as String?,
      languageCode: (json['language_code'] as String?) ?? 'en',
      contentHash: (json['content_hash'] as String?) ?? '',
      sizeBytes: (json['size_bytes'] as int?) ?? 0,
      versionTag: (json['version_tag'] as String?) ?? '1.0.0',
    );
  }

  @override
  List<Object?> get props => [id, name, languageCode, contentHash, sizeBytes, versionTag];
}
