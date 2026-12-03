import 'package:equatable/equatable.dart';

/// AI Health Information Assistant Events (FR-AI-001..014)။
sealed class AiChatEvent extends Equatable {
  const AiChatEvent();
  @override
  List<Object?> get props => [];
}

class AiQuestionAsked extends AiChatEvent {
  const AiQuestionAsked({required this.question, this.languageCode});
  final String question;
  final String? languageCode;
  @override
  List<Object?> get props => [question, languageCode];
}

class AiConversationCleared extends AiChatEvent {
  const AiConversationCleared();
}
