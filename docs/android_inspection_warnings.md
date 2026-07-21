# Android Studio Inspection Warnings — Elektra Project

Captured: 2026-07-21 | Profile: Project Default | Total: 80 warnings, 3 weak warnings, 1 grammar error, 21 typos

---

## 1. Android Lint: Correctness — 21 warnings

### 1.1 Newer Library Versions Available — 8 warnings (`libs.versions.toml`)

| Library | Current | Available |
|---------|---------|-----------|
| `org.jetbrains.kotlin.android` | 2.2.10 | **2.4.10** |
| `org.jetbrains.kotlin.plugin.compose` | 2.2.10 | **2.4.10** |
| `com.squareup.retrofit2:converter-moshi` | 2.11.0 | **3.0.0** |
| `com.squareup.retrofit2:retrofit` | 2.11.0 | **3.0.0** |
| `com.squareup.okhttp3:logging-interceptor` | 4.12.0 | **5.4.0** |
| `com.squareup.okhttp3:okhttp` | 4.12.0 | **5.4.0** |
| `com.squareup.moshi:moshi-kotlin` | 1.15.1 | **1.15.2** |
| `com.squareup.moshi:moshi-kotlin-codegen` | 1.15.1 | **1.15.2** |

> **Note:** Retrofit 3.x and OkHttp 5.x are major version bumps — check breaking changes before updating.

### 1.2 Obsolete Android Gradle Plugin Version — 1 warning (`gradle-wrapper.properties`)

- A newer version of Gradle than **9.5.0** is available: **9.6.1**

### 1.3 Obsolete Gradle Dependency — 10 warnings

- `build.gradle.kts` — 1 warning (details not expanded)
- `libs.versions.toml` — 9 warnings (details not expanded)

### 1.4 Redundant label on activity — 1 warning (`AndroidManifest.xml`)

- `AndroidManifest.xml`: Redundant `android:label` on `<activity>` — can be removed (already set on `<application>`)

### 1.5 Target SDK not targeting latest version — 1 warning (`build.gradle.kts`)

- `targetSdk` is not targeting the latest versions of Android; compatibility modes may apply.

---

## 2. Android Lint: Performance — 7 warnings

### 2.1 Unused resources — 7 warnings (`res/values/colors.xml`)

| Resource | Status |
|----------|--------|
| `R.color.purple_200` | Unused |
| `R.color.purple_500` | Unused |
| `R.color.purple_700` | Unused |
| `R.color.teal_200` | Unused |
| `R.color.teal_700` | Unused |
| `R.color.black` | Unused |
| `R.color.white` | Unused |

> These are Android Studio default colors — safe to delete since Material3 / Compose doesn't use them.

---

## 3. Gradle — 1 warning

### 3.1 Latest Gradle minor version (`gradle-wrapper.properties`)

- A newer minor version of Gradle is available.

---

## 4. JVM Languages — 4 warnings

### 4.1 Unstable API Usage — 4 warnings (`settings.gradle.kts`)

| Warning |
|---------|
| `getRepositoriesMode()` is marked unstable with `@Incubating` |
| `org.gradle.api.initialization.resolve.RepositoriesMode` is marked unstable with `@Incubating` |
| `FAIL_ON_PROJECT_REPOS` is declared in unstable enum marked with `@Incubating` |
| `repositories(org.gradle.api.Action<? super org.gradle.api.artifacts.dsl.RepositoryHandler>)` is marked unstable with `@Incubating` |

> These come from the Gradle `dependencyResolutionManagement` block — not code we own. Low priority.

---

## 5. Java — 1 warning

### 5.1 Declaration redundancy (`SyncWorker`)

- `SyncWorker` — unused declaration (via Entry Points analysis)

> Expected at this stage — `SyncWorker` is registered via WorkManager, not called directly. Lint doesn't detect WorkManager entry points automatically. Suppress with `@SuppressLint` or add to lint baseline.

---

## 6. Kotlin — 14 warnings

### 6.1 Unused import directive — 1 warning (`Theme.kt`)

- Unused import directive in `Theme.kt`

### 6.2 Unused symbol — 13 warnings

| Class | Unused symbols |
|-------|----------------|
| `ElektraApi` | `login`, `getMe`, `getChargingPoints`, `getChargingPoint`, `getReports` |
| `NetworkModule` | `NetworkModule` object, `provideMoshi`, `provideOkHttpClient`, `provideRetrofit`, `provideElektraApi` |
| `SyncWorker` | `syncQueueDao` property |
| `WorkerModule` | `WorkerModule` object, `provideWorkManagerConfiguration` |

> All expected at this stage — these are scaffolding code not yet wired to ViewModels/repositories. Will be resolved in Task 3+.

---

## 7. Markdown — 31 warnings, 3 weak warnings (`README.md`)

### 7.1 Incorrect table formatting — 3 weak warnings

- 3 tables in `README.md` are not correctly formatted (likely missing alignment row or extra whitespace)

### 7.2 Unresolved file references — 31 warnings

All paths reference files outside the Android project root (they are in `d:\POC_PipocaAgil\elektra\...`) which Android Studio can't resolve from `C:\Users\Rodrigo\AndroidStudioProjects\Elektra`.

| Unresolved references |
|-----------------------|
| `POC_PipocaAgil/elektra/kiro_specs/android-app/mockups-png/login-mockup-pt-BR.png` |
| `POC_PipocaAgil/elektra/kiro_specs/android-app/mockups-png/map-mockup-pt-BR.png` |
| `POC_PipocaAgil/elektra/kiro_specs/android-app/mockups-png/detail-mockup-pt-BR.png` |
| `POC_PipocaAgil/elektra/kiro_specs/android-app/mockups-png/checkin-history-mockup-pt-BR.png` |
| `POC_PipocaAgil/elektra/kiro_specs/android-app/future_features.md` |
| (+ 26 more directory/file references in same pattern) |

> These are cross-repo references in README.md — not fixable from within the Android project. Options: use absolute paths, move README out of Android project, or suppress.

---

## 8. Proofreading — 1 grammar error, 21 typos

### 8.1 Grammar — 1 error (`build.gradle.kts`)

- "This word is normally spelled as one." (likely `buildConfig` or similar compound word)

### 8.2 Spelling — 21 typos

| File | Count |
|------|-------|
| `ChargingPointDto.kt` | 2 typos |
| `ChargingPointEntity.kt` | 2 typos |
| `CheckInEntity.kt` | 1 typo |
| `gradle-daemon-jvm.properties` | 5 typos |
| `gradlew.bat` | 6 typos |
| `README.md` | 2 typos |
| `SyncQueueEntity.kt` | 1 typo |
| `Theme.kt` | 2 typos |

> Most are domain-specific words (e.g. `checkin`, `moshi`, `okhttp`) not in the IDE dictionary. Add them to the custom dictionary or suppress.

---

## 9. XML — 1 warning

### 9.1 Unused schema declaration (`AndroidManifest.xml`)

- Namespace declaration is never used (likely `xmlns:tools` declared but no `tools:` attribute used in the file)

---

## Priority Guide

| Priority | Category | Action |
|----------|----------|--------|
| 🔴 Fix now | Lint Correctness 1.4 | Remove redundant label from `AndroidManifest.xml` |
| 🔴 Fix now | Lint Correctness 1.5 | Update `targetSdk` if new stable SDK is available |
| 🔴 Fix now | Performance 2.1 | Delete unused colors from `colors.xml` |
| 🔴 Fix now | XML 9.1 | Remove unused namespace from `AndroidManifest.xml` |
| 🔴 Fix now | Kotlin 6.1 | Remove unused import in `Theme.kt` |
| 🟡 Soon | Lint Correctness 1.1 | Update library versions (carefully for major bumps) |
| 🟡 Soon | Lint Correctness 1.2 | Update Gradle wrapper to 9.6.1 |
| 🟡 Soon | Java 5.1 | Add `SyncWorker` to lint baseline or suppress |
| 🟢 Later | Kotlin 6.2 | Unused symbols — will resolve naturally as Tasks 3+ are implemented |
| 🟢 Later | JVM 4.1 | `@Incubating` warnings in `settings.gradle.kts` — not our code |
| 🟢 Later | Markdown 7.x | Fix README tables and paths after project stabilises |
| 🟢 Later | Proofreading 8.x | Add domain words to custom dictionary |
