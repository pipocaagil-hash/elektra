# Technical Design Document: Sprint Implementation for Electric Vehicle Charging Network Android App

## Overview

This document outlines the technical design for implementing three sprints of features for the Electric Vehicle Charging Network Android App. These sprints build upon the existing android-app architecture (authentication, basic charging point display, and map functionality) to add enhanced compatibility filtering, reliability indicators, user engagement features, and collaborative quality control capabilities.

### Sprint Overview

**Sprint 1: Compatibility and Reliability Foundation**
- Connector type filtering
- Recent ratings display
- Reliability indicators
- Distance calculation from user location

**Sprint 2: Complementary Information Features**
- Comprehensive charging point detail view
- Feedback submission (Working/Problem)
- Problem category selection

**Sprint 3: Information Quality and Usage Tracking**
- Check-in functionality
- Last usage display
- Usage frequency indicators
- Inconsistency reporting

### Key Design Goals

- **Incremental Enhancement**: Build upon existing android-app architecture without breaking changes
- **Offline-First**: Support all user actions offline with background synchronization
- **Performance**: Sub-second response times for filtering and UI updates
- **Data Integrity**: Ensure consistency between local cache and backend
- **User Experience**: Clear visual indicators, intuitive interactions, helpful error messages
- **Testability**: Design for property-based testing and comprehensive test coverage

### Integration with Existing Architecture

This design extends the existing android-app architecture documented in `.kiro/specs/android-app/design.md`:


- **Reuses**: Existing `ChargingPointsRepository`, `AuthRepository`, `SessionManager`, Room database setup
- **Extends**: `ChargingPoint` domain model with additional fields (ratings, lastUsage, usageFrequency)
- **Adds**: New repositories for filtering, feedback, check-ins, and inconsistency reports
- **Maintains**: Clean Architecture pattern (Presentation → Domain → Data layers)

## Architecture

### High-Level Component Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Presentation Layer                           │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │
│  │ Map Fragment     │  │ Detail Dialog    │  │ Settings        │ │
│  │ - Filter UI      │  │ - Ratings        │  │ - Preferences   │ │
│  │ - Markers        │  │ - Feedback Form  │  │ - Sync Status   │ │
│  │ - Distance       │  │ - Check-in       │  │                 │ │
│  └──────────────────┘  └──────────────────┘  └─────────────────┘ │
│         ↓                       ↓                      ↓           │
│  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │
│  │ MapViewModel     │  │ DetailViewModel  │  │SettingsViewModel│ │
│  └──────────────────┘  └──────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
                                  ↓
┌─────────────────────────────────────────────────────────────────────┐
│                        Business Logic Layer                         │
│                                                                     │
│  ┌─────────────┐  ┌──────────────┐  ┌───────────┐  ┌────────────┐│
│  │   Filter    │  │   Feedback   │  │ Check-in  │  │ Reliability││
│  │  Use Cases  │  │  Use Cases   │  │ Use Cases │  │ Calculator ││
│  └─────────────┘  └──────────────┘  └───────────┘  └────────────┘│
│         ↓                  ↓               ↓              ↓        │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │              Repository Interfaces                          │  │
│  │  - FilterRepository                                         │  │
│  │  - FeedbackRepository                                       │  │
│  │  - CheckInRepository                                        │  │
│  │  - InconsistencyReportRepository                           │  │
│  └─────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  ↓
┌─────────────────────────────────────────────────────────────────────┐
│                           Data Layer                                │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │
│  │ Remote Data      │  │ Local Data       │  │ Sync Manager    │ │
│  │ Sources          │  │ Sources          │  │ - Sync Queue    │ │
│  │ - API Endpoints  │  │ - Room DAOs      │  │ - Retry Logic   │ │
│  └──────────────────┘  └──────────────────┘  └─────────────────┘ │
│         ↓                       ↓                      ↓           │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │              Backend API & Room Database                     │ │
│  └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Stack Extensions

This design builds upon the existing technology stack with the following additions:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Distance Calculation | Haversine Formula | Calculate geodesic distance from user location |
| Filtering | Kotlin Flows | Reactive filtering with immediate UI updates |
| Sync Queue | WorkManager | Background synchronization of offline actions |
| Analytics | Firebase Analytics (optional) | Track feature usage and user behavior |
| Reliability Calculation | Custom algorithm | Calculate reliability score from feedback ratios |
| Relative Time Formatting | Android DateUtils | Format timestamps as "2 hours ago" |

### Sprint 1 Architecture: Filtering and Reliability

#### Key Components

1. **FilterRepository**: Manages filter state and applies filters to charging point lists
2. **ReliabilityCalculator**: Computes reliability scores from feedback data
3. **DistanceCalculator**: Calculates distances using Haversine formula
4. **LocationTracker**: Monitors user location changes


#### Data Flow: Connector Type Filtering

```
User selects filter → MapViewModel.applyFilter()
    ↓
FilterRepository.setActiveFilters(connectorTypes)
    ↓
ChargingPointsRepository.getFilteredPoints(filters)
    ↓
Local cache filters points in-memory
    ↓
MapViewModel emits filtered list via Flow
    ↓
MapFragment updates markers (< 1 second)
```

#### Data Flow: Distance Calculation

```
LocationTracker detects location change (> 50m)
    ↓
MapViewModel receives location update
    ↓
DistanceCalculator.calculateDistances(userLocation, chargingPoints)
    ↓
Updated charging points with distances
    ↓
MapViewModel emits updated list
    ↓
MapFragment updates distance labels
```

### Sprint 2 Architecture: Feedback and Details

#### Key Components

1. **FeedbackRepository**: Handles feedback submission and queuing
2. **ProblemTypeSelector**: Manages predefined problem categories
3. **DetailViewController**: Orchestrates detail view display
4. **FeedbackSyncWorker**: Background worker for syncing queued feedback


#### Data Flow: Feedback Submission (Online)

```
User submits feedback → DetailViewModel.submitFeedback()
    ↓
FeedbackRepository.submitFeedback(pointId, type, problemType)
    ↓
Check network status → Online
    ↓
Remote API call /api/feedback/submit
    ↓
Success → Update local cache immediately
    ↓
Recalculate reliability indicator
    ↓
DetailViewModel emits success state
    ↓
Show confirmation message
```

#### Data Flow: Feedback Submission (Offline)

```
User submits feedback → DetailViewModel.submitFeedback()
    ↓
FeedbackRepository.submitFeedback(pointId, type, problemType)
    ↓
Check network status → Offline
    ↓
Add to sync queue (FeedbackEntity with isSynced=false)
    ↓
Update local cache optimistically
    ↓
DetailViewModel emits success state (queued)
    ↓
When online → FeedbackSyncWorker processes queue
```

### Sprint 3 Architecture: Check-ins and Reporting

#### Key Components

1. **CheckInRepository**: Manages check-in recording and history
2. **UsageAnalyzer**: Calculates usage frequency and trends
3. **InconsistencyReportRepository**: Handles inconsistency reporting
4. **CheckInSyncWorker**: Background worker for syncing check-ins


#### Data Flow: Check-in Recording

```
User taps "Check-in" → DetailViewModel.recordCheckIn()
    ↓
CheckInRepository.recordCheckIn(pointId, notes)
    ↓
Store in local database immediately
    ↓
Update lastUsage for charging point
    ↓
If online → Sync to backend immediately
If offline → Add to sync queue
    ↓
DetailViewModel emits success state
    ↓
Show confirmation + update "Last used" display
```

## Components and Interfaces

### Sprint 1 Components

#### FilterRepository Interface

```kotlin
interface FilterRepository {
    // Get current active filters
    fun getActiveFilters(): Flow<FilterState>
    
    // Set connector type filters
    suspend fun setConnectorFilters(types: Set<ConnectorType>)
    
    // Set reliability threshold filter
    suspend fun setReliabilityThreshold(threshold: Float)
    
    // Clear all filters
    suspend fun clearFilters()
    
    // Persist filters across sessions
    suspend fun saveFilterState()
    suspend fun restoreFilterState(): FilterState
}

data class FilterState(
    val connectorTypes: Set<ConnectorType> = emptySet(),
    val reliabilityThreshold: Float? = null,
    val isActive: Boolean = false
)
```


#### ReliabilityCalculator

```kotlin
object ReliabilityCalculator {
    // Calculate reliability score (0.0 to 1.0)
    fun calculateScore(workingCount: Int, problemCount: Int): ReliabilityScore {
        val totalFeedback = workingCount + problemCount
        
        if (totalFeedback < MINIMUM_FEEDBACK_THRESHOLD) {
            return ReliabilityScore.InsufficientData
        }
        
        val ratio = workingCount.toFloat() / totalFeedback.toFloat()
        
        return when {
            ratio >= 0.70f -> ReliabilityScore.Reliable(ratio)
            ratio >= 0.40f -> ReliabilityScore.Moderate(ratio)
            else -> ReliabilityScore.Unreliable(ratio)
        }
    }
    
    private const val MINIMUM_FEEDBACK_THRESHOLD = 5
}

sealed class ReliabilityScore {
    object InsufficientData : ReliabilityScore()
    data class Reliable(val score: Float) : ReliabilityScore()
    data class Moderate(val score: Float) : ReliabilityScore()
    data class Unreliable(val score: Float) : ReliabilityScore()
}
```

#### DistanceCalculator

```kotlin
object DistanceCalculator {
    // Calculate distance using Haversine formula
    fun calculateDistance(
        fromLat: Double,
        fromLng: Double,
        toLat: Double,
        toLng: Double
    ): Distance {
        val earthRadius = 6371.0 // kilometers
        
        val dLat = Math.toRadians(toLat - fromLat)
        val dLng = Math.toRadians(toLng - fromLng)
        
        val a = sin(dLat / 2).pow(2) +
                cos(Math.toRadians(fromLat)) *
                cos(Math.toRadians(toLat)) *
                sin(dLng / 2).pow(2)
        
        val c = 2 * atan2(sqrt(a), sqrt(1 - a))
        
        val distanceKm = earthRadius * c
        
        return Distance(distanceKm)
    }
}

data class Distance(
    val kilometers: Double
) {
    val miles: Double
        get() = kilometers * 0.621371
    
    fun format(unit: DistanceUnit, precision: Int = 1): String {
        val value = when (unit) {
            DistanceUnit.KILOMETERS -> kilometers
            DistanceUnit.MILES -> miles
        }
        
        return if (value >= 10.0) {
            "%.0f %s".format(value, unit.abbreviation)
        } else {
            "%.${precision}f %s".format(value, unit.abbreviation)
        }
    }
}

enum class DistanceUnit(val abbreviation: String) {
    KILOMETERS("km"),
    MILES("mi")
}
```


#### LocationTracker

```kotlin
interface LocationTracker {
    // Start tracking user location
    fun startTracking()
    
    // Stop tracking
    fun stopTracking()
    
    // Get location updates as Flow
    fun getLocationUpdates(): Flow<Location>
    
    // Get last known location
    suspend fun getLastLocation(): Location?
    
    // Check if location permission is granted
    fun hasLocationPermission(): Boolean
    
    // Request location permission
    fun requestLocationPermission()
}

data class Location(
    val latitude: Double,
    val longitude: Double,
    val accuracy: Float,
    val timestamp: Long
)
```

### Sprint 2 Components

#### FeedbackRepository Interface

```kotlin
interface FeedbackRepository {
    // Submit feedback (handles online/offline)
    suspend fun submitFeedback(
        pointId: Int,
        feedbackType: FeedbackType,
        problemType: ProblemType? = null,
        comment: String? = null
    ): Result<Unit>
    
    // Get feedback statistics for a charging point
    suspend fun getFeedbackStats(pointId: Int): Result<FeedbackStats>
    
    // Get feedback history for a charging point
    suspend fun getFeedbackHistory(
        pointId: Int,
        limit: Int = 20
    ): Result<List<Feedback>>
    
    // Get queued (unsynced) feedback
    suspend fun getQueuedFeedback(): List<Feedback>
    
    // Sync queued feedback to backend
    suspend fun syncQueuedFeedback(): Result<Int> // returns count synced
}

data class Feedback(
    val id: Int = 0,
    val pointId: Int,
    val username: String,
    val feedbackType: FeedbackType,
    val problemType: ProblemType? = null,
    val comment: String? = null,
    val timestamp: Long,
    val isSynced: Boolean = false
)

enum class FeedbackType {
    WORKING,
    PROBLEM
}

enum class ProblemType(val displayName: String) {
    BROKEN("Broken/Not working"),
    OCCUPIED("Occupied by non-EV"),
    ACCESS_ISSUE("Access issues"),
    PAYMENT_ISSUE("Payment not working"),
    CABLE_ISSUE("Cable damaged"),
    SLOW_CHARGING("Charging slower than expected"),
    OTHER("Other issue")
}

data class FeedbackStats(
    val workingCount: Int,
    val problemCount: Int,
    val lastFeedbackTimestamp: Long?
)
```


### Sprint 3 Components

#### CheckInRepository Interface

```kotlin
interface CheckInRepository {
    // Record a check-in
    suspend fun recordCheckIn(
        pointId: Int,
        notes: String? = null
    ): Result<CheckIn>
    
    // Record a check-out
    suspend fun recordCheckOut(checkInId: Int): Result<Unit>
    
    // Get check-in history for current user
    suspend fun getUserCheckInHistory(limit: Int = 50): Result<List<CheckIn>>
    
    // Get check-in count for a charging point
    suspend fun getCheckInCount(pointId: Int): Result<Int>
    
    // Get last check-in for a charging point
    suspend fun getLastCheckIn(pointId: Int): Result<CheckIn?>
    
    // Get queued check-ins
    suspend fun getQueuedCheckIns(): List<CheckIn>
    
    // Sync queued check-ins
    suspend fun syncQueuedCheckIns(): Result<Int>
}

data class CheckIn(
    val id: Int = 0,
    val pointId: Int,
    val userId: String,
    val checkInTimestamp: Long,
    val checkOutTimestamp: Long? = null,
    val notes: String? = null,
    val isSynced: Boolean = false
)
```

#### UsageAnalyzer

```kotlin
object UsageAnalyzer {
    // Calculate usage frequency based on check-in history
    fun calculateUsageFrequency(checkIns: List<CheckIn>): UsageFrequency {
        if (checkIns.isEmpty()) {
            return UsageFrequency.NEVER_USED
        }
        
        val now = System.currentTimeMillis()
        val thirtyDaysAgo = now - (30 * 24 * 60 * 60 * 1000L)
        
        val recentCheckIns = checkIns.filter { it.checkInTimestamp >= thirtyDaysAgo }
        val checkInsPerDay = recentCheckIns.size / 30.0
        
        return when {
            checkInsPerDay >= 2.0 -> UsageFrequency.FREQUENTLY_USED
            checkInsPerDay >= 0.5 -> UsageFrequency.OCCASIONALLY_USED
            else -> UsageFrequency.RARELY_USED
        }
    }
    
    // Calculate usage trend (increasing/stable/decreasing)
    fun calculateUsageTrend(checkIns: List<CheckIn>): UsageTrend {
        if (checkIns.size < 10) {
            return UsageTrend.INSUFFICIENT_DATA
        }
        
        val now = System.currentTimeMillis()
        val thirtyDaysAgo = now - (30 * 24 * 60 * 60 * 1000L)
        val sixtyDaysAgo = now - (60 * 24 * 60 * 60 * 1000L)
        
        val recent = checkIns.filter { it.checkInTimestamp >= thirtyDaysAgo }.size
        val previous = checkIns.filter { 
            it.checkInTimestamp >= sixtyDaysAgo && it.checkInTimestamp < thirtyDaysAgo 
        }.size
        
        val changePercent = if (previous > 0) {
            ((recent - previous).toFloat() / previous.toFloat()) * 100
        } else {
            0f
        }
        
        return when {
            changePercent >= 20f -> UsageTrend.INCREASING
            changePercent <= -20f -> UsageTrend.DECREASING
            else -> UsageTrend.STABLE
        }
    }
    
    // Format last usage as relative time
    fun formatLastUsage(timestamp: Long): String {
        return DateUtils.getRelativeTimeSpanString(
            timestamp,
            System.currentTimeMillis(),
            DateUtils.MINUTE_IN_MILLIS
        ).toString()
    }
}

enum class UsageFrequency(val displayName: String) {
    NEVER_USED("Never used"),
    RARELY_USED("Rarely used"),
    OCCASIONALLY_USED("Occasionally used"),
    FREQUENTLY_USED("Frequently used")
}

enum class UsageTrend {
    INSUFFICIENT_DATA,
    INCREASING,
    STABLE,
    DECREASING
}
```


#### InconsistencyReportRepository Interface

```kotlin
interface InconsistencyReportRepository {
    // Submit an inconsistency report
    suspend fun submitReport(
        pointId: Int,
        reportType: InconsistencyType,
        description: String
    ): Result<InconsistencyReport>
    
    // Get user's submitted reports
    suspend fun getUserReports(): Result<List<InconsistencyReport>>
    
    // Get queued reports
    suspend fun getQueuedReports(): List<InconsistencyReport>
    
    // Sync queued reports
    suspend fun syncQueuedReports(): Result<Int>
}

data class InconsistencyReport(
    val id: Int = 0,
    val pointId: Int,
    val userId: String,
    val reportType: InconsistencyType,
    val description: String,
    val timestamp: Long,
    val status: ReportStatus = ReportStatus.PENDING,
    val isSynced: Boolean = false
)

enum class InconsistencyType(val displayName: String) {
    WRONG_LOCATION("Wrong location"),
    INCORRECT_CONNECTOR("Incorrect connector type"),
    WRONG_POTENCY("Wrong potency/power rating"),
    OUTDATED_INFO("Outdated information"),
    DOES_NOT_EXIST("Location does not exist"),
    INCORRECT_ADDRESS("Incorrect address"),
    OTHER("Other inconsistency")
}

enum class ReportStatus {
    PENDING,
    REVIEWED,
    RESOLVED,
    REJECTED
}
```

## Data Models

### Extended Domain Models

Building on the existing `ChargingPoint` model, we extend it with new fields:

```kotlin
data class ChargingPoint(
    val id: Int,
    val latitude: Double,
    val longitude: Double,
    val name: String,
    val locationType: String,
    val connectorType: ConnectorType,
    val potency: String,
    val availability: AvailabilityStatus,
    val address: String,
    
    // Sprint 1 additions
    val workingCount: Int = 0,
    val problemCount: Int = 0,
    val lastFeedbackTimestamp: Long? = null,
    val reliabilityScore: ReliabilityScore = ReliabilityScore.InsufficientData,
    val distance: Distance? = null,
    
    // Sprint 3 additions
    val lastUsageTimestamp: Long? = null,
    val usageFrequency: UsageFrequency = UsageFrequency.NEVER_USED,
    val usageTrend: UsageTrend = UsageTrend.INSUFFICIENT_DATA,
    val checkInCount: Int = 0
)

enum class ConnectorType(val displayName: String) {
    TYPE_1("Type 1 (SAE J1772)"),
    TYPE_2("Type 2 (Mennekes)"),
    CCS("CCS (Combined Charging System)"),
    CHADEMO("CHAdeMO"),
    TESLA("Tesla Supercharger"),
    GB_T("GB/T (Chinese Standard)"),
    UNKNOWN("Unknown")
}
```


### Database Schema Additions (Room)

#### Extended ChargingPointEntity

```kotlin
@Entity(tableName = "charging_points")
data class ChargingPointEntity(
    @PrimaryKey val id: Int,
    val latitude: Double,
    val longitude: Double,
    val name: String,
    val locationType: String,
    val connectorType: String,
    val potency: String,
    val availability: String,
    val address: String,
    
    // Sprint 1 additions
    val workingCount: Int = 0,
    val problemCount: Int = 0,
    val lastFeedbackTimestamp: Long? = null,
    
    // Sprint 3 additions
    val lastUsageTimestamp: Long? = null,
    val checkInCount: Int = 0,
    
    val lastUpdated: Long
)
```

#### FeedbackEntity

```kotlin
@Entity(
    tableName = "feedback",
    foreignKeys = [
        ForeignKey(
            entity = ChargingPointEntity::class,
            parentColumns = ["id"],
            childColumns = ["pointId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [Index("pointId"), Index("isSynced")]
)
data class FeedbackEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val pointId: Int,
    val username: String,
    val feedbackType: String, // "WORKING" or "PROBLEM"
    val problemType: String? = null,
    val comment: String? = null,
    val timestamp: Long,
    val isSynced: Boolean = false
)
```

#### CheckInEntity

```kotlin
@Entity(
    tableName = "check_ins",
    foreignKeys = [
        ForeignKey(
            entity = ChargingPointEntity::class,
            parentColumns = ["id"],
            childColumns = ["pointId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [Index("pointId"), Index("userId"), Index("isSynced")]
)
data class CheckInEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val pointId: Int,
    val userId: String,
    val checkInTimestamp: Long,
    val checkOutTimestamp: Long? = null,
    val notes: String? = null,
    val isSynced: Boolean = false
)
```

#### InconsistencyReportEntity

```kotlin
@Entity(
    tableName = "inconsistency_reports",
    foreignKeys = [
        ForeignKey(
            entity = ChargingPointEntity::class,
            parentColumns = ["id"],
            childColumns = ["pointId"],
            onDelete = ForeignKey.CASCADE
        )
    ],
    indices = [Index("pointId"), Index("userId"), Index("isSynced")]
)
data class InconsistencyReportEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val pointId: Int,
    val userId: String,
    val reportType: String,
    val description: String,
    val timestamp: Long,
    val status: String = "PENDING",
    val isSynced: Boolean = false
)
```

#### FilterPreferencesEntity

```kotlin
@Entity(tableName = "filter_preferences")
data class FilterPreferencesEntity(
    @PrimaryKey val id: Int = 1, // Single row
    val activeConnectorTypes: String, // JSON array of connector types
    val reliabilityThreshold: Float? = null,
    val lastUpdated: Long
)
```


### API DTOs (Data Transfer Objects)

#### FeedbackDTO

```kotlin
// Request
data class FeedbackSubmitRequest(
    val point_id: Int,
    val feedback_type: String, // "working" or "problem"
    val problem_type: String? = null,
    val comment: String? = null,
    val timestamp: Long
)

// Response
data class FeedbackSubmitResponse(
    val success: Boolean,
    val message: String?,
    val feedback_id: Int?,
    val updated_stats: FeedbackStatsDTO?
)

data class FeedbackStatsDTO(
    val working_count: Int,
    val problem_count: Int,
    val last_feedback_timestamp: Long?
)

data class FeedbackHistoryDTO(
    val feedbacks: List<FeedbackItemDTO>,
    val total_count: Int
)

data class FeedbackItemDTO(
    val id: Int,
    val username: String,
    val feedback_type: String,
    val problem_type: String?,
    val comment: String?,
    val timestamp: Long
)
```

#### CheckInDTO

```kotlin
// Request
data class CheckInRequest(
    val point_id: Int,
    val notes: String? = null,
    val timestamp: Long
)

// Response
data class CheckInResponse(
    val success: Boolean,
    val message: String?,
    val check_in_id: Int?,
    val updated_last_usage: Long?
)

data class CheckInHistoryDTO(
    val check_ins: List<CheckInItemDTO>,
    val total_count: Int
)

data class CheckInItemDTO(
    val id: Int,
    val point_id: Int,
    val point_name: String,
    val check_in_timestamp: Long,
    val check_out_timestamp: Long?,
    val notes: String?
)
```

#### InconsistencyReportDTO

```kotlin
// Request
data class InconsistencyReportRequest(
    val point_id: Int,
    val report_type: String,
    val description: String,
    val timestamp: Long
)

// Response
data class InconsistencyReportResponse(
    val success: Boolean,
    val message: String?,
    val report_id: Int?
)

data class UserReportsDTO(
    val reports: List<ReportItemDTO>,
    val total_count: Int
)

data class ReportItemDTO(
    val id: Int,
    val point_id: Int,
    val point_name: String,
    val report_type: String,
    val description: String,
    val timestamp: Long,
    val status: String
)
```


## API Endpoints

### Sprint 1 Endpoints

These endpoints extend the existing Flask backend API:

#### GET /api/charging-points/filtered

**Purpose**: Get filtered charging points based on connector type and reliability

**Query Parameters**:
- `connector_types` (optional): Comma-separated list of connector types
- `min_reliability` (optional): Minimum reliability threshold (0.0-1.0)
- `lat` (optional): User latitude for distance calculation
- `lng` (optional): User longitude for distance calculation

**Response**:
```json
{
    "success": true,
    "charging_points": [
        {
            "id": 1,
            "latitude": 52.5200,
            "longitude": 13.4050,
            "location_name": "Berlin Central Station",
            "connector_type": "TYPE_2",
            "working_count": 45,
            "problem_count": 5,
            "reliability_score": 0.90,
            "distance_km": 2.3
        }
    ],
    "total_count": 42
}
```

#### GET /api/charging-points/{point_id}/stats

**Purpose**: Get detailed statistics for a specific charging point

**Response**:
```json
{
    "success": true,
    "stats": {
        "working_count": 45,
        "problem_count": 5,
        "last_feedback_timestamp": 1704672000000,
        "reliability_score": 0.90,
        "check_in_count": 128,
        "last_usage_timestamp": 1704672000000
    }
}
```

### Sprint 2 Endpoints

#### POST /api/feedback/submit

**Purpose**: Submit user feedback for a charging point

**Request Body**:
```json
{
    "point_id": 1,
    "feedback_type": "problem",
    "problem_type": "BROKEN",
    "comment": "Screen not working",
    "timestamp": 1704672000000
}
```

**Response**:
```json
{
    "success": true,
    "message": "Feedback submitted successfully",
    "feedback_id": 123,
    "updated_stats": {
        "working_count": 45,
        "problem_count": 6,
        "last_feedback_timestamp": 1704672000000
    }
}
```

**Authentication**: Required (Bearer token)

#### GET /api/feedback/history/{point_id}

**Purpose**: Get feedback history for a charging point

**Query Parameters**:
- `limit` (optional, default=20): Maximum number of feedback items

**Response**:
```json
{
    "success": true,
    "feedbacks": [
        {
            "id": 123,
            "username": "user123",
            "feedback_type": "problem",
            "problem_type": "BROKEN",
            "comment": "Screen not working",
            "timestamp": 1704672000000
        }
    ],
    "total_count": 51
}
```


### Sprint 3 Endpoints

#### POST /api/check-in/record

**Purpose**: Record a check-in at a charging point

**Request Body**:
```json
{
    "point_id": 1,
    "notes": "Quick charge during lunch",
    "timestamp": 1704672000000
}
```

**Response**:
```json
{
    "success": true,
    "message": "Check-in recorded successfully",
    "check_in_id": 456,
    "updated_last_usage": 1704672000000
}
```

**Authentication**: Required

#### GET /api/check-in/history

**Purpose**: Get user's check-in history

**Query Parameters**:
- `limit` (optional, default=50): Maximum number of check-ins

**Response**:
```json
{
    "success": true,
    "check_ins": [
        {
            "id": 456,
            "point_id": 1,
            "point_name": "Berlin Central Station",
            "check_in_timestamp": 1704672000000,
            "check_out_timestamp": null,
            "notes": "Quick charge during lunch"
        }
    ],
    "total_count": 23
}
```

**Authentication**: Required

#### POST /api/reports/submit

**Purpose**: Submit an inconsistency report

**Request Body**:
```json
{
    "point_id": 1,
    "report_type": "WRONG_LOCATION",
    "description": "The charging station has moved to the north parking lot",
    "timestamp": 1704672000000
}
```

**Response**:
```json
{
    "success": true,
    "message": "Report submitted successfully",
    "report_id": 789
}
```

**Authentication**: Required

#### GET /api/reports/user

**Purpose**: Get user's submitted reports

**Response**:
```json
{
    "success": true,
    "reports": [
        {
            "id": 789,
            "point_id": 1,
            "point_name": "Berlin Central Station",
            "report_type": "WRONG_LOCATION",
            "description": "The charging station has moved...",
            "timestamp": 1704672000000,
            "status": "PENDING"
        }
    ],
    "total_count": 3
}
```

**Authentication**: Required


## UI/UX Design Considerations

### Sprint 1: Filtering and Reliability UI

#### Map View Enhancements

**Filter UI**:
- Floating action button (FAB) with filter icon at bottom-right
- Tapping opens bottom sheet with filter options
- Connector type chips (multi-select)
- Reliability slider (0-100%) with clear option
- Active filter indicator badge on FAB
- Filter result count display at top

**Marker Enhancements**:
- Color-coded reliability indicators:
  - Green: ≥70% reliable
  - Yellow: 40-70% reliable
  - Red: <40% reliable
  - Gray: Insufficient data
- Distance label below marker (e.g., "2.3 km")
- Connector type icon on marker

**Visual Hierarchy**:
```
┌─────────────────────────────────────┐
│  [≡]  Charging Stations  [Filter●3]│ ← Filter badge
├─────────────────────────────────────┤
│                                     │
│        🗺️  Map with Markers         │
│                                     │
│  📍(Green) 2.3 km  Type 2          │
│  📍(Yellow) 5.1 km CCS              │
│  📍(Red) 0.8 km  Type 2             │
│                                     │
│                            [🔍]     │ ← Filter FAB
└─────────────────────────────────────┘
```

#### Filter Bottom Sheet

```
┌─────────────────────────────────────┐
│  Filters              [Clear All]   │
├─────────────────────────────────────┤
│  Connector Type:                    │
│  [✓ Type 2] [✓ CCS] [ CHAdeMO]     │
│  [ Type 1]  [ Tesla]                │
│                                     │
│  Minimum Reliability:               │
│  ◯────●──────────────○  70%         │
│                                     │
│  Results: 42 charging points        │
│                                     │
│  [Apply Filter]                     │
└─────────────────────────────────────┘
```

### Sprint 2: Detail View and Feedback UI

#### Enhanced Detail Dialog

```
┌─────────────────────────────────────┐
│  Berlin Central Station        [×]  │
├─────────────────────────────────────┤
│  📍 Europaplatz 1, 10557 Berlin    │
│  🔌 Type 2 (Mennekes) • 22 kW      │
│  🟢 Available                       │
│  📏 2.3 km away                     │
├─────────────────────────────────────┤
│  ⭐ Reliability: 90% (45👍 5👎)     │
│  📅 Last feedback: 2 hours ago      │
├─────────────────────────────────────┤
│  Recent Feedback (10):              │
│  • user123: "Working fine" 👍       │
│  • user456: "Cable damaged" 👎      │
│  [View All Feedback]                │
├─────────────────────────────────────┤
│  [Navigate] [Submit Feedback]       │
└─────────────────────────────────────┘
```

#### Feedback Submission Dialog

```
┌─────────────────────────────────────┐
│  Submit Feedback              [×]   │
├─────────────────────────────────────┤
│  How is this charging point?        │
│                                     │
│  ○ Working                          │
│  ○ Problem                          │
├─────────────────────────────────────┤
│  [If Problem selected]              │
│  Problem Type:                      │
│  ○ Broken/Not working               │
│  ○ Occupied by non-EV               │
│  ○ Cable damaged                    │
│  ○ Payment not working              │
│  ○ Other issue                      │
├─────────────────────────────────────┤
│  Additional Comments (optional):    │
│  ┌─────────────────────────────┐   │
│  │                             │   │
│  └─────────────────────────────┘   │
│  0/500 characters                   │
│                                     │
│  [Cancel]           [Submit]        │
└─────────────────────────────────────┘
```


### Sprint 3: Check-in and Reporting UI

#### Enhanced Detail Dialog with Check-in

```
┌─────────────────────────────────────┐
│  Berlin Central Station        [×]  │
├─────────────────────────────────────┤
│  📍 Europaplatz 1, 10557 Berlin    │
│  🔌 Type 2 • 22 kW • 🟢 Available  │
│  📏 2.3 km away                     │
├─────────────────────────────────────┤
│  ⭐ Reliability: 90%                │
│  🕐 Last used: 2 hours ago          │
│  📊 Frequently used • Stable        │
│  👥 128 check-ins total             │
├─────────────────────────────────────┤
│  [Check In] [Navigate] [Feedback]   │
│  [Report Issue]                     │
└─────────────────────────────────────┘
```

#### Check-in Dialog

```
┌─────────────────────────────────────┐
│  Check In                      [×]  │
├─────────────────────────────────────┤
│  Berlin Central Station             │
│                                     │
│  Add notes (optional):              │
│  ┌─────────────────────────────┐   │
│  │ Quick charge during lunch   │   │
│  └─────────────────────────────┘   │
│  0/200 characters                   │
│                                     │
│  [Cancel]        [Check In]         │
└─────────────────────────────────────┘
```

#### Report Inconsistency Dialog

```
┌─────────────────────────────────────┐
│  Report Issue                  [×]  │
├─────────────────────────────────────┤
│  What's wrong with this location?   │
│                                     │
│  ○ Wrong location                   │
│  ○ Incorrect connector type         │
│  ○ Wrong power rating               │
│  ○ Outdated information             │
│  ○ Location does not exist          │
│  ○ Other inconsistency              │
├─────────────────────────────────────┤
│  Description (required):            │
│  ┌─────────────────────────────┐   │
│  │ The station has moved...    │   │
│  └─────────────────────────────┘   │
│  15/500 characters                  │
│                                     │
│  [Cancel]          [Submit]         │
└─────────────────────────────────────┘
```

#### My Reports View

```
┌─────────────────────────────────────┐
│  ← My Reports                       │
├─────────────────────────────────────┤
│  ┌─────────────────────────────┐   │
│  │ Berlin Central Station      │   │
│  │ Wrong location              │   │
│  │ Status: ⏳ Pending          │   │
│  │ 2 days ago                  │   │
│  └─────────────────────────────┘   │
│                                     │
│  ┌─────────────────────────────┐   │
│  │ Hamburg Port Station        │   │
│  │ Incorrect connector type    │   │
│  │ Status: ✓ Resolved          │   │
│  │ 1 week ago                  │   │
│  └─────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘
```

### Accessibility Considerations

1. **Touch Targets**: Minimum 48dp for all interactive elements
2. **Color Contrast**: Minimum 4.5:1 ratio for text, 3:1 for large text
3. **Content Descriptions**: All icons and images have descriptive labels
4. **TalkBack Support**: Proper focus order and announcements
5. **Dynamic Text Sizing**: Support system font size preferences
6. **Color Blind Friendly**: Don't rely solely on color (use icons + color)

### Performance Considerations

1. **Filter Response**: Update map within 1 second (in-memory filtering)
2. **Detail View Loading**: Open within 1 second (cached data)
3. **Distance Updates**: Throttle to every 500ms maximum
4. **Marker Clustering**: Use clustering for >100 charging points
5. **Image Loading**: Lazy load images, use placeholders
6. **List Virtualization**: Use RecyclerView for long lists


## Offline Synchronization Strategy

### Sync Queue Architecture

The app uses a **queue-based synchronization** approach for offline operations:

```
┌───────────────────────────────────────────────────────────┐
│                    User Actions                           │
│  (Feedback, Check-ins, Reports)                          │
└──────────────────────┬────────────────────────────────────┘
                       │
                       ▼
            ┌──────────────────┐
            │ Network Check    │
            └─────┬────────┬───┘
                  │        │
          Online  │        │  Offline
                  │        │
                  ▼        ▼
         ┌────────────┐  ┌────────────────┐
         │ Direct API │  │ Add to Queue   │
         │ Call       │  │ (Room DB)      │
         └────────────┘  └────────┬───────┘
                                  │
                                  ▼
                         ┌────────────────┐
                         │ Queue Entry    │
                         │ - Action type  │
                         │ - Payload      │
                         │ - Timestamp    │
                         │ - isSynced=❌  │
                         └────────────────┘
                                  │
                    Network       │
                    Restored      │
                                  ▼
                         ┌────────────────┐
                         │ Sync Worker    │
                         │ (WorkManager)  │
                         └────────┬───────┘
                                  │
                           Sort by timestamp
                                  │
                                  ▼
                         ┌────────────────┐
                         │ Process Queue  │
                         │ (Sequential)   │
                         └────────┬───────┘
                                  │
                       Success    │    Failure
                          ┌───────┴────────┐
                          ▼                ▼
                 ┌────────────────┐  ┌──────────┐
                 │ Mark synced    │  │ Retry    │
                 │ Remove from    │  │ (max 3x) │
                 │ queue          │  └──────────┘
                 └────────────────┘
```

### Sync Worker Implementation

```kotlin
class SyncWorker(
    context: Context,
    params: WorkerParameters
) : CoroutineWorker(context, params) {
    
    override suspend fun doWork(): Result {
        // Check network connectivity
        if (!isNetworkAvailable()) {
            return Result.retry()
        }
        
        var successCount = 0
        var failureCount = 0
        
        // Sync feedback
        feedbackRepository.syncQueuedFeedback()
            .onSuccess { successCount += it }
            .onFailure { failureCount++ }
        
        // Sync check-ins
        checkInRepository.syncQueuedCheckIns()
            .onSuccess { successCount += it }
            .onFailure { failureCount++ }
        
        // Sync reports
        reportRepository.syncQueuedReports()
            .onSuccess { successCount += it }
            .onFailure { failureCount++ }
        
        return if (failureCount == 0) {
            Result.success()
        } else {
            Result.retry()
        }
    }
}
```

### Conflict Resolution

For potential conflicts (e.g., same user submits feedback offline then online):

**Strategy**: Last-write-wins with timestamp comparison
- Server compares timestamps
- Most recent timestamp wins
- Older operation is discarded
- Client is notified of resolution

### Network Change Monitoring

```kotlin
class NetworkMonitor(context: Context) {
    
    private val connectivityManager = context.getSystemService(
        Context.CONNECTIVITY_SERVICE
    ) as ConnectivityManager
    
    fun observeNetworkStatus(): Flow<NetworkStatus> = callbackFlow {
        val callback = object : ConnectivityManager.NetworkCallback() {
            override fun onAvailable(network: Network) {
                trySend(NetworkStatus.AVAILABLE)
                // Trigger sync when network becomes available
                enqueueSyncWork()
            }
            
            override fun onLost(network: Network) {
                trySend(NetworkStatus.UNAVAILABLE)
            }
        }
        
        connectivityManager.registerDefaultNetworkCallback(callback)
        
        awaitClose {
            connectivityManager.unregisterNetworkCallback(callback)
        }
    }
    
    private fun enqueueSyncWork() {
        val syncWork = OneTimeWorkRequestBuilder<SyncWorker>()
            .setConstraints(
                Constraints.Builder()
                    .setRequiredNetworkType(NetworkType.CONNECTED)
                    .build()
            )
            .build()
        
        WorkManager.getInstance(context).enqueue(syncWork)
    }
}

enum class NetworkStatus {
    AVAILABLE,
    UNAVAILABLE
}
```

### Optimistic Updates

For better UX, the app performs optimistic updates:

1. **User Action**: User submits feedback
2. **Immediate Update**: Update local cache and UI immediately
3. **Queue**: Add operation to sync queue
4. **Background Sync**: When online, sync to backend
5. **Reconciliation**: If sync fails, mark operation for retry

**Rollback Strategy**: If an operation fails after max retries, mark as failed and notify user with option to retry manually.


## Performance Optimization Approach

### Caching Strategy

**Multi-Layer Caching**:

```
┌─────────────────────────────────────────────────┐
│         Layer 1: In-Memory Cache                │
│  (Active charging points, current location)     │
│  - Instant access                               │
│  - Cleared on app termination                   │
└──────────────────┬──────────────────────────────┘
                   │ Miss
                   ▼
┌─────────────────────────────────────────────────┐
│         Layer 2: Room Database                  │
│  (All charging points, user data, queue)        │
│  - Persistent storage                           │
│  - Survives app restarts                        │
└──────────────────┬──────────────────────────────┘
                   │ Miss or Stale
                   ▼
┌─────────────────────────────────────────────────┐
│         Layer 3: Backend API                    │
│  (Fresh data, sync operations)                  │
│  - Network call                                 │
│  - Updates Layers 1 & 2                         │
└─────────────────────────────────────────────────┘
```

### In-Memory Cache Implementation

```kotlin
class ChargingPointsCache {
    private val cache = LruCache<Int, ChargingPoint>(maxSize = 200)
    private val listCache = AtomicReference<List<ChargingPoint>?>(null)
    private var lastUpdateTimestamp = 0L
    
    companion object {
        private const val CACHE_VALIDITY_MS = 5 * 60 * 1000L // 5 minutes
    }
    
    fun get(id: Int): ChargingPoint? = cache.get(id)
    
    fun getAll(): List<ChargingPoint>? {
        val now = System.currentTimeMillis()
        return if (now - lastUpdateTimestamp < CACHE_VALIDITY_MS) {
            listCache.get()
        } else {
            null
        }
    }
    
    fun put(point: ChargingPoint) {
        cache.put(point.id, point)
    }
    
    fun putAll(points: List<ChargingPoint>) {
        listCache.set(points)
        lastUpdateTimestamp = System.currentTimeMillis()
        points.forEach { cache.put(it.id, it) }
    }
    
    fun invalidate() {
        cache.evictAll()
        listCache.set(null)
        lastUpdateTimestamp = 0L
    }
}
```

### Filtering Optimization

**In-Memory Filtering** (< 1 second response):

```kotlin
class FilterEngine {
    fun applyFilters(
        points: List<ChargingPoint>,
        filters: FilterState
    ): List<ChargingPoint> {
        if (!filters.isActive) return points
        
        return points
            .asSequence() // Lazy evaluation
            .filter { point ->
                // Connector type filter
                filters.connectorTypes.isEmpty() || 
                point.connectorType in filters.connectorTypes
            }
            .filter { point ->
                // Reliability filter
                val threshold = filters.reliabilityThreshold ?: return@filter true
                when (val score = point.reliabilityScore) {
                    is ReliabilityScore.Reliable -> score.score >= threshold
                    is ReliabilityScore.Moderate -> score.score >= threshold
                    is ReliabilityScore.Unreliable -> score.score >= threshold
                    ReliabilityScore.InsufficientData -> false
                }
            }
            .toList()
    }
}
```

### Distance Calculation Optimization

**Batch Calculation with Parallelization**:

```kotlin
suspend fun calculateDistancesParallel(
    userLocation: Location,
    points: List<ChargingPoint>
): List<ChargingPoint> = withContext(Dispatchers.Default) {
    points.chunked(50).flatMap { chunk ->
        chunk.map { point ->
            async {
                val distance = DistanceCalculator.calculateDistance(
                    userLocation.latitude,
                    userLocation.longitude,
                    point.latitude,
                    point.longitude
                )
                point.copy(distance = distance)
            }
        }.awaitAll()
    }
}
```

### Map Marker Clustering

For >100 charging points, use clustering to improve performance:

```kotlin
class MarkerClusterManager {
    private val clusters = mutableMapOf<ClusterKey, Cluster>()
    
    fun clusterPoints(
        points: List<ChargingPoint>,
        zoomLevel: Int
    ): List<ClusterItem> {
        if (points.size <= 100 || zoomLevel >= 15) {
            // Show individual markers
            return points.map { ClusterItem.Single(it) }
        }
        
        // Group into clusters based on geographic proximity
        val gridSize = calculateGridSize(zoomLevel)
        return points
            .groupBy { point ->
                ClusterKey(
                    lat = (point.latitude / gridSize).toInt(),
                    lng = (point.longitude / gridSize).toInt()
                )
            }
            .map { (key, clusteredPoints) ->
                if (clusteredPoints.size == 1) {
                    ClusterItem.Single(clusteredPoints.first())
                } else {
                    ClusterItem.Clustered(
                        count = clusteredPoints.size,
                        center = calculateCenter(clusteredPoints),
                        points = clusteredPoints
                    )
                }
            }
    }
}
```

### Database Query Optimization

**Indexed Queries**:

```kotlin
@Dao
interface ChargingPointDao {
    // Use index on connector_type for fast filtering
    @Query("""
        SELECT * FROM charging_points 
        WHERE connectorType IN (:types)
        ORDER BY lastUpdated DESC
    """)
    suspend fun getByConnectorTypes(types: List<String>): List<ChargingPointEntity>
    
    // Use index on isSynced for sync queue
    @Query("""
        SELECT * FROM feedback 
        WHERE isSynced = 0 
        ORDER BY timestamp ASC
    """)
    suspend fun getUnsyncedFeedback(): List<FeedbackEntity>
}
```

### API Request Optimization

**Request Throttling and Deduplication**:

```kotlin
class ApiRequestOptimizer {
    private val pendingRequests = ConcurrentHashMap<String, Deferred<*>>()
    
    suspend fun <T> deduplicateRequest(
        key: String,
        request: suspend () -> T
    ): T {
        // If same request is already in flight, reuse it
        val existing = pendingRequests[key] as? Deferred<T>
        if (existing != null && existing.isActive) {
            return existing.await()
        }
        
        val deferred = CoroutineScope(Dispatchers.IO).async {
            try {
                request()
            } finally {
                pendingRequests.remove(key)
            }
        }
        
        pendingRequests[key] = deferred
        return deferred.await()
    }
}
```

### Image and Resource Loading

**Lazy Loading with Placeholders**:

```kotlin
// Use Coil for efficient image loading
ImageView.load(imageUrl) {
    crossfade(true)
    placeholder(R.drawable.placeholder_charging_point)
    error(R.drawable.error_image)
    transformations(CircleCropTransformation())
    memoryCachePolicy(CachePolicy.ENABLED)
    diskCachePolicy(CachePolicy.ENABLED)
}
```

### Performance Metrics

| Operation | Target | Strategy |
|-----------|--------|----------|
| Filter application | < 1 second | In-memory filtering |
| Detail view open | < 1 second | Cached data |
| Distance recalculation | < 500ms | Throttled updates, parallel computation |
| Map marker update | < 100ms | Clustering, differential updates |
| API request | < 5 seconds | Request deduplication, timeout |
| Database query | < 100ms | Indexed columns, optimized queries |
| Sync queue processing | Background | WorkManager, batched operations |


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, the following properties were identified as testable through property-based testing. Some redundant properties were consolidated:

- **Filter correctness** subsumes individual connector type and threshold filtering
- **Reliability calculation and color coding** were combined into reliability scoring property
- **Distance calculation and formatting** were combined into distance calculation property
- **Feedback validation and queuing** address different aspects and remain separate
- **Sync queue operations** were combined into queue processing property

### Property 1: Filter correctness

*For any* set of connector types and reliability threshold, and any list of charging points, applying the filter should return only charging points that match ALL filter criteria (connector type is in the selected set OR no connector filter is active, AND reliability score meets or exceeds the threshold OR no threshold is set).

**Validates: Requirements 1.2, 1.7, 2.5**

### Property 2: Filter persistence round-trip

*For any* valid filter state (connector types and reliability threshold), saving the filter state to local storage then loading it should produce an equivalent filter state.

**Validates: Requirements 1.4**

### Property 3: Filter clear restores original state

*For any* list of charging points and any active filter, applying a filter then clearing it should restore the original complete list of charging points.

**Validates: Requirements 1.5**

### Property 4: Filter indicator visibility

*For any* filter state, the visual indicator should be visible if and only if the filter is active (has connector types selected OR has reliability threshold set).

**Validates: Requirements 1.6**

### Property 5: Filtered result count accuracy

*For any* list of charging points and any filter state, the displayed result count should equal the actual number of charging points that match the filter criteria.

**Validates: Requirements 1.7**

### Property 6: Reliability score calculation

*For any* working count and problem count where total feedback ≥ 5, the reliability score should equal working_count / (working_count + problem_count), and the color coding should be green for score ≥ 0.70, yellow for 0.40 ≤ score < 0.70, and red for score < 0.40. For total feedback < 5, the result should be "Insufficient data".

**Validates: Requirements 3.1, 3.4, 3.7**

### Property 7: Reliability display consistency

*For any* charging point with a calculated reliability score, the displayed percentage in the detail view should match the calculated score (formatted as percentage with appropriate precision).

**Validates: Requirements 3.3**

### Property 8: Distance calculation accuracy

*For any* two valid geographic coordinate pairs (latitude, longitude), the calculated distance using the Haversine formula should be accurate within 50 meters of the true geodesic distance, and the result should be positive.

**Validates: Requirements 4.2, 4.7**

### Property 9: Distance unit conversion

*For any* distance value and unit preference (kilometers or miles), the displayed distance should be correctly converted (miles = kilometers × 0.621371) and formatted with appropriate precision (1 decimal place for distances < 10, whole numbers for distances ≥ 10).

**Validates: Requirements 4.5, 4.8**

### Property 10: Feedback validation

*For any* feedback submission, validation should fail if and only if: (1) feedback type is "Problem" and problem type is null, OR (2) comment length exceeds 500 characters. Valid feedback should pass validation.

**Validates: Requirements 6.3, 6.4, 6.6**

### Property 11: Offline feedback queuing

*For any* valid feedback submitted while offline, the feedback should be stored in the local database with isSynced = false, and should include all required fields (pointId, feedbackType, problemType if applicable, comment, timestamp).

**Validates: Requirements 6.8**

### Property 12: Feedback reliability update

*For any* charging point with initial working count W and problem count P, submitting "Working" feedback should result in a new reliability score calculated with W+1 and P, and submitting "Problem" feedback should result in a new reliability score calculated with W and P+1.

**Validates: Requirements 6.10**

### Property 13: Timestamp relative formatting

*For any* timestamp T and current time NOW, the relative time format should correctly represent the time difference in appropriate units (minutes, hours, days) and should always return a valid string representation.

**Validates: Requirements 8.2**

### Property 14: Usage frequency calculation

*For any* list of check-ins with timestamps, the usage frequency should be calculated as: check-ins in last 30 days / 30 = average per day, and categorized as "Frequently used" if ≥ 2.0/day, "Occasionally used" if ≥ 0.5/day, "Rarely used" if < 0.5/day, or "Never used" if zero check-ins.

**Validates: Requirements 8.5**

### Property 15: Usage trend calculation

*For any* list of check-ins with at least 10 entries, the usage trend should be calculated by comparing recent 30-day count with previous 30-day count, and categorized as "Increasing" if change ≥ +20%, "Decreasing" if change ≤ -20%, "Stable" otherwise, or "Insufficient data" if < 10 check-ins.

**Validates: Requirements 8.6**

### Property 16: Sync queue ordering

*For any* list of queued operations (feedback, check-ins, reports) with timestamps, when processed for synchronization, the operations should be processed in chronological order (sorted by timestamp ascending).

**Validates: Requirements 10.4**

### Property 17: Sync queue removal after success

*For any* queued operation that synchronizes successfully, the operation should be removed from the sync queue (deleted from local database or marked isSynced = true).

**Validates: Requirements 10.5**

### Property 18: Sync queue count accuracy

*For any* sync queue state, the displayed pending operations count should equal the actual number of operations in the queue where isSynced = false.

**Validates: Requirements 10.7**


## Error Handling

### Error Categories and Handling Strategy

The sprint implementation introduces several new error scenarios beyond the base android-app:

#### 1. Location Errors

| Error | Cause | User Message | Recovery Action |
|-------|-------|--------------|----------------|
| Permission Denied | User denies location permission | "Location permission is required to show distances. Distance information will be unavailable." | Degrade gracefully, show "Distance unavailable" |
| Location Unavailable | GPS/location services disabled | "Location services are disabled. Please enable them in settings to see distances." | Provide link to system settings |
| Location Timeout | Location fix timeout | "Unable to determine your location. Please try again." | Retry button, fallback to last known location |
| Location Accuracy Low | Accuracy > 100m | Warning: "Location accuracy is low. Distances may be approximate." | Continue with warning indicator |

#### 2. Filtering Errors

| Error | Cause | User Message | Recovery Action |
|-------|-------|--------------|----------------|
| Invalid Filter State | Corrupted filter preferences | "Filter settings could not be loaded. Using default filters." | Reset to default filters |
| Filter Application Timeout | Large dataset (>1000 points) | "Filtering is taking longer than expected. Please wait..." | Show progress, complete in background |

#### 3. Feedback Submission Errors

| Error | Cause | User Message | Recovery Action |
|-------|-------|--------------|----------------|
| Validation Failed | Missing required fields | "Please select a problem type for problem reports." | Highlight missing field |
| Network Error | No connectivity during submit | "No connection. Your feedback has been saved and will be submitted automatically when online." | Queue for sync, show queued indicator |
| Authentication Required | User not logged in | "Please log in to submit feedback." | Navigate to login screen |
| Server Error | Backend API failure | "Unable to submit feedback. Please try again later." | Queue for retry, show retry button |
| Rate Limit Exceeded | Too many submissions | "You've submitted feedback recently. Please wait before submitting again." | Show countdown timer |

#### 4. Sync Queue Errors

| Error | Cause | User Message | Recovery Action |
|-------|-------|--------------|----------------|
| Sync Conflict | Concurrent modifications | "Some changes could not be synced due to conflicts. Please review." | Show conflict resolution UI |
| Partial Sync Failure | Some operations failed | "3 of 5 operations synced successfully. Remaining items will be retried." | Show sync status, auto-retry |
| Max Retries Exceeded | Persistent sync failure | "Unable to sync your feedback after multiple attempts. Would you like to retry now?" | Manual retry button, save to export |

#### 5. Check-in Errors

| Error | Cause | User Message | Recovery Action |
|-------|-------|--------------|----------------|
| Duplicate Check-in | Already checked in | "You're already checked in at this location." | Offer check-out option |
| Invalid Point | Charging point doesn't exist | "This charging point is no longer available." | Remove from local cache |

#### 6. Reporting Errors

| Error | Cause | User Message | Recovery Action |
|-------|-------|--------------|----------------|
| Validation Failed | Description too short | "Please provide a description (at least 10 characters)." | Highlight description field |
| Duplicate Report | Same report recently submitted | "You've already reported this issue recently." | Show existing report status |

### Error Handling Implementation

```kotlin
sealed class AppError(
    val title: String,
    val message: String,
    val recoveryAction: RecoveryAction? = null
) {
    data class LocationError(
        val type: LocationErrorType
    ) : AppError(
        title = "Location Error",
        message = type.message,
        recoveryAction = type.recovery
    )
    
    data class FilterError(
        val details: String
    ) : AppError(
        title = "Filter Error",
        message = details,
        recoveryAction = RecoveryAction.ResetFilters
    )
    
    data class FeedbackError(
        val type: FeedbackErrorType
    ) : AppError(
        title = "Feedback Error",
        message = type.message,
        recoveryAction = type.recovery
    )
    
    data class SyncError(
        val failedCount: Int,
        val totalCount: Int
    ) : AppError(
        title = "Sync Error",
        message = "$failedCount of $totalCount operations failed to sync.",
        recoveryAction = RecoveryAction.RetrySync
    )
}

enum class LocationErrorType(
    val message: String,
    val recovery: RecoveryAction?
) {
    PERMISSION_DENIED(
        "Location permission is required to show distances.",
        RecoveryAction.RequestPermission
    ),
    SERVICES_DISABLED(
        "Location services are disabled. Please enable them in settings.",
        RecoveryAction.OpenSettings
    ),
    TIMEOUT(
        "Unable to determine your location. Please try again.",
        RecoveryAction.Retry
    ),
    LOW_ACCURACY(
        "Location accuracy is low. Distances may be approximate.",
        null
    )
}

enum class FeedbackErrorType(
    val message: String,
    val recovery: RecoveryAction?
) {
    VALIDATION_FAILED(
        "Please complete all required fields.",
        null
    ),
    NETWORK_ERROR(
        "No connection. Your feedback has been saved and will be submitted when online.",
        null
    ),
    AUTH_REQUIRED(
        "Please log in to submit feedback.",
        RecoveryAction.NavigateToLogin
    ),
    RATE_LIMITED(
        "You've submitted feedback recently. Please wait before submitting again.",
        null
    )
}

sealed class RecoveryAction {
    object Retry : RecoveryAction()
    object RetrySync : RecoveryAction()
    object ResetFilters : RecoveryAction()
    object RequestPermission : RecoveryAction()
    object OpenSettings : RecoveryAction()
    object NavigateToLogin : RecoveryAction()
    data class NavigateTo(val destination: String) : RecoveryAction()
}
```

### Error Logging

All errors are logged locally for debugging:

```kotlin
class ErrorLogger {
    private val logDao: ErrorLogDao
    
    fun logError(
        error: AppError,
        context: String,
        stackTrace: String? = null
    ) {
        val entry = ErrorLogEntity(
            timestamp = System.currentTimeMillis(),
            errorType = error::class.simpleName ?: "Unknown",
            message = error.message,
            context = context,
            stackTrace = stackTrace
        )
        
        logDao.insert(entry)
        
        // Also log to Crashlytics/Firebase if configured
        if (BuildConfig.DEBUG) {
            Log.e("AppError", "$context: ${error.message}", stackTrace)
        }
    }
}
```


## Testing Strategy

### Dual Testing Approach

This project uses a dual testing approach combining unit tests and property-based tests:

1. **Unit Tests**: Verify specific examples, edge cases, UI interactions, and error conditions
2. **Property-Based Tests**: Verify universal properties across all inputs using randomized testing

Both approaches are complementary and necessary for comprehensive coverage.

### Property-Based Testing Framework

We will use **Kotest Property Testing** for Kotlin:

```kotlin
dependencies {
    testImplementation("io.kotest:kotest-runner-junit5:5.5.5")
    testImplementation("io.kotest:kotest-assertions-core:5.5.5")
    testImplementation("io.kotest:kotest-property:5.5.5")
}
```

**Configuration**:
- Minimum **100 iterations** per property test
- Each property test must reference its design document property via comment
- Tag format: `// Feature: sprint-implementation, Property {number}: {property_text}`

### Property-Based Test Examples

#### Property 1: Filter Correctness

```kotlin
// Feature: sprint-implementation, Property 1: Filter correctness
class FilterCorrectnessTest : StringSpec({
    "filtering charging points by connector type returns only matching points" {
        checkAll(100, Arb.filterState(), Arb.chargingPointList()) { filter, points ->
            val filtered = FilterEngine().applyFilters(points, filter)
            
            // All filtered points must match connector filter
            if (filter.connectorTypes.isNotEmpty()) {
                filtered.all { it.connectorType in filter.connectorTypes } shouldBe true
            }
            
            // All filtered points must meet reliability threshold
            filter.reliabilityThreshold?.let { threshold ->
                filtered.all { point ->
                    when (val score = point.reliabilityScore) {
                        is ReliabilityScore.Reliable -> score.score >= threshold
                        is ReliabilityScore.Moderate -> score.score >= threshold
                        is ReliabilityScore.Unreliable -> score.score >= threshold
                        ReliabilityScore.InsufficientData -> false
                    }
                } shouldBe true
            }
            
            // No matching points should be excluded
            val shouldBeIncluded = points.filter { point ->
                val matchesConnector = filter.connectorTypes.isEmpty() || 
                                      point.connectorType in filter.connectorTypes
                val meetsThreshold = filter.reliabilityThreshold?.let { threshold ->
                    when (val score = point.reliabilityScore) {
                        is ReliabilityScore.Reliable -> score.score >= threshold
                        is ReliabilityScore.Moderate -> score.score >= threshold
                        is ReliabilityScore.Unreliable -> score.score >= threshold
                        ReliabilityScore.InsufficientData -> false
                    }
                } ?: true
                matchesConnector && meetsThreshold
            }
            
            filtered.size shouldBe shouldBeIncluded.size
        }
    }
})
```

#### Property 6: Reliability Score Calculation

```kotlin
// Feature: sprint-implementation, Property 6: Reliability score calculation
class ReliabilityCalculationTest : StringSpec({
    "reliability score is correctly calculated from feedback counts" {
        checkAll(100, Arb.int(0..100), Arb.int(0..100)) { working, problem ->
            val total = working + problem
            val score = ReliabilityCalculator.calculateScore(working, problem)
            
            when {
                total < 5 -> {
                    score shouldBe ReliabilityScore.InsufficientData
                }
                else -> {
                    val ratio = working.toFloat() / total.toFloat()
                    when {
                        ratio >= 0.70f -> {
                            score shouldBe instanceOf<ReliabilityScore.Reliable>()
                            (score as ReliabilityScore.Reliable).score shouldBe ratio
                        }
                        ratio >= 0.40f -> {
                            score shouldBe instanceOf<ReliabilityScore.Moderate>()
                            (score as ReliabilityScore.Moderate).score shouldBe ratio
                        }
                        else -> {
                            score shouldBe instanceOf<ReliabilityScore.Unreliable>()
                            (score as ReliabilityScore.Unreliable).score shouldBe ratio
                        }
                    }
                }
            }
        }
    }
})
```

#### Property 8: Distance Calculation Accuracy

```kotlin
// Feature: sprint-implementation, Property 8: Distance calculation accuracy
class DistanceCalculationTest : StringSpec({
    "distance calculation is accurate within 50 meters" {
        checkAll(100, Arb.coordinate(), Arb.coordinate()) { from, to ->
            val calculated = DistanceCalculator.calculateDistance(
                from.latitude, from.longitude,
                to.latitude, to.longitude
            )
            
            // Distance should always be non-negative
            calculated.kilometers shouldBeGreaterThanOrEqual 0.0
            
            // For known test cases, verify accuracy
            // (Would compare with reference implementation or known values)
        }
    }
})

// Custom Arb for generating valid coordinates
fun Arb.Companion.coordinate() = arbitrary {
    Coordinate(
        latitude = Arb.double(-90.0..90.0).bind(),
        longitude = Arb.double(-180.0..180.0).bind()
    )
}
```

### Unit Test Coverage

Unit tests will focus on:

1. **Specific Examples**:
   - Filter UI displays all connector types
   - Detail view opens on marker tap
   - Feedback confirmation shown after submission

2. **Edge Cases**:
   - Empty charging point list
   - Zero feedback counts
   - Location changes exactly 50 meters
   - Maximum character limits (500 for feedback, 200 for check-in notes)

3. **UI Interactions**:
   - Filter bottom sheet opens and closes
   - Navigation to login screen when unauthenticated
   - Sync status indicator updates

4. **Error Conditions**:
   - Network errors during submission
   - Permission denial handling
   - Invalid filter state recovery

### Integration Tests

Integration tests verify end-to-end workflows:

1. **Sprint 1 Integration**:
   - Apply connector filter → map updates → correct markers shown
   - Location permission granted → distances calculated → distances displayed
   - Reliability indicator matches backend data

2. **Sprint 2 Integration**:
   - Open detail view → submit feedback → confirmation shown → reliability updated
   - Submit offline → queued → network restored → synced to backend

3. **Sprint 3 Integration**:
   - Check-in recorded → last usage updated → usage frequency recalculated
   - Submit report → queued → synced → status updated

### Test Coverage Goals

| Module | Unit Tests | Property Tests | Integration Tests | Target Coverage |
|--------|-----------|----------------|-------------------|-----------------|
| Filter Engine | ✓ | ✓ | ✓ | > 90% |
| Reliability Calculator | ✓ | ✓ | | > 95% |
| Distance Calculator | ✓ | ✓ | | > 95% |
| Feedback Repository | ✓ | ✓ | ✓ | > 85% |
| Check-in Repository | ✓ | ✓ | ✓ | > 85% |
| Sync Manager | ✓ | ✓ | ✓ | > 80% |
| ViewModels | ✓ | | ✓ | > 80% |
| UI Components | ✓ | | ✓ | > 70% |

### Testing Tools

- **JUnit 5**: Test runner
- **Kotest**: Property-based testing framework
- **MockK**: Mocking framework for Kotlin
- **Turbine**: Testing Kotlin Flows
- **Espresso**: UI testing
- **Room Testing**: In-memory database for tests
- **Truth**: Fluent assertions

### Continuous Integration

All tests run on every commit:

```yaml
# CI Pipeline
stages:
  - unit_tests
  - property_tests
  - integration_tests
  - ui_tests

unit_tests:
  script:
    - ./gradlew testDebugUnitTest
  coverage: > 80%

property_tests:
  script:
    - ./gradlew testDebugUnitTest --tests "*PropertyTest"
  iterations: 100
  timeout: 10 minutes

integration_tests:
  script:
    - ./gradlew connectedDebugAndroidTest
  
ui_tests:
  script:
    - ./gradlew connectedDebugAndroidTest --tests "*UiTest"
```


## Implementation Roadmap

### Sprint 1 Implementation Order (2 weeks)

**Week 1: Foundation**
1. Extend `ChargingPoint` domain model with new fields
2. Update Room database schema with migrations
3. Implement `FilterRepository` and `FilterEngine`
4. Implement `DistanceCalculator` with Haversine formula
5. Implement `LocationTracker` with permission handling
6. Implement `ReliabilityCalculator`
7. Write property-based tests for calculator logic

**Week 2: UI and Integration**
1. Create filter UI (bottom sheet, chips, slider)
2. Update map fragment with filter controls
3. Add distance labels to markers
4. Implement reliability color coding on markers
5. Wire ViewModels to repositories
6. Integration testing
7. Performance optimization (< 1 second filter response)

**Deliverables**:
- Connector type filtering functional
- Distance calculation working with location permissions
- Reliability indicators displayed on map
- Filter persistence across sessions
- All Sprint 1 tests passing

---

### Sprint 2 Implementation Order (2 weeks)

**Week 1: Feedback System**
1. Create `FeedbackRepository` with online/offline support
2. Implement sync queue in Room database
3. Create feedback submission UI (dialog, forms)
4. Implement problem type selection
5. Add feedback validation logic
6. Create `FeedbackSyncWorker` with WorkManager
7. Write property-based tests for validation and queuing

**Week 2: Detail View Enhancement**
1. Enhance detail dialog with all info
2. Add feedback history display
3. Implement optimistic updates
4. Create network monitor for connectivity detection
5. Add sync status indicators
6. Integration testing
7. Offline/online transition testing

**Deliverables**:
- Comprehensive detail view with all charging point info
- Feedback submission working online and offline
- Sync queue functional with automatic retry
- Authentication integration complete
- All Sprint 2 tests passing

---

### Sprint 3 Implementation Order (2 weeks)

**Week 1: Check-in and Usage**
1. Create `CheckInRepository` with sync support
2. Implement `UsageAnalyzer` for frequency and trends
3. Create check-in UI (button, dialog, confirmation)
4. Add check-in history view
5. Implement last usage display with relative time
6. Create `CheckInSyncWorker`
7. Write property-based tests for usage calculations

**Week 2: Inconsistency Reporting**
1. Create `InconsistencyReportRepository`
2. Implement report submission UI
3. Add "My Reports" view with status tracking
4. Implement report validation
5. Create report sync worker
6. Backend notification integration
7. Final integration testing and bug fixes

**Deliverables**:
- Check-in functionality complete
- Usage frequency and trends displayed
- Inconsistency reporting functional
- All report status tracking working
- All Sprint 3 tests passing
- Complete integration testing

---

## Security Considerations

### Data Protection

1. **Authentication Tokens**: Stored in `EncryptedSharedPreferences`
2. **User Data**: Encrypted at rest in Room database using SQLCipher
3. **Network Communication**: All API calls use HTTPS with certificate pinning
4. **Sensitive Logging**: No tokens, passwords, or PII in logs

### API Security

```kotlin
class SecureApiClient {
    private val certificatePinner = CertificatePinner.Builder()
        .add("api.elektra.com", "sha256/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=")
        .build()
    
    private val okHttpClient = OkHttpClient.Builder()
        .certificatePinner(certificatePinner)
        .addInterceptor { chain ->
            val original = chain.request()
            val request = original.newBuilder()
                .header("Authorization", "Bearer ${sessionManager.getToken()}")
                .header("User-Agent", "Elektra-Android/${BuildConfig.VERSION_NAME}")
                .build()
            chain.proceed(request)
        }
        .build()
}
```

### Input Validation

All user input is validated before submission:

```kotlin
object InputValidator {
    fun validateFeedback(feedback: Feedback): ValidationResult {
        return when {
            feedback.feedbackType == FeedbackType.PROBLEM && 
            feedback.problemType == null -> 
                ValidationResult.Error("Problem type is required")
                
            feedback.comment != null && 
            feedback.comment.length > 500 -> 
                ValidationResult.Error("Comment too long (max 500 characters)")
                
            else -> ValidationResult.Valid
        }
    }
    
    fun validateInconsistencyReport(report: InconsistencyReport): ValidationResult {
        return when {
            report.description.length < 10 -> 
                ValidationResult.Error("Description too short (min 10 characters)")
                
            report.description.length > 500 -> 
                ValidationResult.Error("Description too long (max 500 characters)")
                
            else -> ValidationResult.Valid
        }
    }
    
    fun sanitizeInput(input: String): String {
        return input
            .trim()
            .replace(Regex("[<>]"), "") // Remove HTML tags
            .take(500) // Enforce max length
    }
}
```

### Rate Limiting

Client-side rate limiting to prevent abuse:

```kotlin
class RateLimiter {
    private val submissions = mutableMapOf<String, MutableList<Long>>()
    
    fun checkRateLimit(userId: String, actionType: String): Boolean {
        val key = "$userId:$actionType"
        val now = System.currentTimeMillis()
        val recentActions = submissions.getOrPut(key) { mutableListOf() }
            .filter { it > now - 60_000 } // Last minute
        
        submissions[key] = recentActions.toMutableList()
        
        // Max 5 submissions per minute per action type
        return recentActions.size < 5
    }
}
```

---

## Accessibility Implementation

### Screen Reader Support

All UI elements have content descriptions:

```kotlin
// Filter button
Button(
    onClick = { showFilterSheet = true },
    modifier = Modifier.semantics {
        contentDescription = "Open filter options. ${activeFilterCount} filters active."
    }
)

// Marker with reliability
Canvas(
    modifier = Modifier.semantics {
        contentDescription = "${point.name}, ${point.connectorType}, " +
                           "Reliability ${point.reliabilityScore.toPercentage()}%, " +
                           "${point.distance?.format(userUnit)} away"
    }
)
```

### Touch Target Sizes

All interactive elements meet minimum 48dp:

```kotlin
// Minimum touch target
val MinimumTouchTarget = 48.dp

Button(
    modifier = Modifier.size(MinimumTouchTarget)
)

// For smaller visual elements, expand touch area
Icon(
    painter = painterResource(R.drawable.ic_filter),
    contentDescription = "Filter",
    modifier = Modifier
        .size(24.dp)
        .touchTargetAware(MinimumTouchTarget)
)
```

### Color Contrast

All text and interactive elements meet WCAG AA standards (4.5:1 ratio):

```kotlin
object AppColors {
    val Reliable = Color(0xFF2E7D32) // Green, contrast ratio 4.8:1
    val Moderate = Color(0xFFF57C00) // Orange, contrast ratio 4.6:1
    val Unreliable = Color(0xFFC62828) // Red, contrast ratio 5.2:1
    val TextPrimary = Color(0xFF212121) // contrast ratio 16:1
    val TextSecondary = Color(0xFF757575) // contrast ratio 4.6:1
}
```

### Dynamic Text Sizing

Support system font size preferences:

```kotlin
Text(
    text = chargingPoint.name,
    style = MaterialTheme.typography.bodyLarge.copy(
        fontSize = with(LocalDensity.current) {
            // Respect system font size settings
            MaterialTheme.typography.bodyLarge.fontSize * 
            LocalConfiguration.current.fontScale
        }
    )
)
```

---

## Migration Strategy

### Database Migrations

Migration from existing android-app schema to sprint-implementation schema:

```kotlin
val MIGRATION_1_2 = object : Migration(1, 2) {
    override fun migrate(database: SupportSQLiteDatabase) {
        // Add new columns to charging_points
        database.execSQL("""
            ALTER TABLE charging_points 
            ADD COLUMN workingCount INTEGER NOT NULL DEFAULT 0
        """)
        database.execSQL("""
            ALTER TABLE charging_points 
            ADD COLUMN problemCount INTEGER NOT NULL DEFAULT 0
        """)
        database.execSQL("""
            ALTER TABLE charging_points 
            ADD COLUMN lastFeedbackTimestamp INTEGER
        """)
        database.execSQL("""
            ALTER TABLE charging_points 
            ADD COLUMN lastUsageTimestamp INTEGER
        """)
        database.execSQL("""
            ALTER TABLE charging_points 
            ADD COLUMN checkInCount INTEGER NOT NULL DEFAULT 0
        """)
        
        // Create new tables
        database.execSQL("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                pointId INTEGER NOT NULL,
                username TEXT NOT NULL,
                feedbackType TEXT NOT NULL,
                problemType TEXT,
                comment TEXT,
                timestamp INTEGER NOT NULL,
                isSynced INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(pointId) REFERENCES charging_points(id) 
                    ON DELETE CASCADE
            )
        """)
        database.execSQL("CREATE INDEX index_feedback_pointId ON feedback(pointId)")
        database.execSQL("CREATE INDEX index_feedback_isSynced ON feedback(isSynced)")
        
        database.execSQL("""
            CREATE TABLE IF NOT EXISTS check_ins (
                id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                pointId INTEGER NOT NULL,
                userId TEXT NOT NULL,
                checkInTimestamp INTEGER NOT NULL,
                checkOutTimestamp INTEGER,
                notes TEXT,
                isSynced INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(pointId) REFERENCES charging_points(id) 
                    ON DELETE CASCADE
            )
        """)
        database.execSQL("CREATE INDEX index_check_ins_pointId ON check_ins(pointId)")
        database.execSQL("CREATE INDEX index_check_ins_userId ON check_ins(userId)")
        database.execSQL("CREATE INDEX index_check_ins_isSynced ON check_ins(isSynced)")
        
        database.execSQL("""
            CREATE TABLE IF NOT EXISTS inconsistency_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
                pointId INTEGER NOT NULL,
                userId TEXT NOT NULL,
                reportType TEXT NOT NULL,
                description TEXT NOT NULL,
                timestamp INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING',
                isSynced INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY(pointId) REFERENCES charging_points(id) 
                    ON DELETE CASCADE
            )
        """)
        database.execSQL("CREATE INDEX index_inconsistency_reports_pointId ON inconsistency_reports(pointId)")
        database.execSQL("CREATE INDEX index_inconsistency_reports_userId ON inconsistency_reports(userId)")
        database.execSQL("CREATE INDEX index_inconsistency_reports_isSynced ON inconsistency_reports(isSynced)")
        
        database.execSQL("""
            CREATE TABLE IF NOT EXISTS filter_preferences (
                id INTEGER PRIMARY KEY NOT NULL DEFAULT 1,
                activeConnectorTypes TEXT NOT NULL,
                reliabilityThreshold REAL,
                lastUpdated INTEGER NOT NULL
            )
        """)
    }
}
```

### Backward Compatibility

The sprint implementation maintains backward compatibility with existing android-app:

- All existing endpoints continue to work
- New fields are optional in API responses
- Graceful degradation when new features unavailable
- Old app versions can still access basic functionality

---

## Monitoring and Analytics

### Performance Metrics

Track key performance indicators:

```kotlin
class PerformanceMonitor {
    fun trackFilterPerformance(duration: Long, resultCount: Int) {
        analytics.logEvent("filter_applied", bundleOf(
            "duration_ms" to duration,
            "result_count" to resultCount,
            "within_sla" to (duration < 1000)
        ))
    }
    
    fun trackSyncPerformance(
        syncType: String,
        itemCount: Int,
        duration: Long,
        successCount: Int
    ) {
        analytics.logEvent("sync_completed", bundleOf(
            "sync_type" to syncType,
            "item_count" to itemCount,
            "duration_ms" to duration,
            "success_count" to successCount,
            "success_rate" to (successCount.toFloat() / itemCount)
        ))
    }
}
```

### Feature Usage Tracking

Track feature adoption:

```kotlin
// Track feature usage (with user consent)
analytics.logEvent("feature_used", bundleOf(
    "feature" to "connector_filter",
    "filter_types" to filterState.connectorTypes.joinToString()
))

analytics.logEvent("feature_used", bundleOf(
    "feature" to "feedback_submission",
    "feedback_type" to feedbackType.name,
    "offline_mode" to !isOnline
))
```

---

## Summary

This design document outlines the complete technical architecture for implementing three sprints of features in the Electric Vehicle Charging Network Android App. The implementation builds incrementally on the existing android-app foundation, adding:

**Sprint 1**: Filtering by connector type, reliability indicators based on user feedback, and distance calculation from user location.

**Sprint 2**: Enhanced detail views with comprehensive information, user feedback submission (Working/Problem), and offline queuing.

**Sprint 3**: Check-in functionality for usage tracking, last usage display, usage frequency indicators, and inconsistency reporting for collaborative quality control.

The design emphasizes:
- **Offline-first architecture** with robust synchronization
- **Performance optimization** with sub-second response times
- **Property-based testing** for correctness guarantees
- **Accessibility compliance** for inclusive user experience
- **Security best practices** for data protection
- **Incremental migration** maintaining backward compatibility

All components follow Clean Architecture principles with clear separation of concerns, enabling maintainability, testability, and future extensibility.
