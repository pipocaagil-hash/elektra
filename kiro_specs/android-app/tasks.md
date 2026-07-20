# Implementation Plan: Android App for EV Charging Network

## Overview

This plan transforms the existing Flask web application into a native Android application using
Jetpack Compose, Clean Architecture, and offline-first principles. The app integrates with the
existing Backend API while providing native Android capabilities.

All HTML mockups live in `d:\POCS\elektra-app\.kiro\specs\android-app\mockups\`.
Screenshots (PNG) are generated to `d:\POCS\elektra-app\.kiro\specs\android-app\mockups-png\`.

## Task Dependency Graph

```json
{
  "waves": [
    {
      "wave": 1,
      "tasks": ["1"],
      "description": "Mockups & stakeholder approval"
    },
    {
      "wave": 2,
      "tasks": ["2"],
      "description": "Android project setup (depends on wave 1 approval)",
      "dependsOn": ["1"]
    },
    {
      "wave": 3,
      "tasks": ["3"],
      "description": "Core features implementation",
      "dependsOn": ["2"]
    },
    {
      "wave": 4,
      "tasks": ["4", "5"],
      "description": "Feedback system + Settings/multilingual (parallel)",
      "dependsOn": ["3"]
    },
    {
      "wave": 5,
      "tasks": ["6"],
      "description": "Integration & testing",
      "dependsOn": ["4", "5"]
    },
    {
      "wave": 6,
      "tasks": ["7"],
      "description": "Build & release",
      "dependsOn": ["6"]
    }
  ]
}
```

## Tasks

- [ ] 1. Mockups & Stakeholder Approval
  - [ ] 1.1 Login screen mockup
    - [ ] 1.1.1 Create `login-mockup.html` based on web app `login.html`
    - [ ] 1.1.2 Create `login-mockup-pt-BR.html` with Portuguese labels
    - [ ] 1.1.3 Email and password fields with validation hints
    - [ ] 1.1.4 "Esqueci minha senha" / "Forgot password" link
    - [ ] 1.1.5 Language toggle PT/EN in header
    - [ ] 1.1.6 Error state (invalid credentials) shown
    - [ ] 1.1.7 Loading spinner while authenticating
    - [ ] 1.1.8 Link to Register screen
    - **Screenshot**: `mockups-png/login-mockup-pt-BR.png` | `mockups-png/login-mockup-en.png`
    - **Android impl**: `LoginScreen.kt` (Compose) + `AuthViewModel.kt` + `SessionManager` (Keystore)

  - [ ] 1.2 Map screen mockup
    - [ ] 1.2.1 Create `map-mockup.html` based on web app `map_view.html`
    - [ ] 1.2.2 Create `map-mockup-pt-BR.html` with Portuguese labels
    - [ ] 1.2.3 Leaflet map with mock charging point markers
    - [ ] 1.2.4 Marker color coding: green (available) / yellow (uncertain) / red (unavailable)
    - [ ] 1.2.5 Bottom navigation bar with 4 tabs: Map / Check-ins / Reports / Settings
    - [ ] 1.2.6 FAB for connector filter (with badge count)
    - [ ] 1.2.7 FAB for "my location"
    - [ ] 1.2.8 Online/offline connectivity indicator in header
    - [ ] 1.2.9 Simulate marker click → opens detail bottom sheet
    - [ ] 1.2.10 Simulate FAB filter click → opens filter bottom sheet
    - [ ] 1.2.11 Logout button consistent with web app styling
    - [ ] 1.2.12 Adapt web flash messages to Android-style toasts
    - **Screenshot**: `mockups-png/map-mockup-pt-BR.png` | `mockups-png/map-mockup-en.png`
    - **Android impl**: `MapScreen.kt` + `MapViewModel.kt` + `OpenRouteService` SDK + `LocationTracker`

  - [ ] 1.3 Connector filter bottom sheet mockup
    - [ ] 1.3.1 Create `filter-mockup.html` with Android bottom sheet pattern
    - [ ] 1.3.2 Slide-up animation matching Material Design
    - [ ] 1.3.3 Header "Filtrar por Tipo de Conector" / "Filter by Connector Type"
    - [ ] 1.3.4 Six checkboxes: Type 1 (J1772), Type 2 (Mennekes), CCS (Combo), CHAdeMO, Tesla, GB/T
    - [ ] 1.3.5 "Limpar Filtros" / "Clear Filters" button
    - [ ] 1.3.6 "Aplicar Filtros" / "Apply Filters" primary button
    - [ ] 1.3.7 Filter count badge updates dynamically with selection
    - [ ] 1.3.8 Close (X) returns to map
    - **Screenshot**: `mockups-png/filter-mockup-pt-BR.png` | `mockups-png/filter-mockup-en.png`
    - **Android impl**: `ConnectorFilterBottomSheet.kt` + `ConnectorFilterViewModel.kt` + SharedPreferences persistence

  - [ ] 1.4 Charging point detail panel mockup
    - [ ] 1.4.1 Create `detail-mockup.html` with slide-in panel
    - [ ] 1.4.2 Point name and address in header
    - [ ] 1.4.3 Reliability badge: green >70% / yellow 40-70% / red <40% / gray "dados insuficientes"
    - [ ] 1.4.4 Distance display ("1.4 km" or "15 km")
    - [ ] 1.4.5 Connector types list with icons
    - [ ] 1.4.6 Power rating and availability status
    - [ ] 1.4.7 Usage metrics: last check-in, frequency, trend
    - [ ] 1.4.8 Action buttons: Check-in (primary), Feedback, Report Problem, Navigate, Share
    - [ ] 1.4.9 Close (X) returns to map
    - **Screenshot**: `mockups-png/detail-mockup-pt-BR.png` | `mockups-png/detail-mockup-en.png`
    - **Android impl**: `DetailBottomSheet.kt` + `ChargingPointViewModel.kt` + reliability score calculation

  - [ ] 1.5 Feedback form mockup
    - [ ] 1.5.1 Create `feedback-mockup.html` as modal form
    - [ ] 1.5.2 Radio buttons: "Funcionando" / "Working" (default) and "Problema" / "Problem"
    - [ ] 1.5.3 Conditional problem type dropdown (only when "Problem" selected): Quebrado, Ocupado, Acesso, Pagamento, Cabo, Lento, Outro
    - [ ] 1.5.4 Comment textarea, 500-char limit with live counter
    - [ ] 1.5.5 Validation: problem type required if "Problem" selected; Submit disabled until valid
    - [ ] 1.5.6 "Cancelar" / "Cancel" and "Enviar" / "Submit" buttons
    - [ ] 1.5.7 Confirmation toast on success
    - **Screenshot**: `mockups-png/feedback-mockup-pt-BR.png` | `mockups-png/feedback-mockup-en.png`
    - **Android impl**: `FeedbackFormSheet.kt` + `FeedbackViewModel.kt` + `FeedbackRepository` with offline sync queue

  - [ ] 1.6 Check-in active session mockup
    - [ ] 1.6.1 Create `checkin-mockup.html` for active session screen
    - [ ] 1.6.2 Point name and address displayed
    - [ ] 1.6.3 Live duration counter HH:MM:SS (simulated with JS `setInterval`)
    - [ ] 1.6.4 Optional notes textarea, 200-char limit with counter
    - [ ] 1.6.5 "Finalizar Check-in" / "Check-out" primary button
    - [ ] 1.6.6 "Cancelar" / "Cancel Check-in" secondary button with confirmation
    - [ ] 1.6.7 Link to check-in history
    - **Screenshot**: `mockups-png/checkin-mockup-pt-BR.png` | `mockups-png/checkin-mockup-en.png`
    - **Android impl**: `CheckInScreen.kt` + `CheckInViewModel.kt` + `CheckInRepository` + Room `CheckInEntity`

  - [ ] 1.7 Check-in history mockup
    - [ ] 1.7.1 Create `checkin-history-mockup.html` with paginated list
    - [ ] 1.7.2 Header "Meus Check-ins" / "My Check-ins"
    - [ ] 1.7.3 10-15 mock entries: point name, date/time, duration, notes
    - [ ] 1.7.4 Pagination controls Previous/Next
    - [ ] 1.7.5 Date filter (non-functional placeholder)
    - [ ] 1.7.6 Empty state "Nenhum check-in ainda" / "No check-ins yet"
    - [ ] 1.7.7 Responsive list layout for mobile
    - **Screenshot**: `mockups-png/checkin-history-mockup-pt-BR.png` | `mockups-png/checkin-history-mockup-en.png`
    - **Android impl**: `CheckInHistoryScreen.kt` + `CheckInHistoryViewModel.kt` + Room pagination (Paging 3)

  - [ ] 1.8 Reports screen mockup
    - [ ] 1.8.1 Create `reports-mockup.html`
    - [ ] 1.8.2 Report list: point name, type, description snippet, status badge, date
    - [ ] 1.8.3 Status badges: Pendente/gray, Revisado/yellow, Resolvido/green, Rejeitado/red
    - [ ] 1.8.4 FAB "Novo Relatório" / "New Report"
    - [ ] 1.8.5 Link each entry to detail view
    - [ ] 1.8.6 Navigation to/from Map screen
    - **Screenshot**: `mockups-png/reports-mockup-pt-BR.png` | `mockups-png/reports-mockup-en.png`
    - **Android impl**: `ReportsScreen.kt` + `ReportsViewModel.kt` + `ReportRepository` + `InconsistencyReportEntity`

  - [ ] 1.9 Settings screen mockup
    - [ ] 1.9.1 Create `settings-mockup.html`
    - [ ] 1.9.2 Language section: radio "Português" / "English"
    - [ ] 1.9.3 Distance unit: radio "Quilômetros (km)" / "Milhas (mi)"
    - [ ] 1.9.4 Navigation app: radio "Google Maps" / "Waze" / "OpenStreetMap"
    - [ ] 1.9.5 Account: "Alterar Senha" / "Change Password" + "Sair" / "Logout"
    - [ ] 1.9.6 About section: app version, privacy policy, terms of service
    - [ ] 1.9.7 "Salvar" / "Save" button with confirmation toast
    - **Screenshot**: `mockups-png/settings-mockup-pt-BR.png` | `mockups-png/settings-mockup-en.png`
    - **Android impl**: `SettingsScreen.kt` + `SettingsViewModel.kt` + `SettingsRepository` (DataStore)

  - [ ] 1.10 Interactive prototype navigation index
    - [ ] 1.10.1 Create `index.html` linking all 9 screens
    - [ ] 1.10.2 Language toggle PT-BR/EN on all screens
    - [ ] 1.10.3 Navigation flows: Login → Map → Filter / Detail → Feedback / Check-in → Reports → Settings
    - [ ] 1.10.4 Responsive for desktop, tablet, mobile
    - [ ] 1.10.5 `README.md` with screen flow documentation
    - **Screenshot**: `mockups-png/index-pt-BR.png` | `mockups-png/index-en.png`

  - [ ] 1.11 Generate PNG screenshots
    - [ ] 1.11.1 Run `generate_screenshots.py` to capture all screens
    - [ ] 1.11.2 Verify all 18 PNG files exist in `mockups-png/`
    - [ ] 1.11.3 Review screenshots for visual issues
    - [ ] 1.11.4 Re-run for any screens with rendering problems
    - **Script**: `d:\POCS\elektra-app\.kiro\specs\android-app\generate_screenshots.py`

  - [ ] 1.12 Stakeholder review & approval
    - [ ] 1.12.1 Host mockups (local server or GitHub Pages)
    - [ ] 1.12.2 Create presentation with screenshots
    - [ ] 1.12.3 Demonstrate full journey: Login → Map → Filter → Detail → Feedback → Check-in
    - [ ] 1.12.4 Collect and document feedback in `feedback-log.md`
    - [ ] 1.12.5 Implement Round-1 changes
    - [ ] 1.12.6 Obtain final approval

- [ ] 2. Android Project Setup
  - [ ] 2.1 Create Android project with Jetpack Compose
    - [ ] 2.1.1 New project, minimum SDK 26 (Android 8)
    - [ ] 2.1.2 Configure Clean Architecture layers: `data`, `domain`, `presentation`
    - [ ] 2.1.3 Set up Hilt dependency injection
    - [ ] 2.1.4 Verify build and launch on emulator

  - [ ] 2.2 Configure build environments
    - [ ] 2.2.1 Create `debug` and `release` build variants
    - [ ] 2.2.2 Store `API_BASE_URL`, `DEBUG_MODE`, `SECURE_KEY` in `BuildConfig`
    - [ ] 2.2.3 Create `local.properties.template` for developers
    - [ ] 2.2.4 Confirm credentials never committed to git

  - [ ] 2.3 Set up Room database
    - [ ] 2.3.1 `ChargingPointEntity` with all required fields
    - [ ] 2.3.2 `ChargingPointDao` with CRUD + filter queries
    - [ ] 2.3.3 `FeedbackEntity`, `CheckInEntity`, `ReportEntity`
    - [ ] 2.3.4 `SyncQueueEntity` for offline operations
    - [ ] 2.3.5 Migration strategy with version bump

  - [ ] 2.4 Configure Retrofit API client
    - [ ] 2.4.1 API interfaces for all backend endpoints
    - [ ] 2.4.2 Auth interceptor (JWT Bearer token)
    - [ ] 2.4.3 Timeout (30 s connect, 60 s read) and retry policy
    - [ ] 2.4.4 Centralised error mapping to domain exceptions

  - [ ] 2.5 Set up WorkManager background sync
    - [ ] 2.5.1 `SyncWorker` for periodic sync every 15 minutes
    - [ ] 2.5.2 Network connectivity constraint
    - [ ] 2.5.3 Exponential backoff on failure

- [ ] 3. Core Feature Implementation
  - [ ] 3.1 Authentication module
    - [ ] 3.1.1 `LoginRequest`, `LoginResponse`, `UserDTO`
    - [ ] 3.1.2 `SessionManager` using Android Keystore for token storage
    - [ ] 3.1.3 `AuthRepository`: login / register / logout / token refresh
    - [ ] 3.1.4 `AuthViewModel` with `LoginUiState`
    - [ ] 3.1.5 JWT expiry validation
    - [ ] 3.1.6 Unit tests for login flow

  - [ ] 3.2 Charging points module
    - [ ] 3.2.1 `ChargingPointDTO` and API interface
    - [ ] 3.2.2 `ChargingPointsRepository` offline-first (cache → network)
    - [ ] 3.2.3 DTO ↔ Entity mappers
    - [ ] 3.2.4 `ChargingPointsViewModel` with `StateFlow`

  - [ ] 3.3 Map UI with OpenRouteService
    - [ ] 3.3.1 Integrate OpenRouteService map SDK
    - [ ] 3.3.2 `MapScreen` with charging point markers
    - [ ] 3.3.3 Marker colour-coding by availability
    - [ ] 3.3.4 FABs: filter (with badge) + my location
    - [ ] 3.3.5 Runtime location permission handling

  - [ ] 3.4 Connector filter
    - [ ] 3.4.1 `ConnectorFilterViewModel`
    - [ ] 3.4.2 `ConnectorFilterBottomSheet` Composable
    - [ ] 3.4.3 Filter badge on FAB
    - [ ] 3.4.4 Persist filter to SharedPreferences
    - [ ] 3.4.5 Combine filter `Flow` with charging points `Flow`

  - [ ] 3.5 Reliability indicator
    - [ ] 3.5.1 Add reliability fields to `ChargingPointEntity`
    - [ ] 3.5.2 `MarkerIconProvider` mapping score → colour
    - [ ] 3.5.3 Reliability badge in detail panel
    - [ ] 3.5.4 Property tests for score classification boundaries

  - [ ] 3.6 Distance calculation
    - [ ] 3.6.1 `DistanceCalculator` using Haversine formula
    - [ ] 3.6.2 `LocationTracker` with `FusedLocationProviderClient`
    - [ ] 3.6.3 `DistanceFormatter` (km / miles based on settings)
    - [ ] 3.6.4 Show distance on markers and detail panel

- [ ] 4. Feedback System
  - [ ] 4.1 Feedback submission
    - [ ] 4.1.1 `FeedbackRequest` DTO with problem type enum
    - [ ] 4.1.2 `FeedbackRepository` with offline sync queue
    - [ ] 4.1.3 `FeedbackViewModel`
    - [ ] 4.1.4 `FeedbackFormSheet` Composable (conditional dropdown)
    - [ ] 4.1.5 Validation: problem type required when type = Problem

  - [ ] 4.2 Check-in functionality
    - [ ] 4.2.1 `CheckInEntity` with start/end timestamps
    - [ ] 4.2.2 `CheckInRepository`
    - [ ] 4.2.3 `CheckInViewModel` with duration `StateFlow` (tick every second)
    - [ ] 4.2.4 `CheckInHistoryScreen` with Paging 3
    - [ ] 4.2.5 Check-in / check-out flow with confirmation dialog

  - [ ] 4.3 Inconsistency reports
    - [ ] 4.3.1 `InconsistencyReportEntity`
    - [ ] 4.3.2 `ReportRepository`
    - [ ] 4.3.3 `ReportFormSheet` Composable
    - [ ] 4.3.4 `MyReportsScreen` with colour-coded status badges
    - [ ] 4.3.5 Status colour mapping: Pending/gray, Reviewed/yellow, Resolved/green, Rejected/red

- [ ] 5. Settings & Multilingual
  - [ ] 5.1 Settings screen
    - [ ] 5.1.1 `SettingsRepository` backed by DataStore
    - [ ] 5.1.2 Language preference (PT / EN)
    - [ ] 5.1.3 Distance unit preference (km / miles)
    - [ ] 5.1.4 Navigation app preference (Google Maps / Waze / OSM)
    - [ ] 5.1.5 `SettingsScreen` Composable

  - [ ] 5.2 Multilingual support
    - [ ] 5.2.1 `res/values/strings.xml` (Portuguese — default)
    - [ ] 5.2.2 `res/values-en/strings.xml` (English)
    - [ ] 5.2.3 `LanguageManager` to switch locale at runtime without restart
    - [ ] 5.2.4 Verify all strings in both languages

- [ ] 6. Integration & Testing
  - [ ] 6.1 Wire all components
    - [ ] 6.1.1 Connect all repositories to ViewModels via Hilt
    - [ ] 6.1.2 Create Navigation Compose graph covering all screens
    - [ ] 6.1.3 Implement deep linking for direct screen access

  - [ ] 6.2 Write tests
    - [ ] 6.2.1 Unit tests for all ViewModels (mock repositories)
    - [ ] 6.2.2 Integration tests for login, map, check-in flows
    - [ ] 6.2.3 Property-based tests for reliability scoring and distance calculation
    - [ ] 6.2.4 Achieve >80% code coverage

- [ ] 7. Build & Release
  - [ ] 7.1 Build release APK
    - [ ] 7.1.1 Configure release signing keystore
    - [ ] 7.1.2 Enable R8 minification and obfuscation
    - [ ] 7.1.3 Build signed APK with `./gradlew assembleRelease`
    - [ ] 7.1.4 Verify with `zipalign` and `apksigner`

  - [ ] 7.2 Distribution package
    - [ ] 7.2.1 `build-info.txt` with version, build date, git SHA
    - [ ] 7.2.2 Release notes in Portuguese and English
    - [ ] 7.2.3 Installation guide (sideload via ADB and direct APK)
    - [ ] 7.2.4 QR code linking to APK download

  - [ ] 7.3 Device testing
    - [ ] 7.3.1 Install APK on physical devices covering API 26, 30, 34
    - [ ] 7.3.2 Smoke-test all core features
    - [ ] 7.3.3 Verify offline mode (airplane mode test)
    - [ ] 7.3.4 Document any issues found

## Notes

- Mockups (Task 1) must be approved before implementation (Task 2) begins
- All UI follows Material Design 3 guidelines
- Offline-first: data is always read from Room cache; background sync updates it
- Credentials must never be committed to git (use `local.properties`)
- Screenshot convention: `{screen}-pt-BR.png` and `{screen}-en.png`
- Run `generate_screenshots.py` to regenerate PNGs after any mockup changes
