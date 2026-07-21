# Android Build Log — Elektra

## Branch: `libraries-update`

---

## 2026-07-21 — Build errors & warnings fixed by Android Studio AI

### 🔴 Errors (fixed)

**File: `MapScreen.kt`**

| Line | Error |
|------|-------|
| 11, 34 | `Unresolved reference 'icons'` |
| 12, 34 | `Unresolved reference 'icons'` |
| 13, 34 | `Unresolved reference 'icons'` |
| 14, 34 | `Unresolved reference 'icons'` |
| 160, 26 | `Unresolved reference 'Icons'` |
| 178, 22 | `Unresolved reference 'Icons'` |
| 190, 18 | `Unresolved reference 'Icons'` |

**Root cause:** `material.icons.filled.*` requires `androidx.compose.material:material-icons-extended` dependency, which was missing.

**Fix applied by Android Studio:**
- Added `implementation(libs.androidx.material.icons.extended)` to `app/build.gradle.kts`
- Removed redundant `kotlin-android-plugin` from plugins block

---

### 🟡 Warnings (non-blocking — all expected scaffolding)

| File | Warning | Status |
|------|---------|--------|
| `MapScreen.kt:39` | Parameter `onNavigateToSettings` is never used | Will be used in Task 5 (Settings screen) |
| `MapScreen.kt:201` | Parameter `context` is never used | Will be used when marker icons use drawable resources |
| `MapScreen.kt:235,236,247` | Use KTX extension `String.toColorInt()` instead of `Color.parseColor()` | *(optional)* Minor style improvement |
| `ChargingPointModule.kt:13` | Class `ChargingPointModule` is never used | Will be used in Task 3.4+ when repositories are wired |
| `ChargingPointModule.kt:16` | Function `bindChargingPointRepository` is never used | Same as above |
| `LocationModule.kt:14` | Object `LocationModule` is never used | Will be used when `LocationHelper` is injected in ViewModels |
| `LocationModule.kt:18` | Function `provideLocationHelper` is never used | Same as above |
| `ChargingPointMapper.kt:23` | Function `toDto()` is never used | Utility function — may be used in future sync logic |
| `MapViewModel.kt:95` | Function `selectPoint` is never used | Will be used in Task 3.4 (detail panel) |
| `MapViewModel.kt:96` | Function `setFilters` is never used | Will be used in Task 3.4 (connector filter) |
| `MapViewModel.kt:97` | Function `clearFilters` is never used | Will be used in Task 3.4 (connector filter) |

**All warnings are scaffolding code** — they will resolve naturally as Tasks 3.4, 3.5, 3.6, and 5 are implemented.

---

## State after fix

- Build: ✅ Successful
- Commit: ✅ Pushed to `libraries-update` branch
- Errors: 0
- Warnings: ~11 (all non-blocking, tracked above)
