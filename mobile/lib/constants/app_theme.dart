import 'package:flutter/material.dart';

import 'app_colors.dart';

/// Material 3 Responsive Theme နှင့် မြန်မာ Unicode ဖြတ်တောက်မှုမရှိစေရန် Line Height (1.5) သတ်မှတ်ချက် (NFR-USE-002, TC-018)။
class AppTheme {
  AppTheme._();

  static TextTheme _bilingualTextTheme(TextTheme base) {
    return base.copyWith(
      headlineSmall: base.headlineSmall?.copyWith(height: 1.5, fontWeight: FontWeight.w700),
      titleLarge: base.titleLarge?.copyWith(height: 1.5, fontWeight: FontWeight.w600),
      titleMedium: base.titleMedium?.copyWith(height: 1.5, fontWeight: FontWeight.w600),
      bodyLarge: base.bodyLarge?.copyWith(height: 1.55),
      bodyMedium: base.bodyMedium?.copyWith(height: 1.5),
      bodySmall: base.bodySmall?.copyWith(height: 1.45),
      labelLarge: base.labelLarge?.copyWith(height: 1.45),
    );
  }

  /// Private Clinical EMR Screens အတွက် Theme
  static ThemeData get clinicalTheme {
    final base = ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.clinicalPrimary,
        surface: AppColors.clinicalSurface,
      ),
      scaffoldBackgroundColor: AppColors.clinicalBackground,
    );
    return base.copyWith(
      textTheme: _bilingualTextTheme(base.textTheme),
      appBarTheme: const AppBarTheme(
        backgroundColor: AppColors.clinicalPrimaryDark,
        foregroundColor: Colors.white,
        elevation: 0,
      ),
      cardTheme: CardThemeData(
        color: AppColors.clinicalSurface,
        elevation: 1,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: const BorderSide(color: AppColors.clinicalBorder),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: Colors.white,
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
      ),
    );
  }

  /// Public Educational Knowledge Hub & AI Screens အတွက် သီးခြား Visual Theme (FR-KH-021)
  static ThemeData get knowledgeTheme {
    final base = ThemeData(
      useMaterial3: true,
      colorScheme: ColorScheme.fromSeed(
        seedColor: AppColors.knowledgePrimary,
        surface: AppColors.knowledgeSurface,
      ),
      scaffoldBackgroundColor: AppColors.knowledgeBackground,
    );
    return base.copyWith(
      textTheme: _bilingualTextTheme(base.textTheme),
      appBarTheme: const AppBarTheme(
        backgroundColor: AppColors.knowledgePrimaryDark,
        foregroundColor: Colors.white,
        elevation: 0,
      ),
      cardTheme: CardThemeData(
        color: AppColors.knowledgeSurface,
        elevation: 1,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: const BorderSide(color: AppColors.knowledgeBorder),
        ),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: Colors.white,
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(10)),
      ),
    );
  }
}
