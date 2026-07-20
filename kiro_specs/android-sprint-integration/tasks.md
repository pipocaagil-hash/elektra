# Feature Implementation Plan: Android App for EV Charging Network

## SPRINT 1 — Foundation: Connector Filter, Reliability & Distance

---

## Task 1 — US-003: Implement connector type filter

- [ ] 1.1 Create ConnectorFilterViewModel with StateFlow<Set<ConnectorType>>
- [ ] 1.2 Persist filter state to UserPreferences with key "connector_filter"
- [ ] 1.3 Create ConnectorFilterBottomSheet Composable
- [ ] 1.4 Implement multi-select checkboxes for connector types (Type1, Type2, CCS, CHAdeMO, Tesla, GB/T)
- [ ] 1.5 Add "Clear Filters" button with confirmation
- [ ] 1.6 Add filter badge to MapScreen FAB showing active filter count
- [ ] 1.7 Combine filter selection with ChargingPoints flow via combine {}
- [ ] 1.8 Test filter persistence across app restarts
- [ ] 1.9* Write property test for filter round trip (save/restore)

**Acceptance Criteria**
* Map displays only points with selected connector types
* Badge shows number of active filters
* Filter persists when navigating away
* Clear filters button resets all selections
* Filter works in both online and offline modes

---

## Task 2 — US-002: Implement reliability indicator (color-coded)

- [ ] 2.1 Extend ChargingPointEntity with reliabilityScore and reliabilityStatus fields
- [ ] 2.2 Create MarkerIconProvider object mapping status to Color (green/yellow/red/gray)
- [ ] 2.3 Implement reliability score calculation rules:
  - [ ] 2.3a Green (>70% feedback positive)
  - [ ] 2.3b Yellow (40-70% feedback positive)
  - [ ] 2.3c Red (<40% feedback positive)
  - [ ] 2.3d Gray (less than 5 feedback entries)
- [ ] 2.4 Create ReliabilityBadge Composable to show exact percentage
- [ ] 2.5 Update marker rendering to use reliability color
- [ ] 2.6 Update marker color on new feedback without page reload
- [ ] 2.7 Display "Insufficient data" for points with <5 feedbacks
- [ ] 2.8* Write property test for exhaustive reliability classification

**Acceptance Criteria**
* Markers colored according to reliability status
* Percentage displayed in detail panel
* Color updates immediately after new feedback
* "Insufficient data" shown correctly
* Rules applied consistently across all points

---

## Task 3 — US-006: Implement distance display and tracking

- [ ] 3.1 Create DistanceCalculator UseCase with Haversine formula
- [ ] 3.2 Create LocationTracker using FusedLocationProviderClient
- [ ] 3.3 Implement location update flow (only when >50m delta)
- [ ] 3.4 Create DistanceFormatter utility for formatting rules:
  - [ ] 3.4a <10km: 1 decimal place ("1.4 km")
  - [ ] 3.4b ≥10km: integer format ("15 km")
- [ ] 3.5 Check ACCESS_FINE_LOCATION permission
- [ ] 3.6 Display distance on map markers
- [ ] 3.7 Display distance in detail panel
- [ ] 3.8 Show "Distance unavailable" when permission denied
- [ ] 3.9 Update distance on location change without reload
- [ ] 3.10* Write property test for Haversine (non-negative, symmetric)
- [ ] 3.11* Write property test for distance formatting

**Acceptance Criteria**
* Distance calculated correctly
* Distance updates when moving >50m
* Formatting rules applied correctly
* Permission denial handled gracefully
* "Unavailable" shown when no permission

---

## Task 4 — CHECKPOINT Sprint 1: Filter, Reliability & Distance

- [ ] 4.1 Verify all Sprint 1 features work in test environment
- [ ] 4.2 Verify all features work in production environment
- [ ] 4.3 Run all property-based tests (Tasks 1.9, 2.8, 3.10, 3.11)
- [ ] 4.4 Fix any failing tests before proceeding
- [ ] 4.5 Document any issues or blockers

**Acceptance Criteria**
* All features operational on test environment
* All features operational on production environment
* All tests passing with no failures
* Ready to proceed to Sprint 2

---

## SPRINT 2 — Experience: Point Details & Feedback

---

## Task 5 — US-004/US-001: Implement detail panel and recent feedback display

- [ ] 5.1 Fetch point details from API GET /app/api/points/<id>
- [ ] 5.2 Create DetailViewModel with StateFlow<DetailUiState> (loading/success/error)
- [ ] 5.3 Create ChargingPointDetailSheet Composable
- [ ] 5.4 Display all point information: name, address, connectors, power, status, reliability, distance, hours, amenities
- [ ] 5.5 Display last 20 recent feedbacks with type, problem type, comment, relative timestamp
- [ ] 5.6 Display usage metrics: last check-in, frequency, trend
- [ ] 5.7 Update detail panel data after feedback submission
- [ ] 5.8 Handle loading state with skeleton loaders
- [ ] 5.9 Test navigation to detail on marker tap
- [ ] 5.10* Write property test for detail panel (20 feedbacks max)

**Acceptance Criteria**
* Detail sheet opens on marker tap
* All point information displayed correctly
* Last 20 feedbacks shown and sorted by recency
* Data refreshes after feedback submission
* Loading states handled gracefully

---

## Task 6 — US-001: Implement feedback submission form

- [ ] 6.1 Create FeedbackFormSheet Composable
- [ ] 6.2 Add radio buttons for "Working" / "Problem"
- [ ] 6.3 Add conditional problem type dropdown (visible only when "Problem" selected)
- [ ] 6.4 Implement problem types: broken, occupied, access_issues, payment_issues, cable_issues, slow_charging, other
- [ ] 6.5 Add optional comment field (max 500 chars with counter)
- [ ] 6.6 Implement form validation (Problem type required if "Problem" selected)
- [ ] 6.7 Disable submit button until validation passes
- [ ] 6.8 Show confirmation message after successful submission
- [ ] 6.9 Handle offline submission (queue for sync)
- [ ] 6.10 Test all validation scenarios
- [ ] 6.11* Write property test for form validation

**Acceptance Criteria**
* Form displays correctly with all fields
* Problem type required when "Problem" selected
* Comment field enforces 500-char limit
* Confirmation shown after submission
* Offline feedback queued for sync

---

## Task 7 — US-004: Implement navigation and share buttons

- [ ] 7.1 Add "Navigate" button in detail panel
- [ ] 7.2 Open point location in navigation app via Intent(ACTION_VIEW, "geo:...")
- [ ] 7.3 Support preferred navigation app (Google Maps/Waze/OSM)
- [ ] 7.4 Handle ActivityNotFoundException if app not installed
- [ ] 7.5 Add "Share" button in detail panel
- [ ] 7.6 Implement share using ShareCompat.IntentBuilder
- [ ] 7.7 Share content: point name, address, coordinates
- [ ] 7.8 Test navigation with various installed apps
- [ ] 7.9 Test sharing functionality

**Acceptance Criteria**
* Navigation button opens correct navigation app
* Preferred navigation app setting respected
* Error message shown if app not installed
* Share button opens native share sheet
* Shared content includes all necessary info

---

## Task 8 — US-009: Implement usage metrics display

- [ ] 8.1 Extend ChargingPointEntity with usage fields: lastCheckIn, usageFrequency, usageTrend
- [ ] 8.2 Create UsageMetricsCard Composable
- [ ] 8.3 Display usage frequency with icon and color: Never/Rarely/Occasionally/Frequently
- [ ] 8.4 Display usage trend with icon and color: Increasing/Stable/Declining
- [ ] 8.5 Update usage metrics after each check-in
- [ ] 8.6 Test metrics display with various data combinations

**Acceptance Criteria**
* Usage frequency displayed with correct icon/color
* Usage trend displayed with correct icon/color
* Metrics update after check-in
* Visual design clear and consistent

---

## Task 9 — CHECKPOINT Sprint 2: Details, Feedback & Navigation

- [ ] 9.1 Verify all Sprint 2 features work in test environment
- [ ] 9.2 Verify all features work in production environment
- [ ] 9.3 Run all property-based tests
- [ ] 9.4 Test feedback submission offline and verify sync
- [ ] 9.5 Fix any failing tests before proceeding

**Acceptance Criteria**
* All Sprint 2 features operational and tested
* Feedback submission works online and offline
* All tests passing
* Ready to proceed to Sprint 3

---

## SPRINT 3 — Collaboration: Check-ins, Reports & Preferences

---

## Task 10 — US-009: Implement check-in functionality

- [ ] 10.1 Create CheckInEntity with fields: id, pointId, userId, notes, checkedInAt, checkedOutAt, duration, isSynced
- [ ] 10.2 Create CheckInDao with CRUD operations
- [ ] 10.3 Implement CheckInRepository: checkIn, checkOut methods
- [ ] 10.4 Add check-in API calls: POST /app/api/checkins, POST /app/api/checkins/{id}/checkout
- [ ] 10.5 Queue check-in for sync when offline
- [ ] 10.6 Create CheckInViewModel with state management (idle, active, checked-out)
- [ ] 10.7 Implement real-time duration counter using Flow + System.currentTimeMillis()
- [ ] 10.8 Add "Check-in" button in detail panel
- [ ] 10.9 Add optional notes field (max 200 chars)
- [ ] 10.10 Add "Check-out" button when check-in active
- [ ] 10.11* Write property test for check-in integrity

**Acceptance Criteria**
* Check-in saves correctly with date, user, point
* Check-out records duration
* Duration counter displays correctly
* Notes field enforces 200-char limit
* Check-in works offline and syncs

---

## Task 11 — US-007: Implement last utilization display

- [ ] 11.1 Display last check-in date/time in detail panel
- [ ] 11.2 Format date in relative format ("2 hours ago")
- [ ] 11.3 Display "Never used" for points without check-ins
- [ ] 11.4 Update last check-in time immediately after check-out
- [ ] 11.5 Test date formatting with various time deltas

**Acceptance Criteria**
* Last check-in displayed in relative format
* "Never used" shown for unused points
* Time updates immediately after check-out
* Format consistent and user-friendly

---

## Task 12 — US-008: Implement inconsistency reporting

- [ ] 12.1 Create InconsistencyReportEntity with fields: id, pointId, userId, type, description, status, createdAt, isSynced
- [ ] 12.2 Create ReportRepository with submitReport method
- [ ] 12.3 Add API call: POST /app/api/reports
- [ ] 12.4 Queue report for sync when offline
- [ ] 12.5 Create ReportFormSheet Composable
- [ ] 12.6 Implement report type dropdown: wrong location, wrong connector, wrong power, outdated info, doesn't exist, wrong address, other
- [ ] 12.7 Add description field (min 1, max 500 chars with counter)
- [ ] 12.8 Implement form validation (both fields required)
- [ ] 12.9 Add "Report Issue" button in detail panel
- [ ] 12.10 Show confirmation after submission

**Acceptance Criteria**
* Report type and description both required
* Description field enforces 500-char limit
* Confirmation shown after submission
* Report queued when offline
* Admin notified when report submitted

---

## Task 13 — US-008: Implement my reports view

- [ ] 13.1 Create MyReportsScreen with paginated report list
- [ ] 13.2 Display user's submitted reports
- [ ] 13.3 Show report type, description, status, creation date
- [ ] 13.4 Implement status indicators with colors: pending (gray), reviewed (yellow), resolved (green), rejected (red)
- [ ] 13.5 Implement pagination via Paging 3
- [ ] 13.6 Add navigation to MyReportsScreen from menu
- [ ] 13.7 Test report display with various statuses

**Acceptance Criteria**
* Reports displayed with all details
* Status colors applied correctly
* Pagination works for large lists
* Navigation accessible from menu

---

## Task 14 — Implement user preferences and settings

- [ ] 14.1 Create SettingsScreen with user preferences
- [ ] 14.2 Implement distance unit selection (km/miles)
- [ ] 14.3 Implement preferred navigation app selection
- [ ] 14.4 Persist preferences to encrypted SharedPreferences
- [ ] 14.5 Apply preferences immediately without restart
- [ ] 14.6 Test all preference combinations
- [ ] 14.7 Test preferences persist across app restarts

**Acceptance Criteria**
* Distance unit preference respected in displays
* Navigation app preference used correctly
* Preferences persist across sessions
* Preferences apply immediately

---

## Task 15 — Implement check-in history view

- [ ] 15.1 Create CheckInHistoryScreen with paginated list
- [ ] 15.2 Display user's check-in history
- [ ] 15.3 Show point name, check-in time, check-out time, duration, notes
- [ ] 15.4 Format dates in readable format
- [ ] 15.5 Implement pagination via Paging 3
- [ ] 15.6 Add navigation to CheckInHistoryScreen from menu
- [ ] 15.7 Test history display with various data

**Acceptance Criteria**
* Check-in history displayed with all details
* Dates formatted clearly
* Pagination works correctly
* Navigation accessible from menu

---

## Task 16 — Implement sync manager with WorkManager

- [ ] 16.1 Create SyncQueueEntity and SyncQueueDao
- [ ] 16.2 Implement SyncManager as CoroutineWorker
- [ ] 16.3 Configure PeriodicWorkRequest (15-min interval, CONNECTED constraint)
- [ ] 16.4 Implement exponential backoff retry strategy
- [ ] 16.5 Process all pending items: feedback, check-ins, reports
- [ ] 16.6 Update sync status on success/failure
- [ ] 16.7 Run sync on app startup
- [ ] 16.8 Log sync operations
- [ ] 16.9* Write property test for sync round trip

**Acceptance Criteria**
* Sync runs periodically and on startup
* Offline items queued with retry count
* Failed syncs retry with backoff
* Synced items not reprocessed
* Logs show sync operations

---

## Task 17 — CHECKPOINT Sprint 3: Check-ins, Reports & Sync

- [ ] 17.1 Verify all Sprint 3 features work in test environment
- [ ] 17.2 Verify all features work in production environment
- [ ] 17.3 Run all property-based tests
- [ ] 17.4 Test complete offline scenario: offline actions, then online sync
- [ ] 17.5 Verify no data loss during sync
- [ ] 17.6 Fix any failing tests

**Acceptance Criteria**
* All Sprint 3 features operational
* Offline sync working correctly
* No data loss verified
* All tests passing
* App ready for release

---

## Task 18 — FINAL CHECKPOINT: Complete Feature Implementation

- [ ] 18.1 Verify all Sprints 1-3 features complete and working
- [ ] 18.2 Run full integration test suite
- [ ] 18.3 Run all property-based tests (>90% passing)
- [ ] 18.4 Verify performance baselines met
- [ ] 18.5 Test on multiple physical devices (API 26+)
- [ ] 18.6 Create final release documentation
- [ ] 18.7 Build final production APK

**Acceptance Criteria**
* All features implemented and tested
* All tests passing with no failures
* Performance within acceptable limits
* App tested on target devices
* Documentation complete
* Ready for user testing