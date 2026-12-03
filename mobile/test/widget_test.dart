import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mocktail/mocktail.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

import 'package:smart_clinic_emr/constants/api_endpoints.dart';
import 'package:smart_clinic_emr/constants/app_strings.dart';
import 'package:smart_clinic_emr/constants/app_theme.dart';
import 'package:smart_clinic_emr/logic/auth/auth_bloc.dart';
import 'package:smart_clinic_emr/logic/knowledge/knowledge_bloc.dart';
import 'package:smart_clinic_emr/logic/sync/sync_bloc.dart';
import 'package:smart_clinic_emr/logic/sync/sync_event.dart';
import 'package:smart_clinic_emr/main.dart';
import 'package:smart_clinic_emr/models/user_model.dart';
import 'package:smart_clinic_emr/repositories/auth_repository.dart';
import 'package:smart_clinic_emr/repositories/knowledge_repository.dart';
import 'package:smart_clinic_emr/repositories/patient_repository.dart';
import 'package:smart_clinic_emr/repositories/sync_repository.dart';
import 'package:smart_clinic_emr/services/clinical_db_service.dart';
import 'package:smart_clinic_emr/services/connectivity_service.dart';
import 'package:smart_clinic_emr/services/dio_client_service.dart';
import 'package:smart_clinic_emr/services/knowledge_db_service.dart';
import 'package:smart_clinic_emr/services/secure_storage_service.dart';
import 'package:smart_clinic_emr/ui/screens/knowledge_hub_screen.dart';
import 'package:smart_clinic_emr/ui/screens/role_dashboard_screen.dart';
import 'package:smart_clinic_emr/ui/widgets/allergy_banner.dart';
import 'package:smart_clinic_emr/ui/widgets/emergency_banner.dart';

class _MockKnowledgeRepository extends Mock implements KnowledgeRepository {}

class _MockAuthRepository extends Mock implements AuthRepository {}

class _MockPatientRepository extends Mock implements PatientRepository {}

class _MockSyncRepository extends Mock implements SyncRepository {}

class _MockDio extends Mock implements Dio {}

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

  testWidgets('Admin RoleDashboard collapses overflow tabs, shows slim sync bar & bilingual AdminScreen',
      (WidgetTester tester) async {
    tester.view.physicalSize = const Size(360, 780);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final secStorage = SecureStorageService(inMemoryFallback: {});
    final mockDio = _MockDio();
    when(() => mockDio.interceptors).thenReturn(Interceptors());
    when(() => mockDio.get<Map<String, dynamic>>(ApiEndpoints.adminReportsOperations)).thenAnswer(
      (_) async => Response<Map<String, dynamic>>(
        requestOptions: RequestOptions(path: ApiEndpoints.adminReportsOperations),
        data: {
          'total_appointments': 4,
          'total_encounters': 2,
          'total_medicines': 12,
          'low_stock_medicine_count': 1,
          'expired_batch_count': 0,
          'ai_safety_event_count': 0,
          'total_inventory_valuation': '15000.00',
        },
      ),
    );
    when(() => mockDio.get<Map<String, dynamic>>(ApiEndpoints.adminReportsKnowledge)).thenAnswer(
      (_) async => Response<Map<String, dynamic>>(
        requestOptions: RequestOptions(path: ApiEndpoints.adminReportsKnowledge),
        data: {
          'total_articles': 8,
          'overdue_review_count': 0,
          'open_feedback_count': 1,
        },
      ),
    );
    when(() => mockDio.get<List<dynamic>>(ApiEndpoints.adminAuditLogs)).thenAnswer(
      (_) async => Response<List<dynamic>>(
        requestOptions: RequestOptions(path: ApiEndpoints.adminAuditLogs),
        data: const [],
      ),
    );
    when(() => mockDio.get<List<dynamic>>(ApiEndpoints.adminUsers)).thenAnswer(
      (_) async => Response<List<dynamic>>(
        requestOptions: RequestOptions(path: ApiEndpoints.adminUsers),
        data: const [
          {
            'id': 'a1',
            'email': 'admin1@clinic.mm',
            'full_name': 'Clinic Admin',
            'is_active': true,
            'roles': ['ADMIN'],
            'permissions': [],
          },
        ],
      ),
    );
    when(() => mockDio.get<List<dynamic>>(ApiEndpoints.adminSettings)).thenAnswer(
      (_) async => Response<List<dynamic>>(
        requestOptions: RequestOptions(path: ApiEndpoints.adminSettings),
        data: const [],
      ),
    );

    final dioClient = DioClientService(secureStorage: secStorage, dio: mockDio);
    final authRepo = _MockAuthRepository();
    final patRepo = _MockPatientRepository();
    final syncRepo = _MockSyncRepository();
    final knowRepo = _MockKnowledgeRepository();
    final conn = ConnectivityService(initialOnlineOverride: true);

    when(() => patRepo.fetchDuplicates()).thenAnswer((_) async => const []);
    when(() => syncRepo.getAllOutbox()).thenAnswer((_) async => const []);

    const adminUser = UserModel(
      id: 'a1',
      email: 'admin1@clinic.mm',
      fullName: 'Clinic Admin',
      isActive: true,
      roles: ['ADMIN'],
      permissions: [],
    );

    await tester.pumpWidget(
      MultiRepositoryProvider(
        providers: [
          RepositoryProvider<DioClientService>.value(value: dioClient),
          RepositoryProvider<PatientRepository>.value(value: patRepo),
        ],
        child: MultiBlocProvider(
          providers: [
            BlocProvider(create: (_) => AuthBloc(authRepository: authRepo)),
            BlocProvider(
              create: (_) => SyncBloc(
                syncRepository: syncRepo,
                knowledgeRepository: knowRepo,
                connectivityService: conn,
              )..add(const SyncInitialized()),
            ),
          ],
          child: MaterialApp(
            theme: AppTheme.clinicalTheme,
            home: RoleDashboardScreen(
              user: adminUser,
              lang: 'my',
              onToggleLanguage: () {},
            ),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    // Compact 5 destinations on narrow phone (4 main + More)
    expect(find.byType(NavigationDestination), findsNWidgets(5));
    expect(find.text('အခြား'), findsOneWidget);

    // Slim SyncStatusBar & bilingual AdminScreen sections
    expect(find.text('အွန်လိုင်း · Sync ပြီး'), findsOneWidget);
    expect(find.text('အမြန်လုပ်ဆောင်ချက်များ'), findsOneWidget);
    expect(find.text('ဆေးခန်းလုပ်ငန်းစဉ် အကျဉ်းချုပ်'), findsOneWidget);
    expect(find.text('15000.00 MMK'), findsOneWidget);

    // Tapping "More" opens sheet with Knowledge Hub & AI Assistant
    await tester.tap(find.text('အခြား'));
    await tester.pumpAndSettle();
    expect(find.text(AppStrings.t('my', 'knowledge_hub')), findsOneWidget);
    expect(find.text(AppStrings.t('my', 'ai_assistant')), findsOneWidget);
  });
}
