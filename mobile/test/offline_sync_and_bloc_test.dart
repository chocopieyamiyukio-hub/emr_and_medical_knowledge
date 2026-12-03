import 'dart:io';

import 'package:bloc_test/bloc_test.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mocktail/mocktail.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

import 'package:smart_clinic_emr/logic/ai_assistant/ai_chat_bloc.dart';
import 'package:smart_clinic_emr/logic/ai_assistant/ai_chat_event.dart';
import 'package:smart_clinic_emr/logic/ai_assistant/ai_chat_state.dart';
import 'package:smart_clinic_emr/logic/emr/encounter_bloc.dart';
import 'package:smart_clinic_emr/models/encounter_model.dart';
import 'package:smart_clinic_emr/models/knowledge_model.dart';
import 'package:smart_clinic_emr/models/patient_model.dart';
import 'package:smart_clinic_emr/repositories/ai_repository.dart';
import 'package:smart_clinic_emr/services/clinical_db_service.dart';
import 'package:smart_clinic_emr/services/dio_client_service.dart';
import 'package:smart_clinic_emr/services/knowledge_db_service.dart';
import 'package:smart_clinic_emr/services/secure_storage_service.dart';

class _MockAiRepository extends Mock implements AiRepository {}

void main() {
  sqfliteFfiInit();

  test('TC-009 & TC-025: Offline Outbox survives DB close/reopen & Local Search <= 50ms', () async {
    final tmpDir = await Directory.systemTemp.createTemp('sc_emr_test_');
    final dbPath = '${tmpDir.path}/clinical_test.db';
    final sec = SecureStorageService(inMemoryFallback: {});

    final db1 = ClinicalDbService(
      secureStorage: sec,
      testDatabaseFactory: databaseFactoryFfi,
      customDbPath: dbPath,
    );

    final pat = const PatientModel(
      id: '11111111-1111-4111-8111-111111111111',
      clinicPatientNo: 'SC-OFF-001',
      fullName: 'ဒေါ်ခင်မေ',
      dob: '1988-04-12',
      gender: 'FEMALE',
      phone: '09777888999',
    );
    await db1.savePatientWithOutbox(pat, baseVersion: 0);
    await db1.close(); // Simulate app force-close / restart

    final db2 = ClinicalDbService(
      secureStorage: sec,
      testDatabaseFactory: databaseFactoryFfi,
      customDbPath: dbPath,
    );
    final pendingOutbox = await db2.getOutboxEvents(statusFilter: 'PENDING');
    expect(pendingOutbox.length, 1);
    expect(pendingOutbox.first.entityId, pat.id);

    final sw = Stopwatch()..start();
    final found = await db2.searchLocalPatients(query: 'ဒေါ်ခင်မေ');
    sw.stop();
    expect(found.length, 1);
    expect(sw.elapsedMilliseconds, lessThanOrEqualTo(50));

    await db2.close();
    await tmpDir.delete(recursive: true);
  });

  test('TC-012, TC-013 & TC-018: Offline Knowledge FTS5 Search, SHA-256 Verification & Withdrawal Purge',
      () async {
    final knowDb = KnowledgeDbService(testDatabaseFactory: databaseFactoryFfi);
    const body = {'overview': 'အဖျားရှိပါက ရေနှင့် ဓာတ်ဆားရည် များများသောက်ပါ။'};
    final article = KnowledgeArticleModel(
      articleId: 'art-1',
      versionId: 'ver-1',
      slug: 'fever-my',
      languageCode: 'my',
      versionNumber: 1,
      title: 'အဖျားနှင့် ရေဓာတ်ဖြည့်တင်းမှု',
      summary: 'ဓာတ်ဆားရည် သောက်သုံးနည်း ပညာပေး',
      bodyJson: body,
      contentHash: 'abc123',
      category: const KnowledgeCategoryModel(
        id: 'cat-1',
        slug: 'diseases',
        nameEn: 'Diseases',
        nameMy: 'ရောဂါများ',
      ),
      source: const KnowledgeSourceModel(
        id: 'src-1',
        organization: 'WHO',
        title: 'WHO Guide',
        licenseCode: 'CC-BY-4.0',
        attributionText: 'WHO',
      ),
    );

    await knowDb.cacheArticles([article]);
    final myResults = await knowDb.searchCachedArticles(query: 'ဓာတ်ဆားရည်', languageCode: 'my');
    expect(myResults.length, 1);
    expect(myResults.first.isCachedOffline, isTrue);

    expect(KnowledgeDbService.verifyHashMatches('invalid', 'raw'), isFalse);

    // Withdraw article -> immediately removed from local cache & search
    await knowDb.markArticleWithdrawn('art-1', versionId: 'ver-1');
    final afterWithdraw = await knowDb.searchCachedArticles(query: 'ဓာတ်ဆားရည်');
    expect(afterWithdraw, isEmpty);

    await knowDb.close();
  });

  test('TC-004: Derived BMI calculation & Vital Signs Clinical Bounds', () {
    expect(VitalSignModel.computeDerivedBmi(70.0, 175.0), 22.86);
    expect(EncounterBloc.validateVitalBounds(bpSystolic: 110, bpDiastolic: 120), isNotNull);
    expect(EncounterBloc.validateVitalBounds(temperatureC: 55.0), isNotNull);
    expect(EncounterBloc.validateVitalBounds(bpSystolic: 120, bpDiastolic: 80, temperatureC: 37.2), isNull);
  });

  blocTest<AiChatBloc, AiChatState>(
    'Section 2.4: AiChatBloc triggers offline fallback when offline',
    build: () {
      final repo = _MockAiRepository();
      when(() => repo.askAssistant(
            question: any(named: 'question'),
            conversationId: any(named: 'conversationId'),
            languageCode: any(named: 'languageCode'),
          )).thenThrow(
        ApiException(
          statusCode: 503,
          code: 'AI_OFFLINE_FALLBACK',
          message: 'Offline fallback triggered',
        ),
      );
      return AiChatBloc(aiRepository: repo);
    },
    act: (bloc) => bloc.add(const AiQuestionAsked(question: 'What is fever?', languageCode: 'en')),
    expect: () => [
      isA<AiChatState>().having((s) => s.isLoading, 'isLoading', isTrue),
      isA<AiChatState>()
          .having((s) => s.isLoading, 'isLoading', isFalse)
          .having((s) => s.offlineFallbackTriggered, 'offlineFallbackTriggered', isTrue),
    ],
  );
}
