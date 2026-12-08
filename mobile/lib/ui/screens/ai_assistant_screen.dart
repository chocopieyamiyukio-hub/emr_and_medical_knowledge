import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';
import '../../constants/app_theme.dart';
import '../../logic/ai_assistant/ai_chat_bloc.dart';
import '../../logic/ai_assistant/ai_chat_event.dart';
import '../../logic/ai_assistant/ai_chat_state.dart';
import '../widgets/citation_card.dart';
import '../widgets/emergency_banner.dart';

/// Safety-Gated RAG AI Health Information Assistant Screen (Red-Flag Escalation, Citations, Offline Fallback) (FR-AI)။
class AiAssistantScreen extends StatefulWidget {
  const AiAssistantScreen({
    super.key,
    required this.lang,
    required this.onJumpToKnowledgeHub,
  });

  final String lang;
  final VoidCallback onJumpToKnowledgeHub;

  @override
  State<AiAssistantScreen> createState() => _AiAssistantScreenState();
}

class _AiAssistantScreenState extends State<AiAssistantScreen> {
  final _promptCtrl = TextEditingController();

  @override
  void dispose() {
    _promptCtrl.dispose();
    super.dispose();
  }

  void _send() {
    final text = _promptCtrl.text.trim();
    if (text.length < 2) return;
    _promptCtrl.clear();
    context.read<AiChatBloc>().add(
          AiQuestionAsked(question: text, languageCode: widget.lang),
        );
  }

  @override
  Widget build(BuildContext context) {
    return Theme(
      data: AppTheme.knowledgeTheme,
      child: Container(
        color: AppColors.knowledgeBackground,
        child: Column(
          children: [
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(10),
              color: Colors.white,
              child: Row(
                children: [
                  const Icon(Icons.health_and_safety, color: AppColors.knowledgePrimary),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      AppStrings.t(widget.lang, 'ai_disclaimer'),
                      style: const TextStyle(fontSize: 12, color: AppColors.neutralSlate),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: BlocBuilder<AiChatBloc, AiChatState>(
                builder: (context, state) {
                  return ListView(
                    padding: const EdgeInsets.all(12),
                    children: [
                      if (state.offlineFallbackTriggered)
                        Card(
                          color: AppColors.offlineBg,
                          child: Padding(
                            padding: const EdgeInsets.all(12),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  AppStrings.t(widget.lang, 'ai_offline_fallback'),
                                  style: const TextStyle(fontWeight: FontWeight.w600),
                                ),
                                const SizedBox(height: 8),
                                FilledButton.icon(
                                  onPressed: widget.onJumpToKnowledgeHub,
                                  icon: const Icon(Icons.menu_book),
                                  label: Text(AppStrings.t(widget.lang, 'knowledge_hub')),
                                ),
                              ],
                            ),
                          ),
                        ),
                      if (state.errorMessage != null && !state.offlineFallbackTriggered)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 8),
                          child: Text(
                            state.errorMessage!,
                            style: const TextStyle(color: AppColors.dangerRed),
                          ),
                        ),
                      ...state.messages.map((m) {
                        final isUser = m.role == 'user';
                        return Align(
                          alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
                          child: Container(
                            margin: const EdgeInsets.only(bottom: 10),
                            padding: const EdgeInsets.all(12),
                            constraints: const BoxConstraints(maxWidth: 560),
                            decoration: BoxDecoration(
                              color: isUser
                                  ? AppColors.knowledgePrimary
                                  : Colors.white,
                              borderRadius: BorderRadius.circular(12),
                              border: isUser
                                  ? null
                                  : Border.all(color: AppColors.knowledgeBorder),
                            ),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                if (m.emergencyAlert != null)
                                  EmergencyBanner(
                                    title: 'EMERGENCY RED-FLAG ESCALATION',
                                    message: m.emergencyAlert!,
                                  ),
                                Text(
                                  m.content,
                                  style: TextStyle(
                                    color: isUser ? Colors.white : AppColors.neutralSlate,
                                  ),
                                ),
                                if (!isUser && m.abstained && m.emergencyAlert == null)
                                  const Padding(
                                    padding: EdgeInsets.only(top: 6),
                                    child: Row(
                                      children: [
                                        Icon(Icons.info_outline, size: 16, color: AppColors.offlineAmber),
                                        SizedBox(width: 6),
                                        Text(
                                          'Abstained / Safety Gate',
                                          style: TextStyle(
                                            fontSize: 12,
                                            color: AppColors.offlineAmber,
                                            fontWeight: FontWeight.w600,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                ...m.citations.map((c) => CitationCard(citation: c, lang: widget.lang)),
                                if (!isUser && m.disclaimer != null)
                                  Padding(
                                    padding: const EdgeInsets.only(top: 8),
                                    child: Text(
                                      m.disclaimer!,
                                      style: const TextStyle(fontSize: 11, color: Colors.grey),
                                    ),
                                  ),
                              ],
                            ),
                          ),
                        );
                      }),
                      if (state.isLoading)
                        const Padding(
                          padding: EdgeInsets.all(12),
                          child: Center(child: CircularProgressIndicator()),
                        ),
                    ],
                  );
                },
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _promptCtrl,
                      decoration: InputDecoration(
                        hintText: widget.lang == 'my'
                            ? 'ကျန်းမာရေးပညာပေး မေးခွန်းမေးမြန်းရန်...'
                            : 'Ask a general health education question...',
                      ),
                      onSubmitted: (_) => _send(),
                    ),
                  ),
                  const SizedBox(width: 8),
                  FilledButton.icon(
                    onPressed: _send,
                    icon: const Icon(Icons.send),
                    label: const Text('Ask'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
