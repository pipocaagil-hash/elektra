# Technical Specification: Android App for EV Charging Network

## Architecture

### Clean Architecture Layers
```
Presentation Layer (UI)
├── ViewModels (state management)
├── Composables (Jetpack Compose UI)
└── Screens (full screen components)

Domain Layer (Business Logic)
├── UseCases (business operations)
└── Repositories (data abstractions)

Data Layer (Data Sources)
├── Repositories (implementation)
├── Data Sources (Remote + Local)
├── DTOs (Data Transfer Objects)
└── Entities (Room Database)
```

### Key Libraries
| Library | Purpose | Version |
|---------|---------|---------|
| Jetpack Compose | UI Toolkit | latest |
| Hilt | Dependency Injection | latest |
| Room | Local Database | latest |
| Retrofit | API Client | latest |
| Kotlin Coroutines | Async operations | latest |
| WorkManager | Background Sync | latest |
| OpenRouteService | Maps | latest |

---

## Database Schema (Room)

### ChargingPointEntity
```kotlin
@Entity(tableName = "charging_points")
data class ChargingPointEntity(
    @PrimaryKey val id: String,
    val name: String,
    val address: String,
    val lat: Double,
    val lng: Double,
    val connectorType: String,
    val potency: String,
    val availability: String,
    val reliabilityScore: Float?,
    val reliabilityStatus: String = "gray",
    val lastCheckin: Long?,
    val usageFrequency: String?,
    val usageTrend: String?
)
```

### FeedbackEntity
```kotlin
@Entity(tableName = "feedback")
data class FeedbackEntity(
    @PrimaryKey val id: String,
    val pointId: String,
    val userId: String,
    val feedbackType: String,  // "working" or "problem"
    val problemType: String?,
    val comment: String?,
    val timestamp: Long,
    val isSynced: Boolean = false
)
```

### CheckInEntity
```kotlin
@Entity(tableName = "check_ins")
data class CheckInEntity(
    @PrimaryKey val id: String,
    val pointId: String,
    val userId: String,
    val notes: String?,
    val checkedInAt: Long,
    val checkedOutAt: Long?,
    val duration: Long?,
    val isSynced: Boolean = false
)
```

### InconsistencyReportEntity
```kotlin
@Entity(tableName = "inconsistency_reports")
data class InconsistencyReportEntity(
    @PrimaryKey val id: String,
    val pointId: String,
    val userId: String,
    val inconsistencyType: String,
    val description: String,
    val status: String = "pending",  // pending, reviewed, resolved, rejected
    val createdAt: Long,
    val isSynced: Boolean = false
)
```

### SyncQueueEntity
```kotlin
@Entity(tableName = "sync_queue")
data class SyncQueueEntity(
    @PrimaryKey val id: String,
    val operationType: String,  // FEEDBACK, CHECKIN, REPORT
    val payload: String,  // JSON
    val createdAt: Long,
    val retryCount: Int = 0,
    val status: String = "pending"  // pending, syncing, success, failed
)
```

---

## API Endpoints

### Authentication
- `POST /app/api/login` - User login
- `POST /app/api/register` - User registration

### Charging Points
- `GET /app/api/points` - List all points
- `GET /app/api/points/{id}` - Get point details

### Feedback
- `POST /app/api/feedback` - Submit feedback

### Check-ins
- `POST /app/api/checkins` - Create check-in
- `POST /app/api/checkins/{id}/checkout` - Check-out

### Reports
- `POST /app/api/reports` - Submit report

---

## State Management

### ViewModel State Pattern
```kotlin
sealed interface UiState<out T> {
    object Loading : UiState<Nothing>
    data class Success<T>(val data: T) : UiState<T>
    data class Error(val message: String) : UiState<Nothing>
}
```

### Example ViewModel
```kotlin
@HiltViewModel
class ChargingPointsViewModel @Inject constructor(
    private val repository: ChargingPointsRepository
) : ViewModel() {
    private val _uiState = MutableStateFlow<UiState<List<ChargingPoint>>>(UiState.Loading)
    val uiState: StateFlow<UiState<List<ChargingPoint>>> = _uiState.asStateFlow()
    
    init {
        loadChargingPoints()
    }
    
    private fun loadChargingPoints() {
        viewModelScope.launch {
            _uiState.value = UiState.Loading
            try {
                val points = repository.getChargingPoints()
                _uiState.value = UiState.Success(points)
            } catch (e: Exception) {
                _uiState.value = UiState.Error(e.message ?: "Unknown error")
            }
        }
    }
}
```

---

## Offline-First Strategy

### Sync Flow
1. User action creates local record
2. Record marked as `isSynced = false`
3. SyncQueueEntity created with operation type
4. Background worker processes queue when online
5. On success, mark record as synced
6. On failure, increment retry count

### Sync Priority
1. Feedback (highest priority)
2. Check-ins
3. Reports (lowest priority)

---

## Authentication Flow

### Token Storage
- Use Android Keystore for encryption
- Store encrypted token in SharedPreferences
- Token format: JWT

### Session Management
```kotlin
class SessionManager @Inject constructor(
    private val sharedPreferences: SharedPreferences
) {
    fun saveToken(token: String) {
        val encrypted = encrypt(token)
        sharedPreferences.edit().putString("auth_token", encrypted).apply()
    }
    
    fun getToken(): String? {
        val encrypted = sharedPreferences.getString("auth_token", null)
        return encrypted?.let { decrypt(it) }
    }
    
    fun clearToken() {
        sharedPreferences.edit().remove("auth_token").apply()
    }
}
```

---

## Location Permissions

### Permission Flow
1. Check if permission already granted
2. If not, request `ACCESS_FINE_LOCATION`
3. On grant, start location tracking
4. On denial, show explanation and fallback

### Code Example
```kotlin
@Composable
fun WithLocationPermissions(
    onPermissionGranted: () -> Unit,
    onPermissionDenied: () -> Unit
) {
    val launcher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { isGranted ->
        if (isGranted) {
            onPermissionGranted()
        } else {
            onPermissionDenied()
        }
    }
    
   LaunchedEffect(Unit) {
        if (ContextCompat.checkSelfPermission(
                LocalContext.current,
                Manifest.permission.ACCESS_FINE_LOCATION
            ) == PackageManager.PERMISSION_GRANTED
        ) {
            onPermissionGranted()
        } else {
            launcher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
        }
    }
}
```

---

## Material Design 3 Components

### Bottom Navigation
```kotlin
BottomNavigation {
    NavigationBarItem(
        icon = { Icon(Icons.Default.Map, "Map") },
        label = { Text("Mapa") },
        selected = selectedIndex == 0,
        onClick = { /* ... */ }
    )
    // More items...
}
```

### FAB (Floating Action Button)
```kotlin
FloatingActionButton(
    onClick = { /* ... */ },
    containerColor = MaterialTheme.colorScheme.primary
) {
    Icon(Icons.Default.Filter, "Filter")
}
```

---

## Testing Strategy

### Unit Tests
- Test ViewModels in isolation
- Test UseCases with mock repositories
- Test repositories with mock data sources

### Integration Tests
- Test navigation flow
- Test database operations
- Test API integration

### Property-Based Tests
- Test Haversine formula properties
- Test filter round-trip persistence
- Test reliability classification

---

## Deployment Checklist

### Release Build
- [ ] Configure release signing key
- [ ] Enable R8 code shrinking
- [ ] Run lint checks
- [ ] Run all tests
- [ ] Build release APK
- [ ] Verify APK with zipalign
- [ ] Test on multiple devices

### Distribution
- [ ] Upload APK to distribution server
- [ ] Create release notes
- [ ] Generate QR code
- [ ] Send link to testers
- [ ] Monitor crash reports

---

## Troubleshooting

### Common Issues
1. **Room migration failed**
   - Drop database and recreate
   - Or implement proper migration

2. **Location permission denied**
   - Show rationale before requesting
   - Handle denial gracefully

3. **Sync not working**
   - Check network connectivity
   - Verify WorkManager constraints
   - Check retry count

---

## Next Steps

1. Review this spec with team
2. Get approval on database schema
3. Review API contracts
4. Begin implementation phase