import 'package:flutter/material.dart';

import '../../constants/app_colors.dart';
import '../../constants/app_strings.dart';

/// Patient Header, Encounter နှင့် Prescription Screen များတွင် ပြသမည့် Allergy Banner (FR-EMR-008, NFR-USE-006)။
class AllergyBanner extends StatelessWidget {
  const AllergyBanner({
    super.key,
    required this.allergies,
    required this.lang,
  });

  final List<String> allergies;
  final String lang;

  @override
  Widget build(BuildContext context) {
    if (allergies.isEmpty) return const SizedBox.shrink();
    return Container(
      width: double.infinity,
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppColors.dangerBg,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: AppColors.dangerRed, width: 1.5),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.warning_amber_rounded, color: AppColors.dangerRed),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '${AppStrings.t(lang, 'allergy_banner_title')}: ${allergies.join(', ')}',
                  style: const TextStyle(
                    color: AppColors.dangerRed,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  AppStrings.t(lang, 'allergy_disclaimer'),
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
