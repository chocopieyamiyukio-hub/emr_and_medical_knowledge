import 'package:equatable/equatable.dart';

import '../../models/knowledge_model.dart';

/// Medical Knowledge Hub BLoC Events (Categories, Search, Packs, Bookmarks, Sync)။
sealed class KnowledgeEvent extends Equatable {
  const KnowledgeEvent();
  @override
  List<Object?> get props => [];
}

class KnowledgeHubLoaded extends KnowledgeEvent {
  const KnowledgeHubLoaded({this.categorySlug, this.languageCode});
  final String? categorySlug;
  final String? languageCode;
  @override
  List<Object?> get props => [categorySlug, languageCode];
}

class KnowledgeSearched extends KnowledgeEvent {
  const KnowledgeSearched({required this.query, this.languageCode});
  final String query;
  final String? languageCode;
  @override
  List<Object?> get props => [query, languageCode];
}

class KnowledgePackDownloaded extends KnowledgeEvent {
  const KnowledgePackDownloaded(this.packId);
  final String packId;
  @override
  List<Object?> get props => [packId];
}

class KnowledgeArticleSavedOffline extends KnowledgeEvent {
  const KnowledgeArticleSavedOffline(this.article);
  final KnowledgeArticleModel article;
  @override
  List<Object?> get props => [article];
}

class KnowledgeBookmarkToggled extends KnowledgeEvent {
  const KnowledgeBookmarkToggled(this.articleId, this.bookmarked);
  final String articleId;
  final bool bookmarked;
  @override
  List<Object?> get props => [articleId, bookmarked];
}

class KnowledgeDeltaSynced extends KnowledgeEvent {
  const KnowledgeDeltaSynced();
}
