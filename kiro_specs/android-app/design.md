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


---

## Sprint Features Extension (Requirements 21–28)

Esta seção estende o design técnico original para cobrir as features da sprint (Requisitos 21–28). A stack Android permanece inalterada: Kotlin, Jetpack Compose, MVVM + Clean Architecture, Hilt, Room e Retrofit.

---

### Req 21 — Filtro por Tipo de Conector

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `ConnectorFilterViewModel` | ViewModel | Mantém `StateFlow<Set<ConnectorType>>` com os tipos selecionados; persiste/restaura via `UserPreferenceEntity` |
| `ConnectorFilterBottomSheet` | Composable | Bottom sheet com checkboxes para Type1/Type2/CCS/CHAdeMO/Tesla/GB/T; suporte a multi-seleção |
| `ConnectorFilterUseCase` | UseCase | Aplica o filtro localmente sobre a lista cached em Room; retorna `Flow<List<ChargingPoint>>` |

**Badge no FAB:**

```kotlin
// No MapScreen.kt
FloatingActionButton(onClick = { showFilterSheet = true }) {
    Icon(Icons.Default.FilterList, contentDescription = "Filtros")
    if (activeFilterCount > 0) {
        Badge { Text("$activeFilterCount") }
    }
}
```

#### Entidades Room — alterações

```kotlin
// Nenhuma nova entidade; filtros persistidos em user_preferences existente
// Exemplo de chave salva: key = "connector_filter", value = "CCS,Type2"
```

#### Endpoint consumido

```
GET /app/api/charging-points?connectors[]=CCS&connectors[]=Type2
```

O filtro é aplicado localmente sobre o cache Room; o parâmetro de query é enviado ao backend apenas quando a lista é re-fetchada (força refresh), reaproveitando a lógica do `ChargingPointsRepository`.

#### Lógica Android específica

- A filtragem local usa `connectorType.split(",").any { it.trim() in selectedFilters }` para suportar pontos com múltiplos conectores.
- O estado de filtro é exposto como `StateFlow` e combinado com o `Flow<List<ChargingPoint>>` do Room via `combine {}`.

---

### Req 22 — Indicador de Confiabilidade

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `MarkerIconProvider` | Object/Utility | Mapeia `reliabilityStatus: String` → cor do ícone (green/yellow/red/gray) |
| `ReliabilityBadge` | Composable | Exibe o badge colorido no card de detalhe com o percentual exato |

```kotlin
object MarkerIconProvider {
    fun iconColorFor(status: String): Color = when (status.lowercase()) {
        "green"  -> Color(0xFF4CAF50)
        "yellow" -> Color(0xFFFFC107)
        "red"    -> Color(0xFFF44336)
        else     -> Color(0xFF9E9E9E) // gray (insufficient data)
    }
}
```

#### Entidades Room — alterações

```kotlin
@Entity(tableName = "charging_points")
data class ChargingPointEntity(
    // ... campos existentes ...
    val reliabilityScore: Float? = null,       // novo campo
    val reliabilityStatus: String = "gray"     // novo campo; default gray
)
```

#### Endpoint consumido

```
GET /app/api/charging-points
// Payload já inclui reliabilityScore e reliabilityStatus
```

#### Lógica Android específica

- `reliabilityStatus` é calculado no backend; o Android apenas faz a renderização visual.
- Após submissão de novo feedback, o `DetailViewModel` chama `GET /app/api/points/<id>` para atualizar o indicador.

---

### Req 23 — Distância até o Ponto de Carga

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `DistanceCalculator` | UseCase | `haversine(lat1, lon1, lat2, lon2): Double` — cálculo puro on-device em km |
| `LocationTracker` | Repository | Usa `FusedLocationProviderClient`; emite `Flow<Location>`; filtra deltas ≤ 50m |
| `DistanceFormatter` | Utility | Formata Double → String ("1,4 km" ou "15 km") conforme regra de negócio |

```kotlin
class DistanceCalculator @Inject constructor() {
    fun haversine(lat1: Double, lon1: Double, lat2: Double, lon2: Double): Double {
        val R = 6371.0 // km
        val dLat = Math.toRadians(lat2 - lat1)
        val dLon = Math.toRadians(lon2 - lon1)
        val a = sin(dLat / 2).pow(2) +
                cos(Math.toRadians(lat1)) * cos(Math.toRadians(lat2)) * sin(dLon / 2).pow(2)
        return R * 2 * asin(sqrt(a))
    }
}

class LocationTracker @Inject constructor(
    private val fusedClient: FusedLocationProviderClient
) {
    private var lastLocation: Location? = null

    fun locationFlow(): Flow<Location> = callbackFlow {
        // emite nova localização apenas se delta > 50m
        val callback = object : LocationCallback() {
            override fun onLocationResult(result: LocationResult) {
                val loc = result.lastLocation ?: return
                if (lastLocation == null || lastLocation!!.distanceTo(loc) > 50f) {
                    lastLocation = loc
                    trySend(loc)
                }
            }
        }
        fusedClient.requestLocationUpdates(locationRequest, callback, Looper.getMainLooper())
        awaitClose { fusedClient.removeLocationUpdates(callback) }
    }
}
```

#### Entidades Room — sem alterações

A distância é calculada dinamicamente e não é persistida.

#### Endpoint consumido

Nenhum endpoint adicional. Coordenadas já estão em `ChargingPointEntity`.

#### Lógica Android específica

- Formatação: `if (distKm < 10) "%.1f km".format(distKm) else "%.0f km".format(distKm)`
- Permissão `ACCESS_FINE_LOCATION` verificada antes de instanciar `LocationTracker`.
- Se negada: todos os campos de distância exibem `"Distância indisponível"`.

---

### Req 24 — Feedback Aprimorado

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `FeedbackFormSheet` | Composable | Radio buttons Working/Problem; dropdown `ProblemType` condicional; textarea + contador (500 chars) |
| `FeedbackViewModel` | ViewModel (existente, estendido) | Valida que Problem_Type está preenchido antes de permitir submissão; orquestra online/offline |
| `FeedbackRepository` | Repository (existente, estendido) | `submitEnhancedFeedback()`; enfileira em `SyncQueueEntity` quando offline |

```kotlin
@Composable
fun FeedbackFormSheet(onSubmit: (type: String, problemType: String?, comment: String?) -> Unit) {
    var selectedType by remember { mutableStateOf("") }
    var problemType by remember { mutableStateOf("") }
    var comment by remember { mutableStateOf("") }
    val isSubmitEnabled = selectedType == "working" ||
            (selectedType == "problem" && problemType.isNotBlank())

    // Radio buttons, dropdown condicional, TextField com counter
    Button(onClick = { onSubmit(selectedType, problemType.ifBlank { null }, comment.ifBlank { null }) },
           enabled = isSubmitEnabled) { Text("Enviar") }
}
```

#### Entidades Room — alterações

```kotlin
@Entity(tableName = "feedback")
data class FeedbackEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val pointId: Int,
    val username: String,
    val feedbackType: String,
    val problemType: String? = null,   // novo
    val comment: String? = null,       // novo
    val timestamp: Long,
    val isSynced: Boolean = false
)
```

#### Endpoint consumido

```
POST /app/api/feedback
Body: { "point_id": Int, "feedback_type": String, "problem_type": String?, "comment": String? }
```

#### Lógica Android específica

- Se offline → insere em `SyncQueueEntity` com `operationType = "FEEDBACK"` e payload JSON serializado.
- `SyncManager` (WorkManager) processa a fila ao retornar online.

---

### Req 25 — Painel de Detalhe Completo

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `ChargingPointDetailSheet` | Composable (bottom sheet) | Exibe todos os campos, feedback history (LazyColumn, 20 itens), métricas de uso, botões Navegar/Compartilhar |
| `DetailViewModel` | ViewModel | Carrega `GET /app/api/points/<id>`; expõe `StateFlow<DetailUiState>` |

```kotlin
// Botão Navegar
val navIntent = Intent(Intent.ACTION_VIEW,
    Uri.parse("geo:$lat,$lon?q=$lat,$lon($encodedName)"))
context.startActivity(navIntent)

// Botão Compartilhar
ShareCompat.IntentBuilder(context)
    .setType("text/plain")
    .setText("$name\n$address\ngeo:$lat,$lon")
    .startChooser()
```

#### Entidades Room — sem novas entidades

Os 20 feedbacks recentes são carregados diretamente da resposta do endpoint (não cacheados separadamente).

#### Endpoint consumido

```
GET /app/api/points/<id>
// Retorna: todos os campos do ponto + últimos 20 feedbacks + métricas de uso
```

#### Lógica Android específica

- `LazyColumn` com itens de feedback renderizados por `FeedbackItemRow` (type + problemType + comment + relative timestamp).
- Relative timestamp: `DateUtils.getRelativeTimeSpanString(timestamp)`.
- Handle `ActivityNotFoundException` no botão Navegar (nenhum app de navegação instalado).

---

### Req 26 — Check-in / Check-out

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `CheckInViewModel` | ViewModel | Estado do botão (check-in/check-out), contador de duração em tempo real via `ticker flow` |
| `CheckInRepository` | Repository | Insert local em Room + `POST /app/api/checkins`; checkout via `POST /app/api/checkins/{id}/checkout` |
| `CheckInHistoryScreen` | Composable | `LazyColumn` paginada com histórico de check-ins do usuário |

```kotlin
// Contagem de tempo real no ViewModel
val elapsedDuration: StateFlow<String> = flow {
    while (true) {
        val elapsed = System.currentTimeMillis() - activeCheckIn.checkedInAt
        emit(formatDuration(elapsed))
        delay(1000)
    }
}.stateIn(viewModelScope, SharingStarted.WhileSubscribed(), "00:00")
```

#### Entidades Room — nova entidade

```kotlin
@Entity(tableName = "check_ins")
data class CheckInEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val pointId: Int,
    val username: String,
    val checkedInAt: Long,
    val checkedOutAt: Long? = null,
    val notes: String? = null,
    val isSynced: Boolean = false
)
```

#### Endpoints consumidos

```
POST /app/api/checkins
Body: { "point_id": Int, "username": String, "notes": String? }

POST /app/api/checkins/{id}/checkout
Body: { "checked_out_at": Long }
```

#### Lógica Android específica

- Se offline → enfileira em `SyncQueueEntity` com `operationType = "CHECKIN"` ou `"CHECKOUT"`.
- Notas limitadas a 200 chars via `TextField` com `maxLength`.
- Paginação do histórico via `Pager` (Jetpack Paging 3) com `PagingSource` sobre o DAO do Room.

---

### Req 27 — Métricas de Uso

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `UsageMetricsCard` | Composable | Exibe ícone + label colorido para `usageFrequency` e `usageTrend`; integrado ao `ChargingPointDetailSheet` |

```kotlin
@Composable
fun UsageMetricsCard(frequency: String?, trend: String?) {
    val (freqLabel, freqColor) = when (frequency) {
        "never"        -> "Nunca"          to Color.Gray
        "rarely"       -> "Raramente"      to Color(0xFFF44336)
        "occasionally" -> "Ocasionalmente" to Color(0xFFFFC107)
        "frequently"   -> "Frequentemente" to Color(0xFF4CAF50)
        else           -> "—"              to Color.Gray
    }
    val (trendLabel, trendIcon) = when (trend) {
        "increasing" -> "Crescendo" to Icons.Default.TrendingUp
        "stable"     -> "Estável"   to Icons.Default.TrendingFlat
        "decreasing" -> "Caindo"    to Icons.Default.TrendingDown
        else         -> "—"         to Icons.Default.HelpOutline
    }
    // Renderização do card
}
```

#### Entidades Room — alterações em `ChargingPointEntity`

```kotlin
@Entity(tableName = "charging_points")
data class ChargingPointEntity(
    // ... campos existentes + campos do Req 22 ...
    val lastCheckin: String? = null,       // novo
    val usageFrequency: String? = null,    // novo: never/rarely/occasionally/frequently
    val usageTrend: String? = null         // novo: increasing/stable/decreasing
)
```

#### Endpoint consumido

```
GET /app/api/points/<id>
// Retorna: lastCheckin, usageFrequency, usageTrend junto com demais campos
```

#### Lógica Android específica

- `lastCheckin` é formatado com `DateUtils.getRelativeTimeSpanString()`.
- Se `lastCheckin == null` → exibe `"Nunca utilizado"`.

---

### Req 28 — Reportar Inconsistência de Dados

#### Componentes Kotlin

| Componente | Tipo | Responsabilidade |
|---|---|---|
| `ReportRepository` | Repository | Insert local em Room + `POST /app/api/reports`; fallback para `SyncQueueEntity` quando offline |
| `ReportFormSheet` | Composable | Dropdown de tipo de inconsistência + textarea com contador (500 chars); valida ambos os campos |
| `MyReportsScreen` | Composable | Tabela com status colorido dos reportes do usuário (LazyColumn) |

```kotlin
// Status colorido na MyReportsScreen
fun statusColor(status: String): Color = when (status) {
    "pending"  -> Color(0xFFFFC107)
    "reviewed" -> Color(0xFF2196F3)
    "resolved" -> Color(0xFF4CAF50)
    "rejected" -> Color(0xFFF44336)
    else       -> Color.Gray
}
```

#### Entidades Room — nova entidade

```kotlin
@Entity(tableName = "inconsistency_reports")
data class InconsistencyReportEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val pointId: Int,
    val username: String,
    val reportType: String,           // localização errada, conector incorreto, etc.
    val description: String,
    val status: String = "pending",
    val submittedAt: Long,
    val isSynced: Boolean = false
)
```

#### Endpoint consumido

```
POST /app/api/reports
Body: { "point_id": Int, "username": String, "report_type": String, "description": String }
```

#### Lógica Android específica

- Validação: `reportType.isNotBlank() && description.isNotBlank()` antes de habilitar o botão Enviar.
- Contador de caracteres: `"${description.length}/500"` exibido abaixo do textarea.
- Se offline → enfileira em `SyncQueueEntity` com `operationType = "REPORT"`.
- Status exibido com `Chip` colorido na `MyReportsScreen`.

---

### Sync Queue — Infraestrutura Offline Genérica

#### Entidade Room

```kotlin
@Entity(tableName = "sync_queue")
data class SyncQueueEntity(
    @PrimaryKey(autoGenerate = true) val id: Int = 0,
    val operationType: String,    // FEEDBACK | CHECKIN | CHECKOUT | REPORT
    val payload: String,          // JSON serializado da operação
    val createdAt: Long,
    val retryCount: Int = 0,
    val isSynced: Boolean = false
)
```

#### SyncManager

```kotlin
class SyncManager @Inject constructor(
    private val syncQueueDao: SyncQueueDao,
    private val apiService: ApiService
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val pending = syncQueueDao.getPending()
        pending.forEach { entry ->
            try {
                dispatchOperation(entry)
                syncQueueDao.markSynced(entry.id)
            } catch (e: Exception) {
                val newRetryCount = entry.retryCount + 1
                if (newRetryCount >= MAX_RETRIES) {
                    syncQueueDao.markFailed(entry.id)
                } else {
                    syncQueueDao.incrementRetry(entry.id)
                    return Result.retry() // exponential backoff via WorkManager
                }
            }
        }
        return Result.success()
    }
}
```

**Configuração WorkManager:**

```kotlin
val syncRequest = PeriodicWorkRequestBuilder<SyncManager>(15, TimeUnit.MINUTES)
    .setConstraints(Constraints.Builder()
        .setRequiredNetworkType(NetworkType.CONNECTED)
        .build())
    .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
    .build()
WorkManager.getInstance(context).enqueueUniquePeriodicWork(
    "sync_queue", ExistingPeriodicWorkPolicy.KEEP, syncRequest)
```

---

### Novas Propriedades de Corretude (Requirements 21–28)

*As propriedades abaixo se somam às Properties 1–8 já documentadas acima. A numeração continua sequencialmente a partir do Property 9.*

---

#### Property 9: Haversine é não-negativo e simétrico

*Para quaisquer* coordenadas A = (lat1, lon1) e B = (lat2, lon2), a função `DistanceCalculator.haversine` deve satisfazer:
- `haversine(lat1, lon1, lat2, lon2) >= 0`
- `haversine(lat1, lon1, lat2, lon2) == haversine(lat2, lon2, lat1, lon1)`

**Validates: Requirements 23.1**

---

#### Property 10: Classificação de confiabilidade é exaustiva e correta

*Para qualquer* `reliabilityScore` no intervalo `[0.0, 1.0]` e `feedbackCount` inteiro não-negativo, a função `MarkerIconProvider.iconColorFor` deve retornar **exatamente um** dos valores: `green`, `yellow`, `red` ou `gray`, e esse valor deve ser o correto para o range:
- score > 0.70 e feedbackCount >= 5 → `green`
- score em [0.40, 0.70] e feedbackCount >= 5 → `yellow`
- score < 0.40 e feedbackCount >= 5 → `red`
- feedbackCount < 5 → `gray`

**Validates: Requirements 22.3**

---

#### Property 11: Validação de feedback rejeita Problem sem Problem_Type

*Para qualquer* tentativa de submissão de feedback com `feedbackType = "problem"` e `problemType` nulo ou em branco, o sistema **SHALL** rejeitar a submissão (botão desabilitado / erro retornado) e o estado da lista de feedbacks não deve ser modificado.

**Validates: Requirements 24.2, 24.5**

---

#### Property 12: Integridade do check-in

*Para qualquer* `username` e `pointId` válidos, após um check-in bem-sucedido, o banco Room **SHALL** conter exatamente um registro `CheckInEntity` cujos campos `username`, `pointId` e `checkedInAt` correspondem exatamente aos valores fornecidos na operação.

**Validates: Requirements 26.2**

---

#### Property 13: Filtro de conector é preservado por round-trip de persistência

*Para qualquer* conjunto não-vazio de `ConnectorType` selecionados, salvar o estado em `user_preferences` e recarregá-lo deve retornar um conjunto **idêntico** ao original (sem perda, sem adição).

**Validates: Requirements 21.6, 21.7**

---

#### Property 14: Filtro de conector exclui apenas pontos incompatíveis

*Para qualquer* lista de `ChargingPoint` e qualquer conjunto não-vazio de filtros de conector, todos os pontos retornados após a filtragem devem ter `connectorType` contido no conjunto de filtros, e nenhum ponto compatível deve ser excluído.

**Validates: Requirements 21.3**

---

#### Property 15: Badge de filtro reflete contagem exata de seleções ativas

*Para qualquer* conjunto de conectores selecionados com cardinalidade N > 0, o badge exibido no FAB deve mostrar exatamente N.

**Validates: Requirements 21.4**

---

#### Property 16: Formatação de distância respeita a regra de negócio

*Para qualquer* valor de distância `d >= 0`, a função `DistanceFormatter.format(d)` deve retornar:
- Uma string com **1 casa decimal** quando `d < 10`
- Uma string com **0 casas decimais** (km inteiro) quando `d >= 10`

**Validates: Requirements 23.4**

---

#### Property 17: SyncQueue round-trip offline → online

*Para qualquer* operação (feedback, check-in, checkout, reporte) submetida enquanto offline, deve existir exatamente um registro na `SyncQueueEntity` com `operationType` e `payload` correspondentes, e após o `SyncManager` processar a fila com sucesso, o campo `isSynced` desse registro deve ser `true`.

**Validates: Requirements 24.7, 26.8, 28.7**

---

#### Property 18: Detail panel exibe os 20 feedbacks mais recentes

*Para qualquer* lista de N feedbacks associados a um ponto (N >= 20), o `ChargingPointDetailSheet` deve exibir **exatamente 20 itens**, e todos os 20 exibidos devem ter timestamp **maior ou igual** ao (N-20)-ésimo feedback mais recente.

**Validates: Requirements 25.4**

---

#### Property 19: Check-out ocorre sempre após check-in

*Para qualquer* `CheckInEntity` com `checkedOutAt` não-nulo, deve valer `checkedOutAt >= checkedInAt`.

**Validates: Requirements 26.5**

---

#### Property 20: Validação de reporte rejeita submissão incompleta

*Para qualquer* tentativa de submissão de `InconsistencyReport` em que `reportType` seja vazio **ou** `description` seja vazia, o sistema **SHALL** rejeitar a submissão e o estado da lista de reportes não deve ser modificado.

**Validates: Requirements 28.5**
