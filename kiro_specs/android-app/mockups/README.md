# Android App Mockups - Elektra EV

## Overview

HTML mockups for the Elektra EV Android app, based on the existing Flask web application.
All mockups use English as the primary language; Portuguese (pt-BR) copies will be generated
in task 1.12 once all English mockups are approved.

**Base**: Web app `elektra` (`d:\POC_PipocaAgil\elektra`)  
**Style**: Android Material Design 3  
**Status**: **Task 1 — 9/9 English mockups complete**

---

## File Index

| File | Task | Description | Screenshot |
|------|------|-------------|------------|
| `index.html` | 1.10 | Navigation index linking all 9 screens | `mockups-png/index-en.png` |
| `login-mockup.html` | 1.1 | Login screen adapted from web app | `mockups-png/login-mockup-en.png` |
| `map-mockup.html` | 1.2 | Map with markers, FABs, bottom nav, toasts | `mockups-png/map-mockup-en.png` |
| `filter-mockup.html` | 1.3 | Connector filter bottom sheet | `mockups-png/filter-mockup-en.png` |
| `detail-mockup.html` | 1.4 | Charging point detail panel | `mockups-png/detail-mockup-en.png` |
| `feedback-mockup.html` | 1.5 | Feedback form modal | `mockups-png/feedback-mockup-en.png` |
| `checkin-mockup.html` | 1.6 | Active check-in session screen | `mockups-png/checkin-mockup-en.png` |
| `checkin-history-mockup.html` | 1.7 | Check-in history with pagination | `mockups-png/checkin-history-mockup-en.png` |
| `reports-mockup.html` | 1.8 | Inconsistency reports list | `mockups-png/reports-mockup-en.png` |
| `settings-mockup.html` | 1.9 | App settings (language, units, nav app) | `mockups-png/settings-mockup-en.png` |

---

## How to Use

1. Open `index.html` in a browser to see all mockups.
2. Click any card to open that screen.
3. Each mockup has a **PT / EN** toggle in the top-right corner — the toggle is for preview only; the canonical language for task 1 is English.
4. Test credentials for the login screen: `admin` / `password123`.

### Navigation flow

```
Login → Map → [Filter bottom sheet]
                ↓
             [Detail panel] → Feedback form
                            → Check-in → Check-in History
Map → Reports
Map → Settings
```

---

## Design Tokens (inherited from web app)

| Token | Value | Usage |
|-------|-------|-------|
| Primary gradient | `#667eea → #764ba2` | Buttons, headers, FABs |
| Available (green) | `#28a745` | Map markers, success states |
| Occupied (red) | `#dc3545` | Map markers, error states |
| Maintenance (orange) | `#fd7e14` | Map markers |
| Disabled (gray) | `#6c757d` | Map markers, inactive states |
| Font stack | `-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto` | All text |

---

## Task 1 Progress

| Sub-task | Status | Notes |
|----------|--------|-------|
| 1.1 Login | ✅ Done | Missing: loading spinner (1.1.6) |
| 1.2 Map | ✅ Done | |
| 1.3 Filter | ✅ Done | |
| 1.4 Detail | ✅ Done | |
| 1.5 Feedback | ✅ Done | |
| 1.6 Check-in | ✅ Done | Missing: link to history (1.6.7) |
| 1.7 Check-in History | ✅ Done | |
| 1.8 Reports | ✅ Done | |
| 1.9 Settings | ✅ Done | Missing: about section + save button (1.9.6–1.9.7) |
| 1.10 Index | ✅ Done | |
| 1.11 Screenshots | ✅ Done | All 9 `-en.png` in `mockups-png/` |
| 1.12 pt-BR translation | ⏳ Pending | After stakeholder approval |
| 1.13 Stakeholder review | ⏳ Pending | |

---

## Android Implementation Reference

These mockups map directly to Jetpack Compose screens:

| Mockup | Compose screen | ViewModel |
|--------|----------------|-----------|
| login-mockup | `LoginScreen.kt` | `AuthViewModel.kt` |
| map-mockup | `MapScreen.kt` | `MapViewModel.kt` |
| filter-mockup | `ConnectorFilterBottomSheet.kt` | `ConnectorFilterViewModel.kt` |
| detail-mockup | `DetailBottomSheet.kt` | `ChargingPointViewModel.kt` |
| feedback-mockup | `FeedbackFormSheet.kt` | `FeedbackViewModel.kt` |
| checkin-mockup | `CheckInScreen.kt` | `CheckInViewModel.kt` |
| checkin-history-mockup | `CheckInHistoryScreen.kt` | `CheckInHistoryViewModel.kt` |
| reports-mockup | `ReportsScreen.kt` | `ReportsViewModel.kt` |
| settings-mockup | `SettingsScreen.kt` | `SettingsViewModel.kt` |
