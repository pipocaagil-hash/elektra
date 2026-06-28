# Implementation Plan: Desktop Web Sprint Integration

## Overview

Incremental implementation of three sprints of features into the existing Flask-based EV Charging Network web application. Each sprint layer builds on the previous one: Sprint 1 establishes the data foundation and core map interactions; Sprint 2 adds the full detail view and feedback flow; Sprint 3 adds check-ins, usage metrics, and inconsistency reporting. All business logic lives in Python; all spatial/display logic lives in JavaScript.

## Tasks

- [ ] 1. Database schema migration and data models
  - [ ] 1.1 Add schema migration helper and extend existing tables
    - Add `_add_column_if_missing()` helper to `src/utils/db_helpers.py`
    - Use it in `init_db()` to safely add `reliability_score`, `reliability_status`, `last_checkin`, `operating_hours`, `amenities` columns to `points`
    - Add `comment` column to `point_feedback` using the same helper
    - _Requirements: 3.9, 6.4_

  - [ ] 1.2 Create new database tables
    - Add `CREATE TABLE IF NOT EXISTS` statements for `checkins`, `inconsistency_reports`, and `user_preferences` to `init_db()` in `db_helpers.py`
    - _Requirements: 7.4, 9.1, 11.4_

  - [ ] 1.3 Create Python data model classes
    - Create `src/models.py` with `@dataclass` definitions for `ChargingPointSummary`, `FeedbackSubmission`, `CheckIn`, `InconsistencyReport`, and `UserPreferences`
    - _Requirements: 5.2, 6.1, 7.2, 9.1, 11.4_


- [ ] 2. Backend infrastructure: Blueprint, validators, and security
  - [ ] 2.1 Create the Flask API Blueprint and register it
    - Create `src/core/api_blueprint.py` with `api_bp = Blueprint('api', __name__, url_prefix='/app/api')`
    - Register `api_bp` in `web_server.py` with `app.register_blueprint(api_bp)`
    - _Requirements: 12.1, 12.4_

  - [ ] 2.2 Implement input validators and CSRF helpers
    - Create `src/utils/validators.py` with `sanitize_text(value, max_length)` using `html.escape`
    - Add `generate_csrf_token()` and `validate_csrf_token(token)` helpers
    - Add CSRF token injection via `before_request` hook and `<meta name="csrf-token">` in the base template
    - Add Flask `before_request` CSRF validation for all non-GET requests to `/app/api/*`
    - _Requirements: 16.4, 16.6_

  - [ ]* 2.3 Write property test for sanitize_text (Property 15)
    - **Property 15: Input sanitization removes HTML from free-text fields**
    - **Validates: Requirements 16.6**
    - Create `tests/unit/test_validators.py` using Hypothesis

  - [ ] 2.4 Implement in-memory rate limiter
    - Add sliding-window rate limiter as a `before_request` hook in `api_blueprint.py`; limit 10 req/s per `(username, endpoint)`; return HTTP 429 on exceed
    - _Requirements: 13.6, 16.7_

  - [ ] 2.5 Implement global error handler and session cookie config
    - Register `@app.errorhandler` in `web_server.py` returning JSON for `/app/api/*` routes and HTML flash messages for page routes; never expose stack traces
    - Configure `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE`, and conditional `SESSION_COOKIE_SECURE`
    - _Requirements: 12.2, 14.6, 14.7, 16.5_


- [ ] 3. Sprint 1 — Backend: Reliability calculation and charging-points API
  - [ ] 3.1 Create git branch for Sprint 1 foundation
    - Run `git checkout -b feature/sprint1-foundation`
    - _Requirements: (all Sprint 1 items)_

  - [ ] 3.2 Implement reliability calculation in db_helpers.py
    - Add `RELIABILITY_THRESHOLDS` constant and `calculate_reliability(working_count, problem_count)` function
    - Invoke it inside `insert_feedback()` and cache the result in `points.reliability_score` / `points.reliability_status`
    - _Requirements: 3.1, 3.5, 3.9_

  - [ ]* 3.3 Write property tests for reliability calculation (Properties 5, 6, 7)
    - **Property 5: Reliability score is correct ratio**
    - **Property 6: Insufficient data threshold**
    - **Property 7: Reliability color classification is exhaustive and non-overlapping**
    - **Validates: Requirements 3.1, 3.4, 3.8**
    - Create `tests/unit/test_reliability.py` using Hypothesis (`max_examples=200`)

  - [ ] 3.4 Implement GET /app/api/charging-points endpoint
    - In `api_blueprint.py`: read `connectors[]` and `min_reliability` query params, build SQL `WHERE connector_type IN (...)` clause, store `filter_state` in `session['filter_state']`, return `{"success": true, "points": [...], "total": N}`
    - _Requirements: 1.1, 1.4, 1.5, 1.6, 1.9_

  - [ ]* 3.5 Write property test for connector filter (Property 1)
    - **Property 1: Connector filter returns only matching points**
    - **Validates: Requirements 1.4**
    - Create `tests/unit/test_filter_logic.py` with Hypothesis-generated connector subsets

  - [ ] 3.6 Implement GET/POST /app/api/session/filters endpoints
    - Read and write `session['filter_state']`; return the current state on GET, update and echo on POST
    - _Requirements: 1.6, 1.10_

  - [ ]* 3.7 Write integration tests for filter session round-trip (Properties 2, 3, 4)
    - **Property 2: Filter state session round-trip**
    - **Property 3: Active filter badge count equals selected filter count**
    - **Property 4: Filtered point count matches result list length**
    - **Validates: Requirements 1.6, 1.8, 1.9, 1.10**
    - Create `tests/integration/test_api_filter.py` using Flask test client


- [ ] 4. Sprint 1 — Frontend: Filter panel, marker manager, and distance calculator
  - [ ] 4.1 Create FilterPanel.js
    - Render left-side panel with checkboxes for `Type 1`, `Type 2`, `CCS`, `CHAdeMO`, `Tesla`, `GB/T`
    - "Clear Filters" button resets selections and re-fetches all points
    - Active filter count badge in panel header
    - Debounce 300 ms → AJAX GET to `/app/api/charging-points` on checkbox change
    - Update `main_app.html` to load `FilterPanel.js` and inject the panel container
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.7, 1.8_

  - [ ] 4.2 Create MarkerManager.js
    - Derive marker icon color from `reliability_status` field (`green`/`yellow`/`red`/`insufficient_data`) using CSS classes
    - Show working count and problem count on marker tooltips
    - Show last feedback timestamp (relative format) on tooltip
    - Enable Leaflet.markercluster for > 100 visible markers
    - _Requirements: 2.1, 2.4, 3.2, 13.8_

  - [ ] 4.3 Create DistanceCalc.js
    - Implement `haversineKm(lat1, lon1, lat2, lon2)` mirroring Python implementation in `calc_functions.py`
    - Use `navigator.geolocation.watchPosition` to track user position; recalculate when movement exceeds 50 m
    - Implement `formatDistance(km, unit)`: 1 decimal place below 10, whole number at/above 10
    - On permission denied: emit `'distance:unavailable'` event; markers show "Distance unavailable"
    - On permission granted after denial: start calculating immediately
    - _Requirements: 4.1, 4.2, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 10.1, 10.2, 10.3, 10.4, 10.5_

  - [ ]* 4.4 Write property test for Haversine distance (Property 8)
    - **Property 8: Haversine distance is non-negative and symmetric**
    - **Validates: Requirements 4.2, 4.7**
    - Create `tests/unit/test_haversine.py` using Hypothesis on the Python implementation in `calc_functions.py`

  - [ ]* 4.5 Write property test for distance formatting (Property 9)
    - **Property 9: Distance formatting respects precision rules**
    - **Validates: Requirements 4.8**
    - Create `tests/unit/test_distance_format.py`; implement and test a Python-equivalent `format_distance(km, unit)` helper in `src/utils/calc_functions.py`


- [ ] 5. Checkpoint — Sprint 1
  - Ensure all tests pass, ask the user if questions arise.


- [ ] 6. Sprint 2 — Backend: Charging point detail API and enhanced feedback
  - [ ] 6.1 Create git branch for Sprint 2 detail and feedback
    - Run `git checkout -b feature/sprint2-detail-feedback`
    - _Requirements: (all Sprint 2 items)_

  - [ ] 6.2 Implement GET /app/api/points/<id> endpoint
    - Return full detail: name, address, connector_type, potency, availability, operating_hours, amenities, working_count, problem_count, reliability_score, reliability_status, last_feedback, last_checkin, `feedback_history` (most recent 20 entries), `usage_frequency`, `usage_trend`
    - _Requirements: 2.3, 2.6, 2.7, 3.3, 5.1, 5.2, 5.3, 5.4, 5.5, 5.7, 8.1, 8.5, 8.6_

  - [ ] 6.3 Implement usage metrics calculations in db_helpers.py
    - Add `calculate_usage_frequency(point_id)` counting check-ins in last 30 days and mapping to `never`/`rarely`/`occasionally`/`frequently`
    - Add `calculate_usage_trend(point_id)` comparing last 30 days to previous 30 days; return `increasing`/`stable`/`decreasing`
    - _Requirements: 8.5, 8.6_

  - [ ]* 6.4 Write property tests for usage metrics (Properties 13, 14)
    - **Property 13: Usage frequency classification is exhaustive and correct**
    - **Property 14: Usage trend classification is correct**
    - **Validates: Requirements 8.5, 8.6**
    - Create `tests/unit/test_usage_metrics.py` using Hypothesis

  - [ ] 6.5 Implement POST /app/api/feedback endpoint with server-side validation
    - Validate `feedback_type` ∈ `{'working', 'problem'}`, require `problem_type` when type is `'problem'`, validate `comment` ≤ 500 chars via `sanitize_text()`
    - Call `insert_feedback()` and `calculate_reliability()` in one transaction; return updated `reliability_status` and counts
    - Require `@login_required`; return HTTP 401 if not authenticated
    - _Requirements: 6.2, 6.3, 6.4, 6.6, 6.7, 6.8, 3.5, 3.6_

  - [ ]* 6.6 Write property tests for feedback validation (Properties 10, 11)
    - **Property 10: Feedback validation rejects problem without problem_type**
    - **Property 11: Comment length validation**
    - **Validates: Requirements 6.3, 6.4, 6.7, 9.3**
    - Create `tests/integration/test_api_feedback.py` using Flask test client + Hypothesis

  - [ ]* 6.7 Write property test for unauthenticated requests (Property 16)
    - **Property 16: Unauthenticated requests to protected endpoints return 401**
    - **Validates: Requirements 12.4**
    - Create `tests/integration/test_api_auth.py` using Flask test client


- [ ] 7. Sprint 2 — Frontend: Detail panel and feedback form
  - [ ] 7.1 Create DetailPanel.js
    - Fixed right-side panel, initially hidden (`transform: translateX(100%)`)
    - Opens with CSS transition on marker click; "Close" button slides panel out
    - Renders all charging point fields: name, address, connector_type, potency, availability, operating_hours, amenities, reliability indicator, working/problem counts, feedback history (scrollable, 20 entries), last_checkin, usage_frequency, usage_trend
    - "Navigate" button constructs URL to user's preferred mapping service from `user_preferences` (Google Maps, Waze, OpenStreetMap)
    - "Share" button uses `navigator.clipboard.writeText()` with the charging point permalink
    - Format all timestamps in relative time ("2 hours ago", "3 days ago")
    - _Requirements: 2.3, 2.7, 2.8, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 5.10, 8.1, 8.2, 8.3, 8.7, 17.1, 17.2, 17.3, 17.4_

  - [ ] 7.2 Create FeedbackForm.js
    - Radio buttons for Working / Problem selection
    - Problem type dropdown (broken, occupied, access_issues, payment_issues, cable_issues, slow_charging, other) shown/hidden based on radio selection
    - Optional comment textarea with live character counter (`500 - input.length`)
    - On submit: `fetch('/app/api/feedback', {method:'POST', ...})` with CSRF header → success toast → update marker icon and detail panel counters
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7, 6.8, 6.9, 6.10_


- [ ] 8. Sprint 2 tests: usage metrics, feedback validation, and auth
  - [ ]* 8.1 (See 6.4) test_usage_metrics.py — Properties 13, 14
  - [ ]* 8.2 (See 6.6) test_api_feedback.py — Properties 10, 11
  - [ ]* 8.3 (See 6.7) test_api_auth.py — Property 16


- [ ] 9. Checkpoint — Sprint 2
  - Ensure all tests pass, ask the user if questions arise.


- [ ] 10. Sprint 3 — Backend: Check-ins, reports, and admin notifications
  - [ ] 10.1 Create git branch for Sprint 3 check-ins and reports
    - Run `git checkout -b feature/sprint3-checkins-reports`
    - _Requirements: (all Sprint 3 items)_

  - [ ] 10.2 Implement POST /app/api/checkins endpoint
    - Accept `{ "point_id": int, "notes": str|null }`, validate notes ≤ 200 chars via `sanitize_text()`
    - Insert into `checkins` table; update `points.last_checkin` timestamp in the same transaction
    - Return `{ "checkin_id": int, "checked_in_at": str }`; require `@login_required`
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 8.4_

  - [ ] 10.3 Implement POST /app/api/checkins/<id>/checkout endpoint
    - Set `checked_out_at` timestamp on the matching `checkins` row (must belong to authenticated user)
    - Return `{ "checked_out_at": str, "duration_minutes": int }`
    - _Requirements: 7.9_

  - [ ] 10.4 Implement GET /app/checkins/history page
    - Render Jinja2 template displaying authenticated user's check-in history in a table, paginated 50 per page
    - _Requirements: 7.8, 13.7_

  - [ ] 10.5 Implement POST /app/api/reports endpoint
    - Accept `{ "point_id": int, "report_type": str, "description": str }`
    - Validate `report_type` ∈ `{wrong_location, incorrect_connector, wrong_potency, outdated_info, does_not_exist, incorrect_address, other}` and `len(description.strip())` ∈ [1, 500]
    - Insert into `inconsistency_reports` table; trigger admin email notification
    - Return `{ "report_id": int }`; require `@login_required`
    - _Requirements: 9.1, 9.2, 9.3, 9.5, 9.6, 9.7, 9.8, 9.10_

  - [ ] 10.6 Implement GET /app/reports/my-reports page
    - Render Jinja2 template displaying authenticated user's submitted reports with status column, paginated 50 per page
    - _Requirements: 9.9, 13.7_

  - [ ] 10.7 Implement admin email notification via smtplib (optional SMTP)
    - Add `send_admin_notification(report)` in a new `src/utils/email_helpers.py` module using `smtplib`
    - Read SMTP config from environment variables (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `ADMIN_EMAIL`)
    - Silently skip sending if SMTP is not configured so the app works without email setup
    - Call `send_admin_notification()` after a successful report insert in the reports endpoint
    - _Requirements: 9.10_

  - [ ]* 10.8 Write property test for check-in record integrity (Property 12)
    - **Property 12: Check-in record integrity**
    - **Validates: Requirements 7.2**
    - Create `tests/integration/test_api_checkin.py` using Flask test client


- [ ] 11. Sprint 3 — Frontend: Check-in form and report form
  - [ ] 11.1 Create CheckInForm.js
    - "Check-in" button in detail panel; visible only when user is authenticated
    - Optional notes textarea with 200-char live counter
    - On successful check-in, button switches to "Check-out" (stores `checkin_id` in component memory)
    - Check-out call calculates and displays duration in a toast notification
    - _Requirements: 7.1, 7.2, 7.5, 7.6, 7.7, 7.9_

  - [ ] 11.2 Create ReportForm.js
    - "Report Issue" button in detail panel
    - Dropdown for `report_type` (wrong_location, incorrect_connector, wrong_potency, outdated_info, does_not_exist, incorrect_address, other)
    - Required description textarea with 500-char live counter
    - AJAX POST to `/app/api/reports` with CSRF header → success/error toast
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.6, 9.7, 9.8_


- [ ] 12. Sprint 3 tests: validators and check-in integrity
  - [ ]* 12.1 Write property test for input sanitization (Property 15)
    - **Property 15: Input sanitization removes HTML from free-text fields**
    - **Validates: Requirements 16.6**
    - (Covered by `tests/unit/test_validators.py` created in task 2.3; extend with additional cases for notes and description fields)

  - [ ]* 12.2 (See 10.8) test_api_checkin.py — Property 12


- [ ] 13. Settings: user preferences page and CRUD
  - [ ] 13.1 Implement user_preferences CRUD in db_helpers.py
    - Add `get_user_preferences(username)` returning a `UserPreferences` dataclass (or defaults if row absent)
    - Add `upsert_user_preferences(username, prefs)` using `INSERT OR REPLACE`
    - _Requirements: 11.4, 11.5_

  - [ ] 13.2 Implement GET /app/settings page
    - Render Jinja2 template with distance unit radio buttons (km/miles), language dropdown (pt-BR/en), navigation service radio buttons (Google Maps, Waze, OpenStreetMap)
    - Pre-populate form values from `get_user_preferences()`
    - Display app version and build information in the settings page footer
    - _Requirements: 11.1, 11.2, 11.3, 11.6, 11.7_

  - [ ] 13.3 Implement POST /app/settings endpoint
    - Validate and persist submitted preferences via `upsert_user_preferences()`
    - Return updated preferences in JSON for AJAX saves; also handle traditional form POST redirect
    - _Requirements: 11.4, 11.5, 17.5_


- [ ] 14. Checkpoint — Sprint 3 and final
  - Ensure all tests pass across all three sprints, ask the user if questions arise.
  - Verify all new routes are registered and accessible
  - Verify `init_db()` correctly creates all tables and columns on a fresh database

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation after each sprint
- Property tests validate universal correctness properties using Hypothesis (`pip install pytest hypothesis pytest-flask`)
- Unit tests validate specific examples and edge cases
- Git branch creation is the first subtask of each sprint group to keep sprint work isolated
- Task group 8 rows (8.1–8.3) are cross-references to property test tasks created in group 6; the actual test file creation work lives in tasks 6.4, 6.6, and 6.7

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1", "1.2", "1.3"] },
    { "id": 1, "tasks": ["2.1", "2.2", "2.4", "2.5"] },
    { "id": 2, "tasks": ["2.3", "3.1"] },
    { "id": 3, "tasks": ["3.2", "3.4", "3.6"] },
    { "id": 4, "tasks": ["3.3", "3.5", "3.7", "4.1", "4.2", "4.3"] },
    { "id": 5, "tasks": ["4.4", "4.5"] },
    { "id": 6, "tasks": ["6.1"] },
    { "id": 7, "tasks": ["6.2", "6.3", "6.5"] },
    { "id": 8, "tasks": ["6.4", "6.6", "6.7", "7.1", "7.2"] },
    { "id": 9, "tasks": ["10.1"] },
    { "id": 10, "tasks": ["10.2", "10.3", "10.4", "10.5", "10.6", "10.7"] },
    { "id": 11, "tasks": ["10.8", "11.1", "11.2"] },
    { "id": 12, "tasks": ["12.1", "12.2"] },
    { "id": 13, "tasks": ["13.1"] },
    { "id": 14, "tasks": ["13.2", "13.3"] }
  ]
}
```
