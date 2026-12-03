import 'package:flutter/material.dart';

import '../../constants/app_colors.dart';

/// Red-Flag Emergency Escalation နှင့် Tele-Health Urgent-Care Notice Banner (Text + Icon per NFR-USE-006)။
class EmergencyBanner extends StatelessWidget {
  const EmergencyBanner({
    super.key,
    required this.title,
    required this.message,
  });

  final String title;
  final String message;

  @override
  Widget build(BuildContext context) {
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
          const Icon(Icons.emergency_outlined, color: AppColors.dangerRed, size: 24),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    color: AppColors.dangerRed,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 4),
                Text(message, style: const TextStyle(color: AppColors.neutralSlate)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
