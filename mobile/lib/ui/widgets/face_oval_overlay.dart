import 'package:flutter/material.dart';

import '../../constants/app_colors.dart';

/// Translucent face oval guide overlay with bilingual liveness prompt banner.
class FaceOvalOverlay extends StatelessWidget {
  const FaceOvalOverlay({
    super.key,
    required this.instruction,
    required this.capturedCount,
    required this.targetCount,
  });

  final String instruction;
  final int capturedCount;
  final int targetCount;

  @override
  Widget build(BuildContext context) {
    return IgnorePointer(
      child: Stack(
        fit: StackFit.expand,
        children: [
          Center(
            child: Container(
              width: 220,
              height: 290,
              decoration: BoxDecoration(
                border: Border.all(color: AppColors.clinicalPrimary, width: 3),
                borderRadius: BorderRadius.circular(140),
              ),
            ),
          ),
          Positioned(
            left: 16,
            right: 16,
            bottom: 16,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
              decoration: BoxDecoration(
                color: Colors.black.withValues(alpha: 0.68),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    instruction,
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    '$capturedCount / $targetCount',
                    style: const TextStyle(
                      color: Colors.white70,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
