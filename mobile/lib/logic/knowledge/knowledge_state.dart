import 'package:equatable/equatable.dart';

import '../../models/knowledge_model.dart';

/// Medical Knowledge Hub States။
sealed class KnowledgeState extends Equatable {
  const KnowledgeState();
  @override
  List<Object?> get props => [];
}

class KnowledgeInitial extends KnowledgeState {
  const KnowledgeInitial();
}

class KnowledgeLoading extends KnowledgeState {
  const KnowledgeLoading();
}

class KnowledgeLoaded extends KnowledgeState {
  const KnowledgeLoaded({
    required this.categories,
    required this.articles,
    this.packs = const [],
    this.noticeMessage,
  });

  final List<KnowledgeCategoryModel> categories;
  final List<KnowledgeArticleModel> articles;
  final List<KnowledgePackModel> packs;
  final String? noticeMessage;

  @override
  List<Object?> get props => [categories, articles, packs, noticeMessage];
}

class KnowledgeError extends KnowledgeState {
  const KnowledgeError(this.message);
  final String message;
  @override
  List<Object?> get props => [message];
}
