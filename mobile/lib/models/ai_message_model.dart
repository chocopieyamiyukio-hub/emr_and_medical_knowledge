import 'package:equatable/equatable.dart';

/// AI Assistant ကိုးကားချက် Citation Model (FR-AI-003)။
class AiCitationModel extends Equatable {
  const AiCitationModel({
    required this.chunkId,
    required this.articleId,
    required this.versionId,
    required this.versionNumber,
    required this.languageCode,
    required this.title,
    required this.sourceOrganization,
    this.sourceUrl,
    this.lastReviewedAt,
    required this.rrfScore,
  });

  final String chunkId;
  final String articleId;
  final String versionId;
  final int versionNumber;
  final String languageCode;
  final String title;
  final String sourceOrganization;
  final String? sourceUrl;
  final String? lastReviewedAt;
  final double rrfScore;

  factory AiCitationModel.fromJson(Map<String, dynamic> json) {
    return AiCitationModel(
      chunkId: (json['chunk_id'] as String?) ?? '',
      articleId: (json['article_id'] as String?) ?? '',
      versionId: (json['version_id'] as String?) ?? '',
      versionNumber: (json['version_number'] as int?) ?? 1,
      languageCode: (json['language_code'] as String?) ?? 'en',
      title: (json['title'] as String?) ?? '',
      sourceOrganization: (json['source_organization'] as String?) ?? '',
      sourceUrl: json['source_url'] as String?,
      lastReviewedAt: json['last_reviewed_at'] as String?,
      rrfScore: double.tryParse(json['rrf_score'].toString()) ?? 0.0,
    );
  }

  @override
  List<Object?> get props => [chunkId, articleId, versionNumber, title, rrfScore];
}

/// AI Assistant Message, Safety State နှင့် Abstention/Red-Flag Model (FR-AI-001..014)။
class AiMessageModel extends Equatable {
  const AiMessageModel({
    required this.id,
    this.conversationId,
    required this.role,
    required this.content,
    this.abstained = false,
    this.safetyState = 'SAFE_GROUNDED',
    this.disclaimer,
    this.emergencyAlert,
    this.fallbackSearchSuggested = false,
    this.citations = const [],
    required this.createdAt,
  });

  final String id;
  final String? conversationId;
  final String role; // user | assistant
  final String content;
  final bool abstained;
  final String safetyState;
  final String? disclaimer;
  final String? emergencyAlert;
  final bool fallbackSearchSuggested;
  final List<AiCitationModel> citations;
  final DateTime createdAt;

  factory AiMessageModel.fromAskResponse(Map<String, dynamic> json) {
    return AiMessageModel(
      id: (json['message_id'] as String?) ?? '',
      conversationId: json['conversation_id'] as String?,
      role: 'assistant',
      content: (json['answer'] as String?) ?? '',
      abstained: (json['abstained'] as bool?) ?? false,
      safetyState: (json['safety_state'] as String?) ?? 'SAFE_GROUNDED',
      disclaimer: json['disclaimer'] as String?,
      emergencyAlert: json['emergency_alert'] as String?,
      fallbackSearchSuggested: (json['fallback_search_suggested'] as bool?) ?? false,
      citations: ((json['citations'] as List?) ?? const [])
          .map((e) => AiCitationModel.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
      createdAt: DateTime.now().toUtc(),
    );
  }

  @override
  List<Object?> get props => [id, role, content, abstained, safetyState, emergencyAlert, citations];
}
