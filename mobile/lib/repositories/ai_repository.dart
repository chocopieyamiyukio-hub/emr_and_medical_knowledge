import 'package:dio/dio.dart';

import '../constants/api_endpoints.dart';
import '../models/ai_message_model.dart';
import '../services/connectivity_service.dart';
import '../services/dio_client_service.dart';

/// Safety-Gated RAG AI Assistant Repository (Offline Fallback ပါဝင်သည် - Section 2.4, FR-AI)။
class AiRepository {
  AiRepository({
    required this._dioClient,
    required this._connectivity,
  });

  final DioClientService _dioClient;
  final ConnectivityService _connectivity;

  Future<AiMessageModel> askAssistant({
    required String question,
    String? conversationId,
    String? languageCode,
  }) async {
    if (!await _connectivity.isOnline()) {
      throw ApiException(
        statusCode: 503,
        code: 'AI_OFFLINE_FALLBACK',
        message: 'အင်တာနက်မရှိသဖြင့် AI Assistant ကို အသုံးမပြုနိုင်ပါ။ Offline Knowledge Hub တွင် ရှာဖွေဖတ်ရှုနိုင်ပါသည်။',
      );
    }
    try {
      final res = await _dioClient.client.post<Map<String, dynamic>>(
        ApiEndpoints.aiAsk,
        data: {
          'question': question.trim(),
          'conversation_id': ?conversationId,
          'language_code': ?languageCode,
        },
      );
      return AiMessageModel.fromAskResponse(res.data!);
    } on DioException catch (e) {
      throw _dioClient.parseError(e);
    }
  }
}
