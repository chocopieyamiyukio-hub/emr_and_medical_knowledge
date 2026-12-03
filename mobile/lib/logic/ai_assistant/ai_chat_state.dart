import 'package:equatable/equatable.dart';

import '../../models/ai_message_model.dart';

/// AI Assistant Chat States (Grounded Citations, Red-Flag Banner & Offline Fallback)။
class AiChatState extends Equatable {
  const AiChatState({
    this.messages = const [],
    this.conversationId,
    this.isLoading = false,
    this.offlineFallbackTriggered = false,
    this.errorMessage,
  });

  final List<AiMessageModel> messages;
  final String? conversationId;
  final bool isLoading;
  final bool offlineFallbackTriggered;
  final String? errorMessage;

  AiChatState copyWith({
    List<AiMessageModel>? messages,
    String? conversationId,
    bool? isLoading,
    bool? offlineFallbackTriggered,
    String? errorMessage,
  }) {
    return AiChatState(
      messages: messages ?? this.messages,
      conversationId: conversationId ?? this.conversationId,
      isLoading: isLoading ?? this.isLoading,
      offlineFallbackTriggered:
          offlineFallbackTriggered ?? this.offlineFallbackTriggered,
      errorMessage: errorMessage,
    );
  }

  @override
  List<Object?> get props => [
        messages,
        conversationId,
        isLoading,
        offlineFallbackTriggered,
        errorMessage,
      ];
}
