/// REST API Endpoints နှင့် Base URL သတ်မှတ်ချက်များ (SRS Section 5.3)။
class ApiEndpoints {
  ApiEndpoints._();

  /// Environment variable မှ API Base URL ရယူခြင်း (Android emulator default: 10.0.2.2:8000)
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );

  static const String apiPrefix = '/api/v1';

  // Authentication & Users
  static const String register = '$apiPrefix/auth/register';
  static const String login = '$apiPrefix/auth/login';
  static const String refresh = '$apiPrefix/auth/refresh';
  static const String logout = '$apiPrefix/auth/logout';
  static const String me = '$apiPrefix/auth/me';
  static const String doctors = '$apiPrefix/auth/doctors';

  // Face Authentication (1:1 Verify & Enrollment)
  static const String faceChallenge = '$apiPrefix/face/challenge';
  static const String faceConsent = '$apiPrefix/face/consent';
  static const String faceEnrollment = '$apiPrefix/face/enrollment';
  static const String faceEnroll = '$apiPrefix/face/enroll';
  static const String faceVerify = '$apiPrefix/face/verify';

  // Patients
  static const String patients = '$apiPrefix/patients';
  static const String patientsMe = '$apiPrefix/patients/me';
  static const String patientDuplicates = '$apiPrefix/patients/duplicates';
  static const String patientMerge = '$apiPrefix/patients/merge';
  static String patientById(String id) => '$patients/$id';
  static String patientAllergies(String id) => '$patients/$id/allergies';
  static String patientLinkUser(String id) => '$patients/$id/link-user';

  // Appointments & Queue
  static const String appointments = '$apiPrefix/appointments';
  static String appointmentById(String id) => '$appointments/$id';
  static String appointmentStatus(String id) => '$appointments/$id/status';

  // EMR & Clinical Encounters
  static const String encounters = '$apiPrefix/encounters';
  static String patientEncounters(String patientId) =>
      '$apiPrefix/patients/$patientId/encounters';
  static String encounterById(String id) => '$encounters/$id';
  static String encounterVitals(String id) => '$encounters/$id/vitals';
  static String encounterNotes(String id) => '$encounters/$id/notes';
  static String encounterDiagnoses(String id) => '$encounters/$id/diagnoses';
  static String encounterAmendments(String id) => '$encounters/$id/amendments';

  // Prescriptions & Pharmacy
  static const String prescriptions = '$apiPrefix/prescriptions';
  static String patientPrescriptions(String patientId) =>
      '$apiPrefix/patients/$patientId/prescriptions';
  static String prescriptionAuthorize(String id) =>
      '$prescriptions/$id/authorize';
  static String prescriptionVoid(String id) => '$prescriptions/$id/void';
  static const String dispensing = '$apiPrefix/dispensing';
  static const String medicines = '$apiPrefix/medicines';
  static String medicineById(String id) => '$medicines/$id';
  static const String inventory = '$apiPrefix/inventory';
  static const String inventoryRestock = '$apiPrefix/inventory/restock';
  static const String inventoryAdjust = '$apiPrefix/inventory/adjust';

  // Tele-Health
  static const String telehealthSessions = '$apiPrefix/telehealth/sessions';
  static String telehealthSessionById(String id) => '$telehealthSessions/$id';

  // Medical Knowledge Hub
  static const String knowledgeCategories = '$apiPrefix/knowledge/categories';
  static const String knowledgeArticles = '$apiPrefix/knowledge/articles';
  static String knowledgeArticleById(String id) => '$knowledgeArticles/$id';
  static const String knowledgeSearch = '$apiPrefix/knowledge/search';
  static const String knowledgeSyncManifest =
      '$apiPrefix/knowledge/sync/manifest';
  static const String knowledgeSync = '$apiPrefix/knowledge/sync';
  static const String knowledgePacks = '$apiPrefix/knowledge/packs';
  static String knowledgePackDownload(String id) =>
      '$knowledgePacks/$id/download';
  static const String knowledgeBookmarks = '$apiPrefix/knowledge/bookmarks';
  static String knowledgeBookmarkById(String id) => '$knowledgeBookmarks/$id';
  static const String knowledgeReadingHistory =
      '$apiPrefix/knowledge/reading-history';
  static const String knowledgeFeedback = '$apiPrefix/knowledge/feedback';

  // AI Assistant
  static const String aiAsk = '$apiPrefix/ai/ask';
  static const String aiConversations = '$apiPrefix/ai/conversations';
  static String aiConversationById(String id) => '$aiConversations/$id';

  // Synchronization
  static const String syncPush = '$apiPrefix/sync/push';
  static const String syncPull = '$apiPrefix/sync/pull';
  static const String syncStatus = '$apiPrefix/sync/status';

  // Administration & Content Governance
  static const String adminUsers = '$apiPrefix/admin/users';
  static String adminUserById(String id) => '$adminUsers/$id';
  static const String adminSettings = '$apiPrefix/admin/settings';
  static String adminSettingByKey(String key) => '$adminSettings/$key';
  static const String adminAuditLogs = '$apiPrefix/admin/audit-logs';
  static const String adminReportsOperations =
      '$apiPrefix/admin/reports/operations';
  static const String adminReportsKnowledge =
      '$apiPrefix/admin/reports/knowledge';
  static const String adminKnowledgeSources =
      '$apiPrefix/admin/knowledge/sources';
  static const String adminKnowledgeArticles =
      '$apiPrefix/admin/knowledge/articles';
  static String adminKnowledgeArticleById(String id) =>
      '$adminKnowledgeArticles/$id';
  static String adminKnowledgeSubmitReview(String id) =>
      '$adminKnowledgeArticles/$id/submit-review';
  static String adminKnowledgeApprove(String id) =>
      '$adminKnowledgeArticles/$id/approve';
  static String adminKnowledgePublish(String id) =>
      '$adminKnowledgeArticles/$id/publish';
  static String adminKnowledgeWithdraw(String id) =>
      '$adminKnowledgeArticles/$id/withdraw';
  static const String adminKnowledgeSeedMvp =
      '$apiPrefix/admin/knowledge/seed-mvp';
  static const String adminKnowledgeExpireOverdue =
      '$apiPrefix/admin/knowledge/expire-overdue';
}
