# Project Structure

## Repositories

| Role | Path |
|------|------|
| Backend (Flask) | `d:\POC_PipocaAgil\elektra` |
| Android app (Kotlin/Compose) | `C:\Users\Rodrigo\AndroidStudioProjects\Elektra` |

## Android App

- **Package name**: `com.pipocaagil.elektra`
- **Min SDK**: 26 (Android 8)
- **Compile SDK**: 36
- **Language**: Kotlin + Jetpack Compose
- **Build system**: Gradle with Kotlin DSL (`.kts`) + version catalog (`gradle/libs.versions.toml`)
- **Architecture**: Clean Architecture — `data`, `domain`, `presentation` packages
- **DI**: Hilt 2.51.1
- **IDE**: Android Studio (project opened from `C:\Users\Rodrigo\AndroidStudioProjects\Elektra`)

### Build warnings (non-blocking, to fix later)

- New Minor Gradle Version Available — update when convenient
- `android.builtInKotlin=false` is deprecated — remove from `gradle.properties`
- `android.newDsl=false` is deprecated — remove from `gradle.properties`
- `applicationVariants` is obsolete → replace with `AndroidComponentsExtension`
- `testVariants` is obsolete → replace with `AndroidComponentsExtension`
- `unitTestVariants` is obsolete → replace with `AndroidComponentsExtension`

## Backend (Flask)

- **Venv**: `d:\POC_PipocaAgil\elektra\venv`
- **Run with ngrok**: `venv\Scripts\python.exe run_with_ngrok.py`
- **Static ngrok domain**: `yuriko-nardine-intercolonially.ngrok-free.dev` (permanent, free tier)
- **ngrok token**: configured in `data/credentials/ngrok_autotoken.py` (ends in `QuF9`)
- **Run screenshot script**: `d:\POC_PipocaAgil\elektra\venv\Scripts\python.exe kiro_specs\android-app\generate_screenshots.py`
- **Mockups**: `d:\POC_PipocaAgil\elektra\kiro_specs\android-app\mockups\`
- **Screenshots**: `d:\POC_PipocaAgil\elektra\kiro_specs\android-app\mockups-png\`

## Spec / Tasks

- `d:\POC_PipocaAgil\elektra\kiro_specs\android-app\tasks.md`
