import 'dart:async';

import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:sqflite/sqflite.dart';
import 'package:sqflite_common_ffi_web/sqflite_ffi_web.dart';

import 'constants/app_theme.dart';
import 'logic/ai_assistant/ai_chat_bloc.dart';
import 'logic/ai_assistant/ai_chat_event.dart';
import 'logic/appointment/appointment_bloc.dart';
import 'logic/auth/auth_bloc.dart';
import 'logic/auth/auth_event.dart';
import 'logic/auth/auth_state.dart';
import 'logic/emr/encounter_bloc.dart';
import 'logic/face_auth/face_auth_bloc.dart';
import 'logic/knowledge/knowledge_bloc.dart';
import 'logic/patient/patient_bloc.dart';
import 'logic/pharmacy/inventory_cubit.dart';
import 'logic/pharmacy/prescription_cubit.dart';
import 'logic/sync/sync_bloc.dart';
import 'logic/sync/sync_event.dart';
import 'repositories/ai_repository.dart';
import 'repositories/appointment_repository.dart';
import 'repositories/auth_repository.dart';
import 'repositories/emr_repository.dart';
import 'repositories/face_auth_repository.dart';
import 'repositories/knowledge_repository.dart';
import 'repositories/patient_repository.dart';
import 'repositories/pharmacy_repository.dart';
import 'repositories/sync_repository.dart';
import 'services/clinical_db_service.dart';
import 'services/connectivity_service.dart';
import 'services/dio_client_service.dart';
import 'services/knowledge_db_service.dart';
import 'services/secure_storage_service.dart';
import 'ui/screens/login_screen.dart';
import 'ui/screens/role_dashboard_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  if (kIsWeb) {
    databaseFactory = databaseFactoryFfiWeb;
  }
  runApp(const SmartClinicEmrApp());
}

/// Smart Clinic EMR & Medical Knowledge Hub Flutter Application Root (BLoC Layered Architecture)။
class SmartClinicEmrApp extends StatefulWidget {
  const SmartClinicEmrApp({
    super.key,
    this.secureStorage,
    this.connectivityService,
    this.clinicalDbService,
    this.knowledgeDbService,
    this.dioClientService,
  });

  final SecureStorageService? secureStorage;
  final ConnectivityService? connectivityService;
  final ClinicalDbService? clinicalDbService;
  final KnowledgeDbService? knowledgeDbService;
  final DioClientService? dioClientService;

  @override
  State<SmartClinicEmrApp> createState() => _SmartClinicEmrAppState();
}

class _SmartClinicEmrAppState extends State<SmartClinicEmrApp> {
  String _lang = 'my';

  late final SecureStorageService _secureStorage;
  late final ConnectivityService _connectivity;
  late final ClinicalDbService _clinicalDb;
  late final KnowledgeDbService _knowledgeDb;
  late final DioClientService _dioClient;

  late final AuthRepository _authRepo;
  late final FaceAuthRepository _faceAuthRepo;
  late final PatientRepository _patientRepo;
  late final AppointmentRepository _apptRepo;
  late final EmrRepository _emrRepo;
  late final PharmacyRepository _pharmacyRepo;
  late final KnowledgeRepository _knowledgeRepo;
  late final AiRepository _aiRepo;
  late final SyncRepository _syncRepo;

  late final AuthBloc _authBloc;
  late final SyncBloc _syncBloc;
  late final AiChatBloc _aiChatBloc;
  StreamSubscription<void>? _sessionExpiredSub;

  @override
  void initState() {
    super.initState();
    _secureStorage = widget.secureStorage ?? SecureStorageService();
    _connectivity = widget.connectivityService ?? ConnectivityService();
    _clinicalDb = widget.clinicalDbService ??
        ClinicalDbService(secureStorage: _secureStorage);
    _knowledgeDb = widget.knowledgeDbService ?? KnowledgeDbService();
    _dioClient = widget.dioClientService ??
        DioClientService(secureStorage: _secureStorage);

    _authRepo = AuthRepository(
      dioClient: _dioClient,
      secureStorage: _secureStorage,
      clinicalDb: _clinicalDb,
      connectivity: _connectivity,
    );
    _faceAuthRepo = FaceAuthRepository(
      dioClient: _dioClient,
      authRepository: _authRepo,
      secureStorage: _secureStorage,
      connectivity: _connectivity,
    );
    _patientRepo = PatientRepository(
      dioClient: _dioClient,
      clinicalDb: _clinicalDb,
      connectivity: _connectivity,
    );
    _apptRepo = AppointmentRepository(
      dioClient: _dioClient,
      clinicalDb: _clinicalDb,
      connectivity: _connectivity,
    );
    _emrRepo = EmrRepository(
      dioClient: _dioClient,
      clinicalDb: _clinicalDb,
      connectivity: _connectivity,
    );
    _pharmacyRepo = PharmacyRepository(
      dioClient: _dioClient,
      clinicalDb: _clinicalDb,
      connectivity: _connectivity,
    );
    _knowledgeRepo = KnowledgeRepository(
      dioClient: _dioClient,
      knowledgeDb: _knowledgeDb,
      connectivity: _connectivity,
    );
    _aiRepo = AiRepository(
      dioClient: _dioClient,
      connectivity: _connectivity,
    );
    _syncRepo = SyncRepository(
      dioClient: _dioClient,
      clinicalDb: _clinicalDb,
      secureStorage: _secureStorage,
      connectivity: _connectivity,
    );

    _authBloc = AuthBloc(authRepository: _authRepo)..add(const AuthSessionChecked());
    _syncBloc = SyncBloc(
      syncRepository: _syncRepo,
      knowledgeRepository: _knowledgeRepo,
      connectivityService: _connectivity,
    )..add(const SyncInitialized());
    _aiChatBloc = AiChatBloc(aiRepository: _aiRepo);

    _sessionExpiredSub = _dioClient.onSessionExpired.listen((_) {
      _authBloc.add(const AuthSessionExpired());
    });
  }

  @override
  void dispose() {
    _sessionExpiredSub?.cancel();
    _authBloc.close();
    _syncBloc.close();
    _aiChatBloc.close();
    super.dispose();
  }

  void _toggleLanguage() {
    setState(() => _lang = _lang == 'my' ? 'en' : 'my');
  }

  @override
  Widget build(BuildContext context) {
    return MultiRepositoryProvider(
      providers: [
        RepositoryProvider.value(value: _dioClient),
        RepositoryProvider.value(value: _authRepo),
        RepositoryProvider.value(value: _faceAuthRepo),
        RepositoryProvider.value(value: _patientRepo),
        RepositoryProvider.value(value: _apptRepo),
        RepositoryProvider.value(value: _emrRepo),
        RepositoryProvider.value(value: _pharmacyRepo),
        RepositoryProvider.value(value: _knowledgeRepo),
        RepositoryProvider.value(value: _aiRepo),
        RepositoryProvider.value(value: _syncRepo),
      ],
      child: MultiBlocProvider(
        providers: [
          BlocProvider.value(value: _authBloc),
          BlocProvider(create: (_) => FaceAuthBloc(repository: _faceAuthRepo)),
          BlocProvider(create: (_) => PatientBloc(patientRepository: _patientRepo)),
          BlocProvider(create: (_) => AppointmentBloc(appointmentRepository: _apptRepo)),
          BlocProvider(create: (_) => EncounterBloc(emrRepository: _emrRepo)),
          BlocProvider(create: (_) => PrescriptionCubit(pharmacyRepository: _pharmacyRepo)),
          BlocProvider(create: (_) => InventoryCubit(pharmacyRepository: _pharmacyRepo)),
          BlocProvider(create: (_) => KnowledgeBloc(knowledgeRepository: _knowledgeRepo)),
          BlocProvider.value(value: _aiChatBloc),
          BlocProvider.value(value: _syncBloc),
        ],
        child: BlocListener<AuthBloc, AuthState>(
          listener: (context, state) {
            if (state is AuthAuthenticated) {
              _syncBloc.add(const SyncOutboxRefreshed());
              _syncBloc.add(const SyncCycleTriggered());
            } else if (state is AuthUnauthenticated) {
              _syncBloc.add(const SyncOutboxRefreshed());
              _aiChatBloc.add(const AiConversationCleared());
            }
          },
          child: MaterialApp(
            title: 'Smart Clinic EMR & Knowledge Hub',
            debugShowCheckedModeBanner: false,
            theme: AppTheme.clinicalTheme,
            home: BlocBuilder<AuthBloc, AuthState>(
              builder: (context, state) {
                if (state is AuthInitial || state is AuthLoading) {
                  return const Scaffold(
                    body: Center(child: CircularProgressIndicator()),
                  );
                }
                if (state is AuthAuthenticated) {
                  return RoleDashboardScreen(
                    key: ValueKey(state.user.id),
                    user: state.user,
                    lang: _lang,
                    onToggleLanguage: _toggleLanguage,
                  );
                }
                return LoginScreen(
                  lang: _lang,
                  onToggleLanguage: _toggleLanguage,
                );
              },
            ),
          ),
        ),
      ),
    );
  }
}
