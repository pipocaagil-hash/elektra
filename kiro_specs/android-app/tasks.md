# Implementation Plan: Android App for EV Charging Network

## Android Project Location

- **Android Studio project**: `C:\Users\Rodrigo\AndroidStudioProjects\Elektra`
- **Package name**: `com.pipocaagil.elektra`
- **Backend / Flask project**: `d:\POC_PipocaAgil\elektra`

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

- [x] 1. Mockups & Stakeholder Approval
  - [x] 1.1 Login screen mockup
    - [x] 1.1.1 Create `login-mockup.html` based on web app `login.html`
    - [x] 1.1.2 Email and password fields with validation hints
    - [x] 1.1.3 "Forgot password" link
    - [x] 1.1.4 Language toggle PT/EN in header
    - [x] 1.1.5 Error state (invalid credentials) shown
    - [ ] 1.1.6 Loading spinner while authenticating
    - [x] 1.1.7 Link to Register screen
    - **Screenshot**: `mockups-png/login-mockup-en.png` ✅
    - **Android impl**: `LoginScreen.kt` (Compose) + `AuthViewModel.kt` + `SessionManager` (Keystore)

  - [x] 1.2 Map screen mockup
    - [x] 1.2.1 Create `map-mockup.html` based on web app `map_view.html`
    - [x] 1.2.2 Leaflet map with mock charging point markers
    - [x] 1.2.3 Marker color coding: green (available) / yellow (uncertain) / red (unavailable)
    - [x] 1.2.4 Bottom navigation bar with 4 tabs: Map / Check-ins / Reports / Settings
    - [x] 1.2.5 FAB for connector filter (with badge count)
    - [x] 1.2.6 FAB for "my location"
    - [x] 1.2.7 Online/offline connectivity indicator in header
    - [x] 1.2.8 Simulate marker click → opens detail bottom sheet
    - [x] 1.2.9 Simulate FAB filter click → opens filter bottom sheet
    - [x] 1.2.10 Logout button consistent with web app styling
    - [x] 1.2.11 Adapt web flash messages to Android-style toasts
    - **Screenshot**: `mockups-png/map-mockup-en.png` ✅
    - **Android impl**: `MapScreen.kt` + `MapViewModel.kt` + `OpenRouteService` SDK + `LocationTracker`

  - [x] 1.3 Connector filter bottom sheet mockup
    - [x] 1.3.1 Create `filter-mockup.html` with Android bottom sheet pattern
    - [x] 1.3.2 Slide-up animation matching Material Design
    - [x] 1.3.3 Header "Filter by Connector Type"
    - [x] 1.3.4 Six checkboxes: Type 1 (J1772), Type 2 (Mennekes), CCS (Combo), CHAdeMO, Tesla, GB/T
    - [x] 1.3.5 "Clear Filters" button
    - [x] 1.3.6 "Apply Filters" primary button
    - [x] 1.3.7 Filter count badge updates dynamically with selection
    - [x] 1.3.8 Close (X) returns to map
    - **Screenshot**: `mockups-png/filter-mockup-en.png` ✅
    - **Android impl**: `ConnectorFilterBottomSheet.kt` + `ConnectorFilterViewModel.kt` + SharedPreferences persistence

  - [x] 1.4 Charging point detail panel mockup
    - [x] 1.4.1 Create `detail-mockup.html` with slide-in panel
    - [x] 1.4.2 Point name and address in header
    - [x] 1.4.3 Reliability badge: green >70% / yellow 40-70% / red <40% / gray "insufficient data"
    - [x] 1.4.4 Distance display ("1.4 km" or "15 km")
    - [x] 1.4.5 Connector types list with icons
    - [x] 1.4.6 Power rating and availability status
    - [x] 1.4.7 Usage metrics: last check-in, frequency, trend
    - [x] 1.4.8 Action buttons: Check-in (primary), Feedback, Report Problem, Navigate, Share
    - [x] 1.4.9 Close (X) returns to map
    - **Screenshot**: `mockups-png/detail-mockup-en.png` ✅
    - **Android impl**: `DetailBottomSheet.kt` + `ChargingPointViewModel.kt` + reliability score calculation

  - [x] 1.5 Feedback form mockup
    - [x] 1.5.1 Create `feedback-mockup.html` as modal form
    - [x] 1.5.2 Radio buttons: "Working" (default) and "Problem"
    - [x] 1.5.3 Conditional problem type dropdown (only when "Problem" selected): Broken, Occupied, Access, Payment, Cable, Slow, Other
    - [x] 1.5.4 Comment textarea, 500-char limit with live counter
    - [x] 1.5.5 Validation: problem type required if "Problem" selected; Submit disabled until valid
    - [x] 1.5.6 "Cancel" and "Submit" buttons
    - [x] 1.5.7 Confirmation toast on success
    - **Screenshot**: `mockups-png/feedback-mockup-en.png` ✅
    - **Android impl**: `FeedbackFormSheet.kt` + `FeedbackViewModel.kt` + `FeedbackRepository` with offline sync queue

  - [x] 1.6 Check-in active session mockup
    - [x] 1.6.1 Create `checkin-mockup.html` for active session screen
    - [x] 1.6.2 Point name and address displayed
    - [x] 1.6.3 Live duration counter HH:MM:SS (simulated with JS `setInterval`)
    - [x] 1.6.4 Optional notes textarea, 200-char limit with counter
    - [x] 1.6.5 "Check-out" primary button
    - [x] 1.6.6 "Cancel Check-in" secondary button with confirmation
    - [ ] 1.6.7 Link to check-in history
    - **Screenshot**: `mockups-png/checkin-mockup-en.png` ✅
    - **Android impl**: `CheckInScreen.kt` + `CheckInViewModel.kt` + `CheckInRepository` + Room `CheckInEntity`

  - [x] 1.7 Check-in history mockup
    - [x] 1.7.1 Create `checkin-history-mockup.html` with paginated list
    - [x] 1.7.2 Header "My Check-ins"
    - [x] 1.7.3 10-15 mock entries: point name, date/time, duration, notes
    - [x] 1.7.4 Pagination controls Previous/Next
    - [x] 1.7.5 Date filter (non-functional placeholder)
    - [x] 1.7.6 Empty state "No check-ins yet"
    - [x] 1.7.7 Responsive list layout for mobile
    - **Screenshot**: `mockups-png/checkin-history-mockup-en.png`
    - **Android impl**: `CheckInHistoryScreen.kt` + `CheckInHistoryViewModel.kt` + Room pagination (Paging 3)

  - [x] 1.8 Reports screen mockup
    - [x] 1.8.1 Create `reports-mockup.html`
    - [x] 1.8.2 Report list: point name, type, description snippet, status badge, date
    - [x] 1.8.3 Status badges: Pending/gray, Reviewed/yellow, Resolved/green, Rejected/red
    - [x] 1.8.4 FAB "New Report"
    - [x] 1.8.5 Link each entry to detail view
    - [x] 1.8.6 Navigation to/from Map screen
    - **Screenshot**: `mockups-png/reports-mockup-en.png` ✅
    - **Android impl**: `ReportsScreen.kt` + `ReportsViewModel.kt` + `ReportRepository` + `InconsistencyReportEntity`

  - [x] 1.9 Settings screen mockup
    - [x] 1.9.1 Create `settings-mockup.html`
    - [x] 1.9.2 Language section: radio "Português" / "English"
    - [x] 1.9.3 Distance unit: radio "Kilometers (km)" / "Miles (mi)"
    - [x] 1.9.4 Navigation app: radio "Google Maps" / "Waze" / "OpenStreetMap"
    - [x] 1.9.5 Account: "Change Password" + "Logout"
    - [ ] 1.9.6 About section: app version, privacy policy, terms of service
    - [ ] 1.9.7 "Save" button with confirmation toast
    - **Screenshot**: `mockups-png/settings-mockup-en.png` ✅
    - **Android impl**: `SettingsScreen.kt` + `SettingsViewModel.kt` + `SettingsRepository` (DataStore)

  - [x] 1.10 Interactive prototype navigation index
    - [x] 1.10.1 Create `index.html` linking all 9 screens
    - [x] 1.10.2 Navigation flows: Login → Map → Filter / Detail → Feedback / Check-in → Reports → Settings
    - [x] 1.10.3 Responsive for desktop, tablet, mobile
    - [x] 1.10.4 `README.md` with screen flow documentation
    - **Screenshot**: `mockups-png/index-en.png` ✅

  - [x] 1.11 Generate PNG screenshots
    - [x] 1.11.1 Run `generate_screenshots.py` to capture all English screens
    - [ ] 1.11.2 Verify all 9 `-en.png` files exist in `mockups-png/` — `checkin-history-mockup-en.png` missing
    - [x] 1.11.3 Review screenshots for visual issues
    - [ ] 1.11.4 Re-run for any screens with rendering problems
    - **Script**: `d:\POC_PipocaAgil\elektra\kiro_specs\android-app\generate_screenshots.py`
    - **Run with**: `d:\POC_PipocaAgil\elektra\venv\Scripts\python.exe kiro_specs\android-app\generate_screenshots.py`

  - [ ] 1.12 *(optional)* Translate mockups to Portuguese (pt-BR)
    - [ ] 1.12.1 Copy each `*-mockup.html` to `*-mockup-pt-BR.html` (keep originals intact)
    - [ ] 1.12.2 Translate all visible UI labels, placeholders, button text, and toasts in each copy
    - [ ] 1.12.3 `login-mockup-pt-BR.html`: "Forgot password" → "Esqueci minha senha", etc.
    - [ ] 1.12.4 `map-mockup-pt-BR.html`: navigation tabs, toasts, logout label
    - [ ] 1.12.5 `filter-mockup-pt-BR.html`: "Filter by Connector Type" → "Filtrar por Tipo de Conector", buttons
    - [ ] 1.12.6 `detail-mockup-pt-BR.html`: labels, action buttons, reliability badge text
    - [ ] 1.12.7 `feedback-mockup-pt-BR.html`: radio options, dropdown values, buttons
    - [ ] 1.12.8 `checkin-mockup-pt-BR.html`: buttons and labels
    - [ ] 1.12.9 `checkin-history-mockup-pt-BR.html`: header, empty state, pagination
    - [ ] 1.12.10 `reports-mockup-pt-BR.html`: status badges, FAB label
    - [ ] 1.12.11 `settings-mockup-pt-BR.html`: all section labels, options, buttons
    - [ ] 1.12.12 `index-pt-BR.html`: navigation index with all pt-BR links
    - [ ] 1.12.13 Run `generate_screenshots.py` to capture pt-BR screenshots
    - [ ] 1.12.14 Verify all 9 `-pt-BR.png` files exist in `mockups-png/`
    - **Output**: `*-pt-BR.html` files alongside originals; `mockups-png/*-pt-BR.png` screenshots
    - **Run with**: `d:\POC_PipocaAgil\elektra\venv\Scripts\python.exe kiro_specs\android-app\generate_screenshots.py`

  - [ ] 1.13 *(optional)* Stakeholder review & approval
    - [ ] 1.13.1 Host mockups (local server or GitHub Pages)
    - [ ] 1.13.2 Create presentation with screenshots
    - [ ] 1.13.3 Demonstrate full journey: Login → Map → Filter → Detail → Feedback → Check-in
    - [ ] 1.13.4 Collect and document feedback in `feedback-log.md`
    - [ ] 1.13.5 Implement Round-1 changes
    - [ ] 1.13.6 Obtain final approval

- [ ] 2. Android Project Setup
  - [x] 2.1 Create Android project with Jetpack Compose
    - [x] 2.1.1 New project, minimum SDK 26 (Android 8)
    - [x] 2.1.2 Configure Clean Architecture layers: `data`, `domain`, `presentation`
    - [x] 2.1.3 Set up Hilt dependency injection
    - [x] 2.1.4 Verify build and launch on emulator

  - [x] 2.2 Configure build environments
    - [x] 2.2.1 Create `debug` and `release` build variants
    - [x] 2.2.2 Store `API_BASE_URL`, `DEBUG_MODE` in `BuildConfig`
    - [x] 2.2.3 Create `local.properties.template` for developers
    - [x] 2.2.4 Confirm credentials never committed to git

  - [x] 2.3 Set up Room database
    - [x] 2.3.1 `ChargingPointEntity` with all required fields
    - [x] 2.3.2 `ChargingPointDao` with CRUD + filter queries
    - [x] 2.3.3 `FeedbackEntity`, `CheckInEntity`, `ReportEntity`
    - [x] 2.3.4 `SyncQueueEntity` for offline operations
    - [ ] 2.3.5 Migration strategy with version bump

  - [x] 2.4 Configure Retrofit API client
    - [x] 2.4.1 API interfaces for all backend endpoints
    - [x] 2.4.2 Auth interceptor (JWT Bearer token)
    - [x] 2.4.3 Timeout (30 s connect, 60 s read) and retry policy
    - [x] 2.4.4 Centralised error mapping to domain exceptions

  - [x] 2.5 Set up WorkManager background sync
    - [x] 2.5.1 `SyncWorker` for periodic sync every 15 minutes
    - [x] 2.5.2 Network connectivity constraint
    - [x] 2.5.3 Exponential backoff on failure

  - [ ] 2.7 *(optional)* Fix Android Studio inspection warnings
    - [ ] 2.7.1 Android Lint: Correctness — 21 warnings (highest priority, may affect runtime)
    - [ ] 2.7.2 Kotlin — 14 warnings
    - [ ] 2.7.3 Android Lint: Performance — 7 warnings
    - [ ] 2.7.4 JVM languages — 4 warnings
    - [ ] 2.7.5 Gradle — 1 warning
    - [ ] 2.7.6 Java — 1 warning
    - [ ] 2.7.7 XML — 1 warning
    - [ ] 2.7.8 Markdown — 31 warnings, 3 weak warnings (low priority)
    - [ ] 2.7.9 Proofreading — 1 grammar error, 21 typos (low priority)
    - **Note**: Run Analyze → Inspect Code to see full details per category
    - [ ] 2.6.1 Remove `android.builtInKotlin=false` from `gradle.properties`
    - [ ] 2.6.2 Remove `android.newDsl=false` from `gradle.properties`
    - [ ] 2.6.3 Replace `applicationVariants` / `testVariants` / `unitTestVariants` usages with `AndroidComponentsExtension`
    - [ ] 2.6.4 Update Gradle wrapper to latest minor version
    - [ ] 2.6.5 Test if it works, if not, roll back to the working version.

  - [ ] 2.7 *(optional)* Fix Android Studio inspection warnings
    - [x] 2.7.1 🔴 `AndroidManifest.xml` — removed redundant `android:label` on `<activity>` and unused `xmlns:tools` namespace
    - [x] 2.7.2 🔴 `colors.xml` — deleted all 7 unused default colors
    - [x] 2.7.3 🔴 `Theme.kt` — removed unused `import android.app.Activity`
    - [ ] 2.7.4 🟡 Update library versions in `libs.versions.toml` (see details doc — careful with Retrofit 3.x / OkHttp 5.x major bumps)
    - [ ] 2.7.5 🟡 Update Gradle wrapper to 9.6.1
    - [ ] 2.7.6 🟡 Add `SyncWorker` to lint baseline (unused declaration false positive)
    - [ ] 2.7.7 🟢 Kotlin unused symbols — will resolve naturally as Tasks 3+ are implemented
    - [ ] 2.7.8 🟢 JVM `@Incubating` warnings in `settings.gradle.kts` — not our code
    - [ ] 2.7.9 🟢 Fix README.md tables and cross-repo path references after project stabilises
    - [ ] 2.7.10 🟢 Add domain words to custom dictionary (proofreading typos)
    - **Details**: `d:\POC_PipocaAgil\elektra\docs\android_inspection_warnings.md`

- [ ] 3. Core Feature Implementation
  - [x] 3.1 Authentication module
    - [x] 3.1.1 `LoginRequest`, `LoginResponse`, `UserDTO`
    - [x] 3.1.2 `SessionManager` using Android Keystore for token storage
    - [x] 3.1.3 `AuthRepository`: login / logout
    - [x] 3.1.4 `AuthViewModel` with `LoginUiState`
    - [ ] 3.1.5 *(optional)* JWT expiry validation
    - [ ] 3.1.6 *(optional)* Unit tests for login flow

  - [x] 3.2 Charging points module
    - [x] 3.2.1 `ChargingPointDTO` and API interface
    - [x] 3.2.2 `ChargingPointsRepository` offline-first (cache → network)
    - [x] 3.2.3 DTO ↔ Entity mappers
    - [x] 3.2.4 `ChargingPointsViewModel` with `StateFlow`

  - [x] 3.3 Map UI with OSMDroid
    - [x] 3.3.1 Add OSMDroid dependency + `material-icons-extended` (fixed by Android Studio AI)
    - [x] 3.3.2 `MapScreen` with OSMDroid `MapView` via `AndroidView`
    - [x] 3.3.3 Charging point markers with color-coding by reliability score
    - [x] 3.3.4 FABs: filter (with badge) + my location + refresh
    - [x] 3.3.5 Runtime location permission + GPS check
      - [x] Request `ACCESS_FINE_LOCATION` permission on startup via accompanist-permissions
      - [x] Check if GPS (location provider) is enabled on device
      - [x] If GPS disabled → show dialog prompting user to enable it (deep-link to Settings)
      - [x] If permission denied → show rationale and disable "My Location" FAB
      - [x] Center map on user's current location when permission granted
      - [x] Show "My Location" marker on map
    - [ ] *(optional)* Replace `Color.parseColor()` with KTX `String.toColorInt()` in marker helpers
    - [ ] *(optional)* Remove unused `context` param from `updateMarkers` when using drawable resources
    - **Build log**: `d:\POC_PipocaAgil\elektra\docs\android_build_log.md`
    - **⏸ PAUSE HERE** — Sync + Run on emulator before continuing to 3.4

  - [ ] 3.4 Connector filter
    - [ ] 3.4.1 `ConnectorFilterViewModel`
    - [ ] 3.4.2 `ConnectorFilterBottomSheet` Composable
    - [ ] 3.4.3 Filter badge on FAB
    - [ ] 3.4.4 Persist filter to SharedPreferences
    - [ ] 3.4.5 Combine filter `Flow` with charging points `Flow`
    - **⏸ PAUSE HERE** — test on emulator before continuing to 3.5

  - [ ] 3.5 Reliability indicator
    - [ ] 3.5.1 Add reliability fields to `ChargingPointEntity`
    - [ ] 3.5.2 `MarkerIconProvider` mapping score → colour
    - [ ] 3.5.3 Reliability badge in detail panel
    - [ ] 3.5.4 Property tests for score classification boundaries
    - **⏸ PAUSE HERE** — test on emulator before continuing to 3.6

  - [ ] 3.6 Distance calculation
    - [ ] 3.6.1 `DistanceCalculator` using Haversine formula
    - [ ] 3.6.2 `LocationTracker` with `FusedLocationProviderClient`
    - [ ] 3.6.3 `DistanceFormatter` (km / miles based on settings)
    - [ ] 3.6.4 Show distance on markers and detail panel
    - **⏸ PAUSE HERE** — test on emulator before continuing to 4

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
- Screenshot convention: English mocks use `{screen}-en.png`; Portuguese copies use `{screen}-pt-BR.html` and `{screen}-pt-BR.png` — originals are never overwritten
- Run `generate_screenshots.py` to regenerate PNGs after any mockup changes — use `d:\POC_PipocaAgil\elektra\venv\Scripts\python.exe kiro_specs\android-app\generate_screenshots.py` from the project root
