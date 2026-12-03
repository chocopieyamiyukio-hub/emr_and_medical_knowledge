import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:uuid/uuid.dart';

import '../../models/ai_message_model.dart';
import '../../repositories/ai_repository.dart';
import '../../services/dio_client_service.dart';
import 'ai_chat_event.dart';
import 'ai_chat_state.dart';

/// Safety-Gated Hybrid RAG AI Assistant BLoC။
class AiChatBloc extends Bloc<AiChatEvent, AiChatState> {
  AiChatBloc({required AiRepository aiRepository})
      : _repo = aiRepository,
        super(const AiChatState()) {
    on<AiQuestionAsked>(_onAsk);
    on<AiConversationCleared>(_onClear);
  }

  final AiRepository _repo;
  final Uuid _uuid = const Uuid();

  Future<void> _onAsk(
    AiQuestionAsked event,
    Emitter<AiChatState> emit,
  ) async {
    final userMsg = AiMessageModel(
      id: _uuid.v4(),
      conversationId: state.conversationId,
      role: 'user',
      content: event.question,
      createdAt: DateTime.now().toUtc(),
    );
    emit(state.copyWith(
      messages: [...state.messages, userMsg],
      isLoading: true,
      offlineFallbackTriggered: false,
      errorMessage: null,
    ));

    try {
      final reply = await _repo.askAssistant(
        question: event.question,
        conversationId: state.conversationId,
        languageCode: event.languageCode,
      );
      emit(state.copyWith(
        messages: [...state.messages, reply],
        conversationId: reply.conversationId ?? state.conversationId,
        isLoading: false,
      ));
    } on ApiException catch (e) {
      final isOfflineFallback = e.code == 'AI_OFFLINE_FALLBACK' || e.statusCode == 503;
      emit(state.copyWith(
        isLoading: false,
        offlineFallbackTriggered: isOfflineFallback,
        errorMessage: e.message,
      ));
    } catch (e) {
      emit(state.copyWith(isLoading: false, errorMessage: e.toString()));
    }
  }

  void _onClear(AiConversationCleared event, Emitter<AiChatState> emit) {
    emit(const AiChatState());
  }
}
