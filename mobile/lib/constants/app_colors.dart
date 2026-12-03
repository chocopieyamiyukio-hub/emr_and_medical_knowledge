import 'package:flutter/material.dart';

/// Private Clinical EMR နှင့် Public Medical Knowledge Hub တို့ကို မျက်မြင်သိသာစွာ ခွဲခြားထားသော အရောင်များ (FR-KH-021, Section 5.1)။
class AppColors {
  AppColors._();

  // Private Clinical EMR Domain Palette (Teal / Slate)
  static const Color clinicalPrimary = Color(0xFF0F766E);
  static const Color clinicalPrimaryDark = Color(0xFF134E4A);
  static const Color clinicalBackground = Color(0xFFF0FDFA);
  static const Color clinicalSurface = Color(0xFFFFFFFF);
  static const Color clinicalBorder = Color(0xFF99F6E4);

  // Public Educational Knowledge Hub Domain Palette (Distinct Blue / Sky)
  static const Color knowledgePrimary = Color(0xFF1D4ED8);
  static const Color knowledgePrimaryDark = Color(0xFF1E3A8A);
  static const Color knowledgeBackground = Color(0xFFEFF6FF);
  static const Color knowledgeSurface = Color(0xFFFFFFFF);
  static const Color knowledgeBorder = Color(0xFFBFDBFE);

  // Semantic Safety, Sync & Status Colors (Always paired with Text + Icon per NFR-USE-006)
  static const Color onlineGreen = Color(0xFF15803D);
  static const Color onlineBg = Color(0xFFDCFCE7);
  static const Color offlineAmber = Color(0xFFB45309);
  static const Color offlineBg = Color(0xFFFEF3C7);
  static const Color pendingBlue = Color(0xFF0369A1);
  static const Color pendingBg = Color(0xFFE0F2FE);
  static const Color dangerRed = Color(0xFFB91C1C);
  static const Color dangerBg = Color(0xFFFEE2E2);
  static const Color neutralSlate = Color(0xFF334155);
  static const Color neutralLight = Color(0xFFF8FAFC);
}
