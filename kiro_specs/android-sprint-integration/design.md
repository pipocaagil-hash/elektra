# Technical Design Document: Desktop Web Sprint Integration

## Overview

This document describes the technical design for integrating three sprints of new features into the existing **Flask-based desktop web application** for the Electric Vehicle Charging Network ("Easy Charge"). The app already has: Flask server-side rendering, Jinja2 templates, Leaflet.js map view, SQLite via direct `sqlite3` calls, and a basic authentication system.

### What This Design Covers

| Sprint | Features |
|--------|----------|
| Sprint 1 | Connector type filtering, reliability indicators, distance calculation |
| Sprint 2 | Detailed charging point view, enhanced feedback submission |
| Sprint 3 | Check-ins, last usage display, inconsistency reporting |

### Key Design Constraints

- **Online-first**: no PWA/offline requirements for MVP
- **Desktop web**: Flask server-side rendering + AJAX for dynamic updates
- **Leaflet.js** for all map interactions
- **SQLite only**: no Redis, no external queues, no secondary databases
- **Vanilla JS / jQuery**: no build toolchain required
- **HTTPS optional**: the app runs over HTTP in development; HTTPS supported when certificates are present (already implemented in `web_server.py`)

### Design Goals

- Extend the existing Flask routes and DB schema incrementally — no rewrites
- Keep all business logic (reliability score, usage metrics) in Python on the server
- Keep all spatial/display logic (Haversine distance, marker icons) in JavaScript
- Use a single-page-style panel (slide-in side panel) for charging point details rather than a separate page, to avoid full reloads


## Architecture

### High-Level Architecture

```
Browser (Desktop)
│
│  Leaflet.js map + vanilla JS / jQuery
│  ├── FilterPanel.js      — connector type checkboxes, session state
│  ├── MarkerManager.js    — marker rendering, reliability colors, clustering
│  ├── DistanceCalc.js     — Haversine via Geolocation API
│  ├── DetailPanel.js      — slide-in side panel for charging point details
│  ├── FeedbackForm.js     — working / problem submission
│  ├── CheckInForm.js      — check-in / check-out recording
│  └── ReportForm.js       — inconsistency report submission
│
│  AJAX (fetch / $.ajax) ──────────────────────────────────────────────┐
│                                                                       │
Flask Application (web_server.py)                                      │
│  Blueprints (new):                                                   │
│  ├── /app/api/charging-points     — filtered point list              │
│  ├── /app/api/points/<id>         — point detail + stats             │
│  ├── /app/api/feedback            — enhanced feedback submission      │
│  ├── /app/api/checkins            — check-in / check-out             │
│  ├── /app/api/reports             — inconsistency reports            │
│  ├── /app/api/session/filters     — filter state in session          │
│  └── /app/settings                — user preferences page            │
│                                                                       │
│  Utility Modules (extended):                                         │
│  ├── db_helpers.py    — new tables, reliability calc, usage metrics  │
│  ├── calc_functions.py — haversine_distance_km (already exists)     │
│  └── validators.py    — NEW: input sanitization, CSRF helpers        │
│                                                                       │
SQLite (data/database/app.db)                                          │
│  Existing: points, point_feedback                                    │
│  New:      checkins, inconsistency_reports, user_preferences         │
└──────────────────────────────────────────────────────────────────────┘
```

### Flask Blueprint Strategy

Rather than adding all routes to the monolithic `web_server.py`, new API routes are organized in a Flask Blueprint registered at `/app/api`. This keeps the existing routes untouched and makes the new endpoints easy to locate, test, and remove.

```python
# src/core/api_blueprint.py  (NEW)
from flask import Blueprint
api_bp = Blueprint('api', __name__, url_prefix='/app/api')
```

The blueprint is registered in `web_server.py`:
```python
from src.core.api_blueprint import api_bp
app.register_blueprint(api_bp)
```


## Database Schema Extensions

All new tables are created in `init_db()` inside `db_helpers.py`. SQLite's `IF NOT EXISTS` ensures the additions are non-destructive to the existing schema.

### Existing Tables (extended)

```sql
-- Add columns to 'points' (ALTER TABLE with IF NOT EXISTS guard via migration helper)
ALTER TABLE points ADD COLUMN reliability_score REAL DEFAULT NULL;
ALTER TABLE points ADD COLUMN reliability_status TEXT DEFAULT 'insufficient_data';
                            -- 'green' | 'yellow' | 'red' | 'insufficient_data'
ALTER TABLE points ADD COLUMN last_checkin DATETIME DEFAULT NULL;
ALTER TABLE points ADD COLUMN operating_hours TEXT DEFAULT NULL;
ALTER TABLE points ADD COLUMN amenities TEXT DEFAULT NULL;

-- Add comment column to 'point_feedback'
ALTER TABLE point_feedback ADD COLUMN comment TEXT DEFAULT NULL;
                            -- max 500 chars, enforced server-side
```

### New Table: `checkins`

```sql
CREATE TABLE IF NOT EXISTS checkins (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    point_id        INTEGER NOT NULL,
    username        TEXT NOT NULL,
    checked_in_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    checked_out_at  DATETIME DEFAULT NULL,
    notes           TEXT DEFAULT NULL,          -- max 200 chars
    FOREIGN KEY (point_id) REFERENCES points(id)
);
```

### New Table: `inconsistency_reports`

```sql
CREATE TABLE IF NOT EXISTS inconsistency_reports (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    point_id        INTEGER NOT NULL,
    username        TEXT NOT NULL,
    report_type     TEXT NOT NULL,
                    -- 'wrong_location' | 'incorrect_connector' | 'wrong_potency'
                    -- | 'outdated_info' | 'does_not_exist' | 'incorrect_address' | 'other'
    description     TEXT NOT NULL,              -- 1–500 chars
    status          TEXT DEFAULT 'pending',     -- 'pending'|'reviewed'|'resolved'|'rejected'
    submitted_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    reviewed_at     DATETIME DEFAULT NULL,
    FOREIGN KEY (point_id) REFERENCES points(id)
);
```

### New Table: `user_preferences`

```sql
CREATE TABLE IF NOT EXISTS user_preferences (
    username        TEXT PRIMARY KEY,
    distance_unit   TEXT DEFAULT 'km',          -- 'km' | 'miles'
    language        TEXT DEFAULT 'pt-BR',       -- 'pt-BR' | 'en'
    nav_service     TEXT DEFAULT 'google_maps', -- 'google_maps'|'waze'|'openstreetmap'
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Schema Migration Helper

Because SQLite `ALTER TABLE ADD COLUMN` silently fails if the column already exists only in newer SQLite versions, a safe migration helper is added to `db_helpers.py`:

```python
def _add_column_if_missing(cursor, table, column, col_def):
    cursor.execute(f"PRAGMA table_info({table})")
    cols = [row[1] for row in cursor.fetchall()]
    if column not in cols:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_def}")
```


## Components and Interfaces

### Sprint 1 Components

#### 1.1 Connector Type Filter

**Backend (`api_blueprint.py`)**

```
GET /app/api/charging-points
Query params:
  connectors[]  — repeated: e.g. ?connectors[]=CCS&connectors[]=Type2
  min_reliability — float 0.0–1.0 (optional)
Response: { "points": [ { id, name, lat, lng, connector_type, reliability_status,
                           reliability_score, working_count, problem_count,
                           last_feedback } ], "total": N }
```

The endpoint reads the `connectors` query-string list and applies a SQL `WHERE connector_type IN (...)` filter. If no connectors are specified, all points are returned. The Filter_State is also stored in `session['filter_state']` on each call.

**Frontend (`FilterPanel.js`)**

- Renders a fixed panel on the left side of the map view containing checkboxes for: `Type 1`, `Type 2`, `CCS`, `CHAdeMO`, `Tesla`, `GB/T`
- "Clear Filters" button removes all selections and re-fetches all points
- Active filter count badge shown in the panel header
- On any checkbox change: debounce 300ms → AJAX GET → `MarkerManager.js` re-renders markers

#### 1.2 Reliability Indicator

**Backend (`db_helpers.py`)**

```python
RELIABILITY_THRESHOLDS = {
    'green':  (0.70, 1.01),   # > 70%
    'yellow': (0.40, 0.70),   # 40–70%
    'red':    (0.00, 0.40),   # < 40%
}
MIN_FEEDBACK_FOR_RELIABILITY = 5

def calculate_reliability(working_count: int, problem_count: int) -> dict:
    """Returns {'score': float|None, 'status': str}"""
    total = working_count + problem_count
    if total < MIN_FEEDBACK_FOR_RELIABILITY:
        return {'score': None, 'status': 'insufficient_data'}
    score = working_count / total
    for status, (lo, hi) in RELIABILITY_THRESHOLDS.items():
        if lo <= score < hi:
            return {'score': round(score, 4), 'status': status}
    return {'score': score, 'status': 'red'}   # fallback for score == 0.0
```

The reliability score and status are cached in the `points` table columns (`reliability_score`, `reliability_status`) and recalculated whenever `insert_feedback()` is called.

**Frontend (`MarkerManager.js`)**

Marker icon color is derived from `reliability_status`:
- `green` → `#28a745` + tooltip "Reliable"
- `yellow` → `#ffc107` + tooltip "Moderate"
- `red` → `#dc3545` + tooltip "Unreliable"
- `insufficient_data` → `#6c757d` + tooltip "Insufficient data"

#### 1.3 Distance Calculation

**Frontend (`DistanceCalc.js`)**

The Haversine formula is implemented in JavaScript so it runs entirely in the browser without a server round-trip:

```javascript
// Haversine formula — mirrors the Python implementation in calc_functions.py
function haversineKm(lat1, lon1, lat2, lon2) {
    const R = 6371;
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = Math.sin(dLat/2)**2
            + Math.cos(lat1 * Math.PI/180)
            * Math.cos(lat2 * Math.PI/180)
            * Math.sin(dLon/2)**2;
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
}
```

- `navigator.geolocation.watchPosition` is used so distances update when the user moves > 50 m (tracked via a previous-position comparison using the same Haversine)
- Distances are formatted: `< 10` units → 1 decimal place; `>= 10` units → whole number
- If permission denied: all markers display "Distance unavailable" and the module emits no errors


### Sprint 2 Components

#### 2.1 Charging Point Detail Panel

A slide-in side panel replaces the existing Leaflet popup for full charging point details. It avoids a full page reload and keeps the map context visible.

**Backend**

```
GET /app/api/points/<int:point_id>
Response: {
  "id", "name", "address", "connector_type", "potency", "availability",
  "operating_hours", "amenities", "working_count", "problem_count",
  "reliability_score", "reliability_status", "last_feedback",
  "feedback_history": [ { username, feedback_type, problem_type, comment, timestamp } × 20 ],
  "last_checkin",
  "usage_frequency",  -- 'never' | 'rarely' | 'occasionally' | 'frequently'
  "usage_trend"       -- 'increasing' | 'stable' | 'decreasing'
}
```

**Frontend (`DetailPanel.js`)**

- Fixed right-side panel, initially hidden (`transform: translateX(100%)`)
- Opens with CSS transition on marker click
- "Navigate" button constructs a URL to the user's preferred mapping service (from `user_preferences`)
- "Share" button uses `navigator.clipboard.writeText()` with the charging point permalink
- "Close" button slides panel out, returns map focus

#### 2.2 Enhanced Feedback Form

**Backend (`api_blueprint.py`)**

```
POST /app/api/feedback
Content-Type: application/json
Body: { "point_id": int, "feedback_type": "working"|"problem",
        "problem_type": str|null,  "comment": str|null }
```

Validation rules (server-side, in `validators.py`):
1. `feedback_type` must be `"working"` or `"problem"`
2. If `feedback_type == "problem"`, `problem_type` must be one of: `broken`, `occupied`, `access_issues`, `payment_issues`, `cable_issues`, `slow_charging`, `other`
3. `comment` length must be ≤ 500 characters after stripping
4. Session must contain `user`

On success, `insert_feedback()` is called and reliability is recalculated in the same transaction. The response includes the updated `reliability_status` and counts so the UI can update without a second request.

**Frontend (`FeedbackForm.js`)**

- Radio buttons for Working / Problem
- Problem type dropdown shown/hidden via JS based on radio selection
- Live character counter for comment textarea (`500 - input.length`)
- On submit: `fetch('/app/api/feedback', {method:'POST', ...})` → success toast → update marker icon and detail panel counters


### Sprint 3 Components

#### 3.1 Check-In / Check-Out

**Backend**

```
POST /app/api/checkins
Body: { "point_id": int, "notes": str|null }
Response: { "checkin_id": int, "checked_in_at": str }

POST /app/api/checkins/<int:checkin_id>/checkout
Body: {}
Response: { "checked_out_at": str, "duration_minutes": int }

GET /app/checkins/history
Renders: Jinja2 table of the authenticated user's check-in history (paginated, 50/page)
```

`notes` is validated to ≤ 200 characters. On check-in, `points.last_checkin` is updated immediately.

**Frontend (`CheckInForm.js`)**

- "Check-in" button in detail panel; visible only when user is authenticated
- Optional notes textarea (200-char limit with live counter)
- On successful check-in, button switches to "Check-out" (stores `checkin_id` in memory)
- Check-out calculates and displays duration in a toast

#### 3.2 Last Usage and Usage Metrics

**Backend (`db_helpers.py`)**

```python
FREQ_THRESHOLDS = {
    'never':        (0,    0),
    'rarely':       (0,    0.5),
    'occasionally': (0.5,  2.0),
    'frequently':   (2.0,  float('inf')),
}

def calculate_usage_frequency(point_id: int) -> str:
    """Count check-ins in last 30 days, return frequency category."""

def calculate_usage_trend(point_id: int) -> str:
    """Compare last 30 days vs previous 30 days check-in count.
    Returns 'increasing' (>=20% up), 'decreasing' (>=20% down), or 'stable'."""
```

These are called when building the `/app/api/points/<id>` response. They are not cached (SQLite queries are fast enough for MVP scale).

#### 3.3 Inconsistency Reporting

**Backend**

```
POST /app/api/reports
Body: { "point_id": int, "report_type": str, "description": str }
Validation:
  - report_type ∈ { wrong_location, incorrect_connector, wrong_potency,
                    outdated_info, does_not_exist, incorrect_address, other }
  - len(description.strip()) ∈ [1, 500]
Response: { "report_id": int }

GET /app/reports/my-reports
Renders: Jinja2 table of user's reports with status column (paginated, 50/page)
```

Admin email notifications are sent via Python's `smtplib` (SMTP configuration in environment variables; silently skipped if SMTP is not configured, so the app works without email setup).

**Frontend (`ReportForm.js`)**

- "Report Issue" button in detail panel
- Dropdown for `report_type`, required description textarea with 500-char counter
- Same AJAX + toast pattern as feedback


## API Endpoint Design

All new endpoints are JSON APIs registered on the `api_bp` Blueprint. Endpoints requiring authentication are wrapped with `@login_required`. CSRF tokens are included in all POST/PUT requests via a hidden `<meta>` tag read by JS.

| Method | URL | Auth | Description |
|--------|-----|------|-------------|
| GET | `/app/api/charging-points` | Yes | Filtered list of charging points |
| GET | `/app/api/points/<id>` | Yes | Full detail for one charging point |
| POST | `/app/api/feedback` | Yes | Submit working/problem feedback |
| POST | `/app/api/checkins` | Yes | Record a check-in |
| POST | `/app/api/checkins/<id>/checkout` | Yes | Record a check-out |
| GET | `/app/api/session/filters` | Yes | Read current filter state from session |
| POST | `/app/api/session/filters` | Yes | Write filter state to session |
| POST | `/app/api/reports` | Yes | Submit an inconsistency report |
| GET | `/app/settings` | Yes | Settings page (Jinja2) |
| POST | `/app/settings` | Yes | Save user preferences |
| GET | `/app/checkins/history` | Yes | User check-in history page |
| GET | `/app/reports/my-reports` | Yes | User report history page |

### Request/Response Conventions

- All API responses include `{ "success": bool, ... }` at the top level
- Validation errors return HTTP 400 with `{ "success": false, "error": "...", "field": "..." }`
- Authentication failures return HTTP 401 with `{ "success": false, "error": "Unauthorized" }`
- Server errors return HTTP 500 with `{ "success": false, "error": "Internal error" }` — no stack trace exposed
- Timestamps are returned as ISO-8601 strings; the client renders them as relative time ("2 hours ago") using a small JS utility


## Data Models

### Python-Side Data Classes

```python
# src/models.py  (NEW — plain dataclasses, no ORM)
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

@dataclass
class ChargingPointSummary:
    id: int
    name: str
    lat: float
    lng: float
    connector_type: str
    reliability_status: str         # 'green'|'yellow'|'red'|'insufficient_data'
    reliability_score: Optional[float]
    working_count: int
    problem_count: int
    last_feedback: Optional[datetime]

@dataclass
class FeedbackSubmission:
    point_id: int
    feedback_type: str              # 'working'|'problem'
    problem_type: Optional[str]
    comment: Optional[str]

@dataclass
class CheckIn:
    id: int
    point_id: int
    username: str
    checked_in_at: datetime
    checked_out_at: Optional[datetime]
    notes: Optional[str]

@dataclass
class InconsistencyReport:
    id: int
    point_id: int
    username: str
    report_type: str
    description: str
    status: str                     # 'pending'|'reviewed'|'resolved'|'rejected'
    submitted_at: datetime

@dataclass
class UserPreferences:
    username: str
    distance_unit: str = 'km'       # 'km'|'miles'
    language: str = 'pt-BR'
    nav_service: str = 'google_maps'
```

### Filter State (Session)

The filter state is stored as a plain dict in the Flask session:

```python
session['filter_state'] = {
    'connectors': ['CCS', 'Type2'],   # list of selected connector types; [] means all
    'min_reliability': None           # float|None
}
```


## Key Algorithms

### Haversine Distance (Python — already exists, extended for server use)

The `haversine_distance_km` function in `calc_functions.py` is already correct. It is also mirrored in `DistanceCalc.js` so the browser can compute distances without a server call. The Python implementation is used in tests and in the optional server-side distance sorting endpoint.

```python
def haversine_distance_km(coord1: tuple, coord2: tuple) -> float:
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))
```

Key mathematical properties guaranteed by the algorithm:
- **Non-negativity**: distance ≥ 0 for all inputs
- **Identity**: distance(A, A) = 0
- **Symmetry**: distance(A, B) = distance(B, A)

### Reliability Score Calculation

```python
def calculate_reliability(working_count: int, problem_count: int) -> dict:
    total = working_count + problem_count
    if total < 5:
        return {'score': None, 'status': 'insufficient_data'}
    score = working_count / total
    if score > 0.70:   return {'score': round(score, 4), 'status': 'green'}
    if score >= 0.40:  return {'score': round(score, 4), 'status': 'yellow'}
    return {'score': round(score, 4), 'status': 'red'}
```

This is a pure function: given any two non-negative integers, it deterministically returns the correct status. It is invoked inline after every `insert_feedback()` call to keep cached values fresh.

### Usage Frequency Categorization

```python
def calculate_usage_frequency(checkin_count_30d: int) -> str:
    """
    checkin_count_30d: number of check-ins in the last 30 days
    """
    if checkin_count_30d == 0:
        return 'never'
    rate = checkin_count_30d / 30.0   # average check-ins per day
    if rate < 0.5:    return 'rarely'
    if rate <= 2.0:   return 'occasionally'
    return 'frequently'
```

### Usage Trend Calculation

```python
def calculate_usage_trend(recent_30d: int, previous_30d: int) -> str:
    """
    Compares the most recent 30-day window against the previous 30-day window.
    """
    if previous_30d == 0:
        return 'increasing' if recent_30d > 0 else 'stable'
    ratio = recent_30d / previous_30d
    if ratio >= 1.20:   return 'increasing'
    if ratio <= 0.80:   return 'decreasing'
    return 'stable'
```

### Distance Format (JavaScript)

```javascript
function formatDistance(km, unit) {
    const val = unit === 'miles' ? km * 0.621371 : km;
    return val < 10 ? val.toFixed(1) + ' ' + unit : Math.round(val) + ' ' + unit;
}
```


## Security Considerations

### CSRF Protection

A CSRF token is generated per session and embedded in the HTML `<head>` as a `<meta>` tag:

```html
<meta name="csrf-token" content="{{ session['csrf_token'] }}">
```

All JS `fetch()` calls include the header:

```javascript
headers: { 'X-CSRF-Token': document.querySelector('meta[name="csrf-token"]').content }
```

The Flask before-request hook validates this token for all non-GET requests to `/app/api/*`. If missing or invalid, the request is rejected with HTTP 403.

### Input Sanitization (XSS Prevention)

A `validators.py` module provides:

```python
import html

def sanitize_text(value: str, max_length: int) -> str:
    """Strip, escape HTML entities, enforce max length."""
    if not isinstance(value, str):
        raise ValueError("Expected string")
    stripped = value.strip()
    escaped = html.escape(stripped)
    if len(escaped) > max_length:
        raise ValueError(f"Exceeds maximum length {max_length}")
    return escaped
```

All free-text inputs (comment, notes, description) pass through `sanitize_text` before being written to the database. Jinja2's auto-escaping handles output.

### Session Security

Cookies are configured in `app.config`:

```python
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
# SESSION_COOKIE_SECURE is set to True only when HTTPS is detected at runtime
```

`SESSION_COOKIE_SECURE` is set conditionally: if SSL certificates are found (existing logic in `web_server.py`), the flag is enabled; otherwise it remains `False` to allow HTTP development use.

### Rate Limiting

A simple in-memory rate limiter using a sliding window is added as a Flask `before_request` hook. It uses a `dict` keyed by `(username, endpoint)` with a deque of timestamps. Requests exceeding 10/second per user return HTTP 429. This is intentionally simple for MVP; a production deployment would use a proper rate-limiting library or reverse proxy.

### Authentication Enforcement

All API endpoints use the existing `@login_required` decorator. A 401 response from any API endpoint triggers client-side session clearing and redirect to `/login` via a global `fetch` response interceptor in the JS.

### Password Storage

The existing bcrypt password hashing (already in `web_server.py` registration flow) is preserved and not changed.

### HTTPS

HTTPS is supported when `cert.pem` / `key.pem` exist (existing logic). It is not required for local/development deployments per project constraints.


## Error Handling

| Scenario | Flask Response | Client Behavior |
|----------|---------------|-----------------|
| Network timeout | — | Toast: "Request timed out. Please try again." + retry button |
| HTTP 401 | `{"success": false, "error": "Unauthorized"}` | Clear session, redirect to `/login` |
| HTTP 403 (CSRF) | `{"success": false, "error": "CSRF validation failed"}` | Toast: "Session error. Please reload the page." |
| HTTP 400 (validation) | `{"success": false, "error": "...", "field": "..."}` | Inline field error under the offending input |
| HTTP 429 (throttle) | `{"success": false, "error": "Too many requests"}` | Toast: "Too many requests. Please wait a moment." |
| HTTP 500 | `{"success": false, "error": "Internal error"}` | Toast: "Failed to load data. Please try again." + retry button |
| Geolocation denied | — | All markers show "Distance unavailable"; no error thrown |
| Geolocation unavailable | — | Same as denied; informational banner with instructions |

All Flask exceptions are caught by a global `@app.errorhandler` that returns JSON for API routes and HTML flash messages for page routes. Stack traces are only written to the server log, never sent to the client.


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

The following properties are derived from the acceptance criteria analysis. PBT is applicable here because the core business logic (reliability calculation, usage metrics, filtering, Haversine distance, input validation) are **pure functions** whose behavior varies meaningfully with input and can be exercised with 100+ iterations cheaply.

---

### Property 1: Connector filter returns only matching points

*For any* non-empty subset S of the six connector types, every charging point returned by the filter endpoint must have a `connector_type` that is a member of S.

**Validates: Requirements 1.4**

---

### Property 2: Filter state session round-trip

*For any* filter selection (any combination of connector types and optional min_reliability), storing that selection in the session and then retrieving it must produce an identical filter state.

**Validates: Requirements 1.6, 1.10**

---

### Property 3: Active filter badge count equals selected filter count

*For any* number N (0 ≤ N ≤ 6) of active connector type filters, the rendered badge in the filter panel must display exactly N.

**Validates: Requirements 1.8**

---

### Property 4: Filtered point count matches result list length

*For any* filter state and underlying data set, the `total` field in the API response must equal `len(points)` in that same response.

**Validates: Requirements 1.9**

---

### Property 5: Reliability score is correct ratio

*For any* non-negative integers `working_count` and `problem_count` where `working_count + problem_count >= 5`, the calculated `reliability_score` must equal `working_count / (working_count + problem_count)` (within floating-point tolerance of 1e-9).

**Validates: Requirements 3.1**

---

### Property 6: Insufficient data threshold

*For any* `working_count` and `problem_count` where their sum is less than 5, `calculate_reliability()` must return `status = 'insufficient_data'` and `score = None`.

**Validates: Requirements 3.8**

---

### Property 7: Reliability color classification is exhaustive and non-overlapping

*For any* reliability score in [0.0, 1.0], the returned status must be exactly one of `'green'` (score > 0.70), `'yellow'` (0.40 ≤ score ≤ 0.70), or `'red'` (score < 0.40), with no score falling outside all three categories and no score matching two categories simultaneously.

**Validates: Requirements 3.4**

---

### Property 8: Haversine distance is non-negative and symmetric

*For any* two valid geographic coordinates A and B, `haversine_distance_km(A, B) >= 0` and `haversine_distance_km(A, B) == haversine_distance_km(B, A)` (within 1e-6 km). Additionally, `haversine_distance_km(A, A) == 0`.

**Validates: Requirements 4.2, 4.7**

---

### Property 9: Distance formatting respects precision rules

*For any* distance value d >= 0 and unit in {'km', 'miles'}, `format_distance(d, unit)` must use exactly one decimal place when the converted value is < 10, and zero decimal places (integer) when >= 10.

**Validates: Requirements 4.8**

---

### Property 10: Feedback validation rejects problem without problem_type

*For any* feedback submission where `feedback_type = "problem"` and `problem_type` is `None` or empty, server-side validation must reject the submission with HTTP 400.

**Validates: Requirements 6.3, 6.7**

---

### Property 11: Comment length validation

*For any* feedback or report submission, if the comment or description length exceeds 500 characters (after stripping whitespace), validation must reject the submission. If the length is within [1, 500] and all other fields are valid, the submission must be accepted.

**Validates: Requirements 6.4, 9.3**

---

### Property 12: Check-in record integrity

*For any* authenticated user and valid charging point, after a successful check-in, the database must contain a record with the correct `username`, `point_id`, and a `checked_in_at` timestamp within 1 second of the request time.

**Validates: Requirements 7.2**

---

### Property 13: Usage frequency classification is exhaustive and correct

*For any* non-negative integer `checkin_count_30d`, the frequency category must be exactly `'never'` when count = 0, `'rarely'` when 0 < daily_rate < 0.5, `'occasionally'` when 0.5 ≤ daily_rate ≤ 2.0, and `'frequently'` when daily_rate > 2.0. No count should fall outside these categories.

**Validates: Requirements 8.5**

---

### Property 14: Usage trend classification is correct

*For any* non-negative integers `recent_30d` and `previous_30d`, the trend must be `'increasing'` when `recent_30d / previous_30d >= 1.20`, `'decreasing'` when `<= 0.80`, and `'stable'` otherwise. When `previous_30d = 0` and `recent_30d > 0`, the trend must be `'increasing'`.

**Validates: Requirements 8.6**

---

### Property 15: Input sanitization removes HTML from free-text fields

*For any* string containing HTML tags or JavaScript sequences, `sanitize_text()` must return a string that contains no unescaped `<`, `>`, or `&` characters (i.e., all special HTML characters are entity-encoded). The semantic content is preserved, only the dangerous characters are escaped.

**Validates: Requirements 16.6**

---

### Property 16: Unauthenticated requests to protected endpoints return 401

*For any* protected API endpoint (feedback, check-in, report, point detail), a request made without a valid session must receive an HTTP 401 response regardless of the request body or query parameters.

**Validates: Requirements 12.4**


## Testing Strategy

### Dual Testing Approach

The project uses **pytest** (already suitable for Flask) with the **Hypothesis** library for property-based testing. No build toolchain change is required — both are `pip install` dependencies.

```
pip install pytest hypothesis pytest-flask
```

### Test File Layout

```
tests/
├── unit/
│   ├── test_reliability.py         — Properties 5, 6, 7 (Hypothesis)
│   ├── test_haversine.py           — Property 8 (Hypothesis)
│   ├── test_distance_format.py     — Property 9 (Hypothesis)
│   ├── test_usage_metrics.py       — Properties 13, 14 (Hypothesis)
│   ├── test_validators.py          — Properties 10, 11, 15 (Hypothesis)
│   └── test_filter_logic.py        — Property 1, examples for 1.2, 1.7
├── integration/
│   ├── test_api_filter.py          — Properties 2, 3, 4 (Flask test client)
│   ├── test_api_feedback.py        — Property 10, 11 (Flask test client)
│   ├── test_api_checkin.py         — Property 12 (Flask test client)
│   ├── test_api_auth.py            — Property 16 (Flask test client)
│   └── test_rate_limiting.py       — Req 13.6 (integration, 1-3 examples)
└── smoke/
    └── test_csrf.py                — Req 16.4 (single example)
```

### Property-Based Test Configuration

All Hypothesis tests run with a minimum of 100 examples:

```python
from hypothesis import given, settings, strategies as st

@settings(max_examples=200)
@given(
    working=st.integers(min_value=0, max_value=10_000),
    problem=st.integers(min_value=0, max_value=10_000)
)
def test_reliability_score_ratio(working, problem):
    # Feature: android-sprint-integration, Property 5: Reliability score is correct ratio
    result = calculate_reliability(working, problem)
    total = working + problem
    if total >= 5:
        assert abs(result['score'] - working / total) < 1e-9
    else:
        assert result['status'] == 'insufficient_data'
        assert result['score'] is None
```

Each property-based test is tagged with a comment in the format:
`# Feature: android-sprint-integration, Property {N}: {property_text}`

### Unit Test Focus Areas

Unit tests cover specific examples and edge cases that property tests do not target:
- Exact connector type list (`Type1`, `Type2`, `CCS`, `CHAdeMO`, `Tesla`, `GB/T`)
- Clear filter restores full result set
- Detail panel renders all required fields
- Relative timestamp formatting ("2 hours ago", "3 days ago")
- External navigation URL construction for each of the three services
- Share link clipboard copy (mocked)

### Integration Test Focus Areas

Integration tests use the Flask test client with an in-memory SQLite database:
- Filter state is preserved across requests within the same session
- Feedback submission updates `reliability_score` in `points` table
- Check-in updates `last_checkin` in `points` table
- Unauthenticated requests to all protected endpoints return 401
- CSRF-less POSTs return 403

### What Is Not Property-Tested

- Leaflet.js marker rendering — browser DOM, use example-based Selenium tests
- Jinja2 template output — snapshot tests with `assertIn` on rendered HTML
- SMTP email sending — mocked unit tests
- Rate limiting — integration test with time control

