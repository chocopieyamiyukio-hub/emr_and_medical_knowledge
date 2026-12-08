# Smart Clinic EMR & Medical Knowledge Hub

The `mobile/` directory contains the Flutter client for the Smart Clinic EMR,
Tele-Health and bilingual medical knowledge system (`SC-EMR-SRS-003-MY`). It is
designed for clinic staff and patients using English or Myanmar language.

## Included features

- Role-based login for administrators, doctors, nurses, receptionists and patients
- Patient profiles, allergy alerts and clinical encounters
- Appointment management
- Prescriptions, medicine inventory and dispensing workflows
- Tele-health appointment support
- Bilingual medical knowledge hub with offline search and downloadable packs
- Safety-gated AI assistant with knowledge citations
- Offline-first clinical data entry with an encrypted SQLCipher database
- Outbox-based synchronization, retry handling and conflict visibility
- Persistent connectivity and synchronization status indicators
- Material 3 interface with English/Myanmar language switching

## Architecture

The app uses `flutter_bloc` for state management, repositories for data access,
`dio` for HTTP, SQLCipher for encrypted clinical data, SQLite FTS5 for offline
knowledge search, and `flutter_secure_storage` for credentials and secure keys.

```text
ui/screens and ui/widgets
        ↓
logic/* (BLoC/Cubit)
        ↓
repositories/*
        ↓
services/* (API, local databases, connectivity, secure storage)
```

## Requirements and setup

- Flutter SDK compatible with Dart `^3.13.7`
- A running Smart Clinic backend
- Android Studio/emulator for Android development, or a supported desktop target

```powershell
cd mobile
flutter pub get
docker compose up -d
```

The backend is available at `http://127.0.0.1:8000`.

### Android emulator

Android emulators use `10.0.2.2` to reach the host machine:

```powershell
flutter emulators --launch Pixel_8_2
flutter run
```

### Physical Android device over USB

```powershell
& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" reverse tcp:8000 tcp:8000
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

For another backend address, pass `--dart-define=API_BASE_URL=https://your-api.example`.

## Seeded development accounts

Run the backend seed command first. These accounts are for local development
only and must not be used in production:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@clinic.mm` | `Admin@1234` |
| Doctor | `doctor@clinic.mm` | `Doctor@1234` |
| Nurse | `nurse@clinic.mm` | `Nurse@1234` |
| Receptionist | `reception@clinic.mm` | `Reception@1234` |
| Patient | `patient@clinic.mm` | `Patient@1234` |

## Verification

```powershell
cd mobile
flutter analyze
flutter test
```

The backend verification commands are documented in the repository [README](../README.md).

## Safety note

The AI assistant supports education and workflow navigation; it does not
replace professional diagnosis or emergency care. Production deployments need
secure secrets, HTTPS, proper user provisioning, backups and clinical governance review.
