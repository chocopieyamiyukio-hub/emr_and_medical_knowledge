import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mocktail/mocktail.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

import 'package:smart_clinic_emr/constants/app_strings.dart';
import 'package:smart_clinic_emr/constants/app_theme.dart';
import 'package:smart_clinic_emr/logic/knowledge/knowledge_bloc.dart';
import 'package:smart_clinic_emr/main.dart';
import 'package:smart_clinic_emr/models/user_model.dart';
import 'package:smart_clinic_emr/repositories/knowledge_repository.dart';
import 'package:smart_clinic_emr/services/clinical_db_service.dart';
import 'package:smart_clinic_emr/services/connectivity_service.dart';
import 'package:smart_clinic_emr/services/dio_client_service.dart';
import 'package:smart_clinic_emr/services/knowledge_db_service.dart';
import 'package:smart_clinic_emr/services/secure_storage_service.dart';
import 'package:smart_clinic_emr/ui/screens/knowledge_hub_screen.dart';
import 'package:smart_clinic_emr/ui/widgets/allergy_banner.dart';
import 'package:smart_clinic_emr/ui/widgets/emergency_banner.dart';

class _MockKnowledgeRepository extends Mock implements KnowledgeRepository {}

void main() {
  sqfliteFfiInit();

  testWidgets('TC-018: Bilingual Login UI နှင့် Myanmar Unicode 1.5x scaling rendering',
      (WidgetTester tester) async {
    final memStore = <String, String>{};
    final secStorage = SecureStorageService(inMemoryFallback: memStore);
    final clinDb = ClinicalDbService(
      secureStorage: secStorage,
      testDatabaseFactory: databaseFactoryFfi,
    );
    final knowDb = KnowledgeDbService(testDatabaseFactory: databaseFactoryFfi);
    final conn = ConnectivityService(initialOnlineOverride: false);

    await tester.pumpWidget(
      MediaQuery(
        data: const MediaQueryData(textScaler: TextScaler.linear(1.5)),
        child: SmartClinicEmrApp(
          secureStorage: secStorage,
          connectivityService: conn,
          clinicalDbService: clinDb,
          knowledgeDbService: knowDb,
        ),
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text(AppStrings.t('my', 'login')), findsWidgets);
    expect(find.byIcon(Icons.local_hospital_rounded), findsOneWidget);

    await clinDb.close();
    await knowDb.close();
  });

  testWidgets('TC-024: Expired 72h Offline Session locks clinical view and shows notice',
      (WidgetTester tester) async {
    final expiredTime = DateTime.now().toUtc().subtract(const Duration(hours: 73));
    final memStore = <String, String>{
      'sc_access_token': 'tok',
      'sc_refresh_token': 'ref',
      'sc_user_json':
          '{"id":"u1","email":"doc@clinic.mm","full_name":"Dr. Kyaw","is_active":true,"roles":["DOCTOR"],"permissions":[]}',
      'sc_session_expires_at': expiredTime.toIso8601String(),
    };
    final secStorage = SecureStorageService(inMemoryFallback: memStore);
    final clinDb = ClinicalDbService(
      secureStorage: secStorage,
      testDatabaseFactory: databaseFactoryFfi,
    );
    final knowDb = KnowledgeDbService(testDatabaseFactory: databaseFactoryFfi);
    final conn = ConnectivityService(initialOnlineOverride: false);

    await tester.pumpWidget(
      SmartClinicEmrApp(
        secureStorage: secStorage,
        connectivityService: conn,
        clinicalDbService: clinDb,
        knowledgeDbService: knowDb,
      ),
    );
    await tester.pumpAndSettle();

    expect(find.text(AppStrings.t('my', 'offline_session_locked')), findsOneWidget);
    expect(find.byIcon(Icons.lock_clock), findsOneWidget);

    await clinDb.close();
    await knowDb.close();
  });

  testWidgets('NFR-USE-006: AllergyBanner & EmergencyBanner display Text + Icon together',
      (WidgetTester tester) async {
    await tester.pumpWidget(
      MaterialApp(
        theme: AppTheme.clinicalTheme,
        home: const Scaffold(
          body: Column(
            children: [
              AllergyBanner(allergies: ['Penicillin'], lang: 'my'),
              EmergencyBanner(title: 'URGENT CARE', message: 'Call 192 immediately'),
            ],
          ),
        ),
      ),
    );

    expect(find.byIcon(Icons.warning_amber_rounded), findsOneWidget);
    expect(find.byIcon(Icons.emergency_outlined), findsOneWidget);
    expect(find.textContaining('Penicillin'), findsOneWidget);
    expect(find.textContaining('Call 192 immediately'), findsOneWidget);

    const user = UserModel(
      id: 'u1',
      email: 'a@b.c',
      fullName: 'Dr',
      isActive: true,
      roles: ['DOCTOR'],
      permissions: [],
    );
    expect(user.isStaff, isTrue);
  });

  testWidgets('PBAC Governance Icon visibility on KnowledgeHubScreen by permission',
      (WidgetTester tester) async {
    final secStorage = SecureStorageService(inMemoryFallback: {});
    final dio = DioClientService(secureStorage: secStorage);
    final kRepo = _MockKnowledgeRepository();
    when(() => kRepo.listCategories()).thenAnswer((_) async => const []);
    when(
      () => kRepo.listArticles(
        categorySlug: any(named: 'categorySlug'),
        languageCode: any(named: 'languageCode'),
      ),
    ).thenAnswer((_) async => const []);
    when(() => kRepo.listPacks()).thenAnswer((_) async => const []);

    const authorUser = UserModel(
      id: 'u-author',
      email: 'author@clinic.mm',
      fullName: 'Author',
      isActive: true,
      roles: ['DOCTOR'],
      permissions: ['CONTENT_AUTHOR'],
    );
    const patientUser = UserModel(
      id: 'u-pat',
      email: 'pat@clinic.mm',
      fullName: 'Patient',
      isActive: true,
      roles: ['PATIENT'],
      permissions: [],
    );

    await tester.pumpWidget(
      MultiRepositoryProvider(
        providers: [
          RepositoryProvider<DioClientService>.value(value: dio),
          RepositoryProvider<KnowledgeRepository>.value(value: kRepo),
        ],
        child: BlocProvider(
          create: (_) => KnowledgeBloc(knowledgeRepository: kRepo),
          child: const MaterialApp(
            home: Scaffold(
              body: KnowledgeHubScreen(lang: 'my', currentUser: authorUser),
            ),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.byIcon(Icons.edit_document), findsOneWidget);

    await tester.pumpWidget(
      MultiRepositoryProvider(
        providers: [
          RepositoryProvider<DioClientService>.value(value: dio),
          RepositoryProvider<KnowledgeRepository>.value(value: kRepo),
        ],
        child: BlocProvider(
          create: (_) => KnowledgeBloc(knowledgeRepository: kRepo),
          child: const MaterialApp(
            home: Scaffold(
              body: KnowledgeHubScreen(lang: 'my', currentUser: patientUser),
            ),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    expect(find.byIcon(Icons.edit_document), findsNothing);
    expect(patientUser.isStaff, isFalse);
  });
}
