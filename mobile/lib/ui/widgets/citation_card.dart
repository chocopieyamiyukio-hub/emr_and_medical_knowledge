import 'package:flutter/material.dart';

import '../../constants/app_colors.dart';
import '../../models/ai_message_model.dart';

/// Verified AI Citation Card (Article Title, Source Organization) (FR-AI-003)။
class CitationCard extends StatelessWidget {
  const CitationCard({
    super.key,
    required this.citation,
    this.lang = 'en',
  });

  final AiCitationModel citation;
  final String lang;

  @override
  Widget build(BuildContext context) {
    final isMy = lang == 'my';
    final sourceLabel = isMy
        ? 'ရင်းမြစ် - ${citation.sourceOrganization}'
        : 'Source: ${citation.sourceOrganization}';

    return Container(
      margin: const EdgeInsets.only(top: 6),
      padding: const EdgeInsets.all(10),
      decoration: BoxDecoration(
        color: AppColors.knowledgeBackground,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: AppColors.knowledgeBorder),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.verified_outlined, size: 18, color: AppColors.knowledgePrimary),
          const SizedBox(width: 8),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  citation.title,
                  style: const TextStyle(
                    fontWeight: FontWeight.w600,
                    color: AppColors.knowledgePrimaryDark,
                    fontSize: 13,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  sourceLabel,
                  style: const TextStyle(fontSize: 12, color: AppColors.neutralSlate),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
