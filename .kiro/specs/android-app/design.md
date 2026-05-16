# Technical Design Document: Android App for Electric Vehicle Charging Network

## Overview

This document outlines the technical design for transforming the existing Flask web application (v2.0) into a native Android application. The Android app will provide the same core functionality as the web app while leveraging native mobile capabilities and supporting offline operation where possible.

### Key Design Goals

- **Native Android Experience**: Leverage Android architecture components and best practices
- **Offline-First Architecture**: Support full functionality without internet connectivity
- **Backend API Integration**: Use existing Flask backend endpoints without major modifications
- **Data Persistence**: Use SQLite for local data storage and caching
- **Security**: Implement secure storage for authentication tokens and sensitive data
- **Multilingual Support**: Support Portuguese (pt-BR) and English (en) languages

### Architecture Overview

The app will follow a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                        │
│  • Activities & Fragments (UI)                              │
│  • ViewModels (UI state management)                         │
│  • Composable Functions (Jetpack Compose UI)                │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│                    Business Logic Layer                      │
│  • Use Cases (business operations)                          │
│  • Repositories (data abstraction)                          │
│  • Domain Models (business entities)                        │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│                    Data Layer                                │
│  • Remote Data Sources (API calls)                          │
│  • Local Data Sources (SQLite, SharedPreferences)           │
│  • Data Mappers (DTO ↔ Domain Model)                        │
└─────────────────────────────────────────────────────────────┘
```

## Architecture

### High-Level Architecture

The app will use a **Clean Architecture** approach with the following layers:

1. **Presentation Layer**: UI components (Activities, Fragments, Composables), ViewModels
2. **Domain Layer**: Use cases, domain models, repositories interfaces
3. **Data Layer**: Repository implementations, data sources (remote and local), data mappers

### Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| UI Framework | Jetpack Compose | Modern, declarative UI |
| Architecture | MVVM + Clean Architecture | Separation of concerns |
| Dependency Injection | Hilt | Compile-time dependency injection |
| Local Storage | Room (SQLite wrapper) | Local database |
| Networking | Retrofit + OkHttp | API communication |
| JSON Parsing | Moshi | JSON serialization/deserialization |
| Maps | OpenRouteService API (primary) / Google Maps API (future) | Map display and interaction |
| Routing | OpenRouteService API | Route calculation |
| Authentication | Session-based (JWT-like tokens) | User authentication |
| Coroutines | Kotlin Coroutines + Flow | Asynchronous operations |
| Testing | JUnit, Mockito, Espresso, Turbine | Unit and UI testing |

**Map Integration Strategy:**

1. **OpenRouteService API (Default/Current)**: Uses the existing `openroutesource_apikey` from `data/credentials/api_tokens.py`. Provides both map tiles and routing functionality. This is the production-ready option.

2. **Google Maps API (Future/Alternative)**: Can be added later by adding a `google_maps_apikey` to `data/credentials/api_tokens.py`. Offers premium map rendering and features.

**Implementation Plan:**
- **Phase 1 (Current)**: Use OpenRouteService API for maps and routing
- **Phase 2 (Future)**: Add Google Maps API as an alternative option with feature flag

### Data Flow

```
User Action → ViewModel → Use Case → Repository → Data Source
                                                    ├─ Remote (API)
                                                    └─ Local (Room)
```

## Components and Interfaces

### Core Components

#### 1. Authentication Module

**Components:**
- `LoginActivity`: Login screen with username/password fields
- `RegisterActivity`: User registration screen
- `AuthViewModel`: Manages authentication state
- `AuthRepository`: Handles authentication operations
- `SessionManager`: Manages user session and token storage

**Key Interfaces:**
```kotlin
interface AuthRepository {
    suspend fun login(username: String, password: String): Result<User>
    suspend fun register(username: String, password: String): Result<Unit>
    fun logout()
    fun isLoggedIn(): Boolean
    fun getUser(): User?
    fun getToken(): String?
}
```

#### 2. Charging Points Module

**Components:**
- `ChargingPointsFragment`: Main map screen with charging points
- `ChargingPointsViewModel`: Manages charging points state
- `ChargingPointsRepository`: Handles charging points data
- `ChargingPointDetailDialog`: Popup for charging point details

**Key Interfaces:**
```kotlin
interface ChargingPointsRepository {
    suspend fun getChargingPoints(forceRefresh: Boolean = false): Result<List<ChargingPoint>>
    suspend fun getChargingPointById(id: Int): Result<ChargingPoint>
    suspend fun searchChargingPoints(query: String): Result<List<ChargingPoint>>
    suspend fun filterByAvailability(status: AvailabilityStatus): Result<List<ChargingPoint>>
}
```

#### 3. Route Planning Module

**Components:**
- `RoutePlanningViewModel`: Manages route calculation
- `RouteRepository`: Handles route operations
- `NavigationLauncher`: Launches external navigation apps

**Key Interfaces:**
```kotlin
interface RouteRepository {
    suspend fun calculateRoute(
        origin: Location,
        destination: ChargingPoint
    ): Result<Route>
    
    suspend fun getNearestChargingPoint(location: Location): Result<ChargingPoint>
}
```

#### 4. Feedback Module

**Components:**
- `FeedbackRepository`: Handles feedback submission
- `FeedbackViewModel`: Manages feedback state
- `ProblemSelectionDialog`: Dialog for selecting problem type

**Key Interfaces:**
```kotlin
interface FeedbackRepository {
    suspend fun submitFeedback(
        pointId: Int,
        feedbackType: FeedbackType,
        problemType: String? = null
    ): Result<Unit>
    
    suspend fun getFeedbackStats(pointId: Int): Result<FeedbackStats>
}
```

#### 5. Settings Module

**Components:**
- `SettingsFragment`: User settings screen
- `SettingsViewModel`: Manages settings state
- `LanguageManager`: Handles language switching

**Key Interfaces:**
```kotlin
interface SettingsRepository {
    fun getLanguage(): String
    fun setLanguage(language: String)
    fun getMapType(): MapType
    fun setMapType(mapType: MapType)
    fun isOfflineModeEnabled(): Boolean
    fun setOfflineModeEnabled(enabled: Boolean)
}
```

### Data Models

#### Domain Models

```kotlin
data class User(
    val username: String,
    val role: String,
    val token: String
)

data class ChargingPoint(
    val id: Int,
    val latitude: Double,
    val longitude: Double,
    val name: String,
    val locationType: String,
    val connectorType: String,
    val potency: String,
    val availability: AvailabilityStatus,
    val address: String,
    val workingCount: Int = 0,
    val problemCount: Int = 0,
    val lastFeedback: String? = null
)

enum class AvailabilityStatus {
    AVAILABLE,    // Green
    OCCUPIED,     // Red
    MAINTENANCE,  // Orange
    DISABLED      // Gray
}

data class Route(
    val distance: Double,
    val duration: Int,
    val geometry: String,
    val startName: String,
    val endName: String
)

data class FeedbackStats(
    val working: Int,
    val problems: Int
)

enum class FeedbackType {
    WORKING,
    PROBLEM
}

enum class MapType {
    NORMAL,
    SATELLITE,
    TERRAIN
}
```

#### API DTOs (Data Transfer Objects)

```kotlin
data class LoginRequest(
    val username: String,
    val password: String
)

data class LoginResponse(
    val success: Boolean,
    val user: User?
)

data class ChargingPointDTO(
    val id: Int,
    val latitude: Double,
    val longitude: Double,
    val location_name: String,
    val location_type: String,
    val connector_type: String,
    val potency: String,
    val availability: String,
    val address: String,
    val working_count: Int,
    val problem_count: Int,
    val last_feedback: String?
)

data class FeedbackRequest(
    val point_id: Int,
    val feedback_type: String,
    val problem_type: String?
)

data class FeedbackResponse(
    val success: Boolean,
    val message: String?
)
```

### Repository Pattern

The repository pattern abstracts data sources and provides a clean API for data access:

```kotlin
class ChargingPointsRepositoryImpl(
    private val remoteDataSource: ChargingPointsRemoteDataSource,
    private val localDataSource: ChargingPointsLocalDataSource,
    private val sessionManager: SessionManager
) : ChargingPointsRepository {
    
    override suspend fun getChargingPoints(forceRefresh: Boolean): Result<List<ChargingPoint>> {
        return if (forceRefresh) {
            remoteDataSource.getChargingPoints()
        } else {
            // Try local first, then remote if local is empty
            localDataSource.getChargingPoints()
                .onFailure {
                    remoteDataSource.getChargingPoints()
                }
        }
    }
    
    override suspend fun searchChargingPoints(query: String): Result<List<ChargingPoint>> {
        val allPoints = localDataSource.getChargingPoints().getOrDefault(emptyList())
        val filtered = allPoints.filter { point ->
            point.name.contains(query, ignoreCase = true) ||
            point.address.contains(query, ignoreCase = true)
        }
        return Result.success(filtered)
    }
}
```

## Data Models

### Database Schema (Room)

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
    val workingCount: Int,
    val problemCount: Int,
    val lastFeedback: String?,
    val lastUpdated: Long
)

@Entity(tableName = "feedback")
data class FeedbackEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val pointId: Int,
    val username: String,
    val feedbackType: String,
    val problemType: String?,
    val timestamp: Long,
    val isSynced: Boolean = false
)

@Entity(tableName = "user_preferences")
data class UserPreferenceEntity(
    @PrimaryKey val key: String,
    val value: String
)
```

### Data Mappers

```kotlin
object ChargingPointMapper {
    fun toDomain(entity: ChargingPointEntity): ChargingPoint {
        return ChargingPoint(
            id = entity.id,
            latitude = entity.latitude,
            longitude = entity.longitude,
            name = entity.name,
            locationType = entity.locationType,
            connectorType = entity.connectorType,
            potency = entity.potency,
            availability = AvailabilityStatus.valueOf(entity.availability.uppercase()),
            address = entity.address,
            workingCount = entity.workingCount,
            problemCount = entity.problemCount,
            lastFeedback = entity.lastFeedback
        )
    }
    
    fun toEntity(domain: ChargingPoint): ChargingPointEntity {
        return ChargingPointEntity(
            id = domain.id,
            latitude = domain.latitude,
            longitude = domain.longitude,
            name = domain.name,
            locationType = domain.locationType,
            connectorType = domain.connectorType,
            potency = domain.potency,
            availability = domain.availability.name.lowercase(),
            address = domain.address,
            workingCount = domain.workingCount,
            problemCount = domain.problemCount,
            lastFeedback = domain.lastFeedback,
            lastUpdated = System.currentTimeMillis()
        )
    }
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Authentication round trip

*For any* valid username and password, after successful authentication, the user should be able to access protected resources using the stored session token.

**Validates: Requirements 1.1, 1.2, 1.3**

### Property 2: Charging point availability color coding

*For any* charging point with a given availability status, the app should display the correct color code (green for available, red for occupied, orange for maintenance, gray for disabled).

**Validates: Requirements 2.4**

### Property 3: Feedback submission round trip

*For any* valid feedback submission, the feedback should be stored locally and synchronized with the backend when connectivity is restored, and the local counters should be updated to reflect the new feedback.

**Validates: Requirements 4.2, 4.4, 4.5, 4.6, 12.1, 12.2, 12.3, 12.4**

### Property 4: Search filter round trip

*For any* search query, filtering charging points by name or address should return only points that match the query, and clearing the search should restore all charging points.

**Validates: Requirements 16.2, 16.3, 16.5**

### Property 5: Offline data persistence

*For any* charging point data fetched while online, the data should be stored locally and accessible when offline, and the app should use local data as the primary source when offline.

**Validates: Requirements 2.3, 5.1, 5.2, 18.1, 18.2**

### Property 6: Route calculation consistency

*For any* valid origin and destination, the calculated route should have a positive distance and duration, and the route geometry should be valid for display on the map.

**Validates: Requirements 3.2, 3.4, 3.5**

### Property 7: Language detection and display

*For any* device language setting (Portuguese or English), the app should display interface elements in the corresponding language, and changing the language setting should update all text resources immediately.

**Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**

### Property 8: Security token storage

*For any* authentication token, the token should be stored securely using Android Keystore or equivalent secure storage, and should not be logged or exposed in error messages.

**Validates: Requirements 1.3, 13.1, 13.2, 13.3**

## Error Handling

### Error Categories

1. **Network Errors**: Connection failures, timeouts, API errors
2. **Authentication Errors**: Invalid credentials, expired tokens
3. **Data Errors**: Invalid data, missing data, database errors
4. **UI Errors**: Invalid user input, missing permissions

### Error Handling Strategy

```kotlin
sealed class AppError(val message: String) {
    object NetworkError : AppError("Network connection failed")
    object TimeoutError : AppError("Request timed out")
    object AuthError : AppError("Authentication failed")
    object DataError : AppError("Data processing failed")
    object PermissionError : AppError("Required permissions not granted")
    object UnknownError : AppError("An unexpected error occurred")
}

fun handleApiError(throwable: Throwable): AppError {
    return when (throwable) {
        is IOException -> AppError.NetworkError
        is HttpException -> when (throwable.code()) {
            401 -> AppError.AuthError
            404 -> AppError.DataError
            else -> AppError.UnknownError
        }
        else -> AppError.UnknownError
    }
}
```

### User-Facing Error Messages

| Error Type | User Message | Action |
|------------|--------------|--------|
| Network Error | "No internet connection. Please check your connection." | Retry button |
| Auth Error | "Invalid username or password." | Show login form |
| Data Error | "Failed to load data. Please try again." | Retry button |
| Permission Error | "Location permissions are required for this feature." | Request permissions |
| Timeout Error | "Request timed out. Please try again." | Retry button |

## Testing Strategy

### Dual Testing Approach

This project uses a dual testing approach:

1. **Unit Tests**: Verify specific examples, edge cases, and error conditions
2. **Property Tests**: Verify universal properties across all inputs (when applicable)

### Property-Based Testing

Property-based testing will be used for features with universal properties that hold across a wide input space. We will use **fast-check** (via Kotlin testing libraries) for property-based testing.

**Property Test Configuration:**
- Minimum 100 iterations per property test
- Each test references its design document property
- Tag format: **Feature: android-app, Property {number}: {property_text}**

### Test Coverage

| Feature | Unit Tests | Property Tests | Integration Tests |
|---------|-----------|----------------|-------------------|
| Authentication | ✓ | ✓ | ✓ |
| Charging Points | ✓ | ✓ | ✓ |
| Route Planning | ✓ | ✓ | ✓ |
| Feedback | ✓ | ✓ | ✓ |
| Settings | ✓ | | ✓ |
| Offline Mode | ✓ | ✓ | ✓ |
| Maps | ✓ | | ✓ |

### Property-Based Tests

The following properties will be tested with property-based testing:

1. **Authentication round trip** (Property 1)
2. **Charging point availability color coding** (Property 2)
3. **Feedback submission round trip** (Property 3)
4. **Search filter round trip** (Property 4)
5. **Offline data persistence** (Property 5)
6. **Route calculation consistency** (Property 6)
7. **Language detection and display** (Property 7)
8. **Security token storage** (Property 8)

### Unit Tests

Unit tests will cover:

- Specific examples of correct behavior
- Edge cases and boundary conditions
- Error handling scenarios
- Data transformation logic

### Integration Tests

Integration tests will verify:

- API endpoint interactions
- Database operations
- Navigation between screens
- External service integration (Google Maps, OpenRouteService)

### Test Tools

- **JUnit**: Unit testing framework
- **Mockito**: Mocking framework
- **Espresso**: UI testing framework
- **Turbine**: Kotlin Flow testing
- **fast-check**: Property-based testing (via Kotlin wrapper)

### Test Example

```kotlin
@Test
fun `authentication round trip preserves user session`() = runTest {
    val user = User("testuser", "user", "token123")
    
    // Test login
    val result = authRepository.login("testuser", "password123")
    assertTrue(result.isSuccess)
    assertEquals(user, result.getOrNull())
    
    // Test token storage
    assertEquals("token123", authRepository.getToken())
    
    // Test protected resource access
    val protectedResult = authRepository.getUser()
    assertEquals(user, protectedResult)
}
```

## Implementation Notes

### Offline-First Strategy

The app will implement an offline-first strategy:

1. **Local Cache**: All data is cached locally using Room
2. **Sync Queue**: Feedback submissions are queued for later sync
3. **Connectivity Detection**: App detects network status and adjusts behavior
4. **Graceful Degradation**: Features work with reduced functionality when offline

### Data Synchronization

```kotlin
class SyncManager(
    private val feedbackRepository: FeedbackRepository,
    private val chargingPointsRepository: ChargingPointsRepository
) {
    suspend fun syncWhenOnline() {
        if (isNetworkAvailable()) {
            // Sync queued feedback
            val queuedFeedback = feedbackRepository.getQueuedFeedback()
            for (feedback in queuedFeedback) {
                feedbackRepository.submitFeedback(
                    feedback.pointId,
                    feedback.feedbackType,
                    feedback.problemType
                )
            }
            
            // Refresh charging points
            chargingPointsRepository.getChargingPoints(forceRefresh = true)
        }
    }
}
```

### Security Considerations

1. **HTTPS**: All API communications use HTTPS
2. **Token Storage**: Authentication tokens stored using Android Keystore
3. **No Sensitive Logging**: Sensitive data is never logged
4. **Memory Cleanup**: Sensitive data cleared when app is backgrounded

### Performance Optimization

1. **Lazy Loading**: Charging points loaded on-demand
2. **Caching**: Local cache reduces API calls
3. **Pagination**: Large result sets paginated
4. **Background Sync**: Sync operations run in background

## Next Steps

1. Set up Android project structure with Clean Architecture
2. Implement authentication module
3. Implement charging points module with offline support
4. Implement route planning module
5. Implement feedback module
6. Implement settings module
7. Implement map integration
8. Write unit and property tests
9. Integration testing
10. Performance optimization
11. Security audit
12. Accessibility review