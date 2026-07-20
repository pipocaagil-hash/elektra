# Requirements Document: Android App for Electric Vehicle Charging Network

## Introduction

This document outlines the requirements for transforming the existing Flask web application (v2.0) into a native Android application. The web application provides interactive map-based route planning, charging point location and status display, user feedback system, and multilingual support. The Android app should provide the same core functionality while leveraging native mobile capabilities and supporting offline operation where possible.

## Glossary

- **Android App**: The native mobile application for Android devices
- **Web App**: The existing Flask-based web application (v2.0) running on port 5001
- **Backend API**: The existing Flask web server endpoints that serve data and handle authentication
- **Charging Point**: A location where electric vehicles can be charged, with status indicators
- **Route Planning**: Computing driving directions between a starting location and destination
- **User Feedback**: System for reporting charging point status (working or problem)
- **Offline Mode**: Application functionality available without network connectivity
- **OpenRouteService (ORS)**: External API used for route calculation
- **SQLite**: Local database engine for storing data on the device
- **Connector_Type**: The physical connector standard for electric vehicle charging (Type 1, Type 2, CCS, CHAdeMO, Tesla, GB/T)
- **Reliability_Indicator**: A color-coded visual representation of a Charging Point's dependability based on community feedback score provided by the Backend API
- **Problem_Type**: A predefined category describing a specific Charging Point issue (broken, occupied, access_issues, payment_issues, cable_issues, slow_charging, other)
- **Check_In**: A user action recording the user's presence at a Charging Point, including timestamp, user identifier, and optional notes
- **Inconsistency_Report**: A user-submitted report about incorrect or outdated Charging Point data
- **Usage_Frequency**: A calculated metric provided by the Backend API indicating how often a Charging Point is used (never, rarely, occasionally, frequently)
- **Usage_Trend**: A calculated metric provided by the Backend API showing whether Charging Point usage is increasing, stable, or decreasing
- **Sync_Queue**: A local Room database table that queues offline actions (check-ins, enhanced feedback, reports) for later synchronization with the Backend API

## Requirements

### Requirement 1: User Authentication

**User Story:** As a user, I want to log in to the Android app, so that I can access my account and feedback history.

#### Acceptance Criteria

1. THE Android App SHALL provide a login screen with username and password fields
2. WHEN login credentials are submitted, THE Android App SHALL authenticate with the Backend API
3. IF authentication fails, THE Android App SHALL display an error message
4. WHERE authentication succeeds, THE Android App SHALL store the session token locally
5. IF the session token expires, THE Android App SHALL redirect the user to the login screen

### Requirement 2: Charging Point Display

**User Story:** As a user, I want to see charging points on a map, so that I can find available charging stations near me.

#### Acceptance Criteria

1. WHEN the map screen is opened, THE Android App SHALL display charging points as markers
2. WHILE the app is online, THE Android App SHALL fetch charging point data from the Backend API
3. WHILE the app is offline, THE Android App SHALL display charging points from local cache
4. FOR EACH charging point, THE Android App SHALL display availability status using color coding:
   - Green for available
   - Red for occupied
   - Orange for under maintenance
   - Gray for disabled
5. WHEN a charging point marker is tapped, THE Android App SHALL display a popup with detailed information

### Requirement 3: Route Planning

**User Story:** As a user, I want to plan a route to a charging point, so that I can navigate to it.

#### Acceptance Criteria

1. WHEN a destination is selected, THE Android App SHALL allow the user to set their current location as the starting point
2. WHEN the route calculation is initiated, THE Android App SHALL compute directions using the Backend API or local routing
3. IF the Backend API is unavailable, THE Android App SHALL attempt to calculate route using offline routing
4. WHEN a route is calculated, THE Android App SHALL display the route on the map
5. WHEN a route is displayed, THE Android App SHALL show estimated travel distance and time

### Requirement 4: User Feedback Submission

**User Story:** As a user, I want to report charging point status, so that other users benefit from accurate information.

#### Acceptance Criteria

1. WHEN a charging point popup is displayed, THE Android App SHALL show feedback buttons ("Working" and "Report Problem")
2. WHEN the "Working" button is tapped, THE Android App SHALL submit feedback to the Backend API
3. WHEN the "Report Problem" button is tapped, THE Android App SHALL display a problem selection dialog
4. WHERE a problem type is selected and confirmed, THE Android App SHALL submit feedback with problem type to the Backend API
5. IF the Backend API is unavailable, THE Android App SHALL queue feedback for later submission
6. WHEN feedback is submitted successfully, THE Android App SHALL update local counters and display confirmation
7. IF both feedback buttons are active simultaneously, THE Android App SHALL prevent any feedback submission until the user clarifies their intent

### Requirement 5: Offline Functionality

**User Story:** As a user, I want to use the app without internet connectivity, so that I can still access charging point information.

#### Acceptance Criteria

1. WHEN the app starts offline, THE Android App SHALL load charging point data from local database
2. WHILE offline, THE Android App SHALL allow route planning using cached data
3. WHILE offline, THE Android App SHALL allow feedback submission with local storage
4. WHEN connectivity is restored, THE Android App SHALL synchronize local feedback with the Backend API
5. THE Android App SHALL indicate connectivity status to the user
6. IF no cached data is available offline, THE Android App SHALL disable route planning and show an error message

### Requirement 6: Multilingual Support

**User Story:** As a Portuguese or English speaking user, I want to use the app in my preferred language, so that I can understand all interface elements.

#### Acceptance Criteria

1. WHEN the app is first launched, THE Android App SHALL detect the device language
2. WHERE the device language is Portuguese, THE Android App SHALL display interface in Portuguese by default
3. WHERE the device language is English, THE Android App SHALL display interface in English by default
4. WHEN the user changes the language setting, THE Android App SHALL update all text resources immediately
5. THE Android App SHALL support at least Portuguese (pt-BR) and English (en) languages
6. THE Android App SHALL use device language as the default and NOT allow manual language selection override

### Requirement 7: Data Persistence

**User Story:** As a user, I want my data to persist across app sessions, so that I don't lose my preferences or cached data.

#### Acceptance Criteria

1. THE Android App SHALL store user authentication tokens securely
2. THE Android App SHALL cache charging point data in local SQLite database
3. THE Android App SHALL store user feedback locally before synchronization
4. THE Android App SHALL preserve user's last selected location and route preferences
5. WHEN the app is uninstalled, THE Android App SHALL clear all local data

### Requirement 8: Map Integration

**User Story:** As a user, I want to see an interactive map, so that I can navigate and explore charging points.

#### Acceptance Criteria

1. THE Android App SHALL use OpenRouteService API as the default map provider
2. WHEN the map is displayed, THE Android App SHALL show current user location
3. WHEN charging points are loaded, THE Android App SHALL render them as map markers
4. WHEN a route is displayed, THE Android App SHALL render the route path on the map
5. THE Android App SHALL support map zoom, pan, and satellite view toggles
6. IF location services are denied or unavailable, THE Android App SHALL NOT display the map
7. THE Android App SHALL support Google Maps API as an alternative (future enhancement)

### Requirement 9: Error Handling

**User Story:** As a user, I want clear error messages when something goes wrong, so that I can understand and resolve issues.

#### Acceptance Criteria

1. IF the Backend API is unreachable, THE Android App SHALL display a clear error message
2. IF authentication fails, THE Android App SHALL provide specific error guidance
3. IF route calculation fails, THE Android App SHALL suggest alternative actions
4. IF offline mode is active, THE Android App SHALL indicate which features are limited
5. THE Android App SHALL log errors for debugging without exposing sensitive information
6. IF sensitive data cannot be safely removed from logs, THE Android App SHALL skip logging

### Requirement 10: Performance

**User Story:** As a user, I want the app to respond quickly, so that I can get information when I need it.

#### Acceptance Criteria

1. WHEN the app is launched, THE Android App SHALL display the main screen within 3 seconds
2. WHEN charging points are loaded, THE Android App SHALL render markers within 2 seconds
3. WHEN a route is calculated, THE Android App SHALL display results within 5 seconds
4. WHILE scrolling through charging point lists, THE Android App SHALL maintain 60 frames per second
5. WHEN switching between screens, THE Android App SHALL complete transition within 1 second

### Requirement 11: Backend API Integration

**User Story:** As a developer, I want the Android app to integrate with the existing Backend API, so that data remains consistent across platforms.

#### Acceptance Criteria

1. THE Android App SHALL use the same authentication endpoints as the Web App
2. THE Android App SHALL fetch charging point data from the Backend API endpoints
3. THE Android App SHALL submit feedback using the Backend API feedback endpoints
4. THE Android App SHALL handle API responses in JSON format
5. IF the Backend API changes, THE Android App SHALL maintain backward compatibility where possible
6. IF backward compatibility cannot be maintained for a major feature, THE Android App SHALL require version update
7. IF backward compatibility cannot be maintained for a minor feature, THE Android App SHALL continue to function without forcing reinstall

### Requirement 12: Feedback Synchronization

**User Story:** As a user, I want my feedback to sync with the server, so that my contributions are shared with all users.

#### Acceptance Criteria

1. WHEN feedback is submitted while online, THE Android App SHALL immediately send to Backend API
2. WHEN feedback is submitted while offline, THE Android App SHALL queue it for later synchronization
3. WHEN connectivity is restored, THE Android App SHALL automatically synchronize queued feedback
4. WHEN feedback synchronization completes, THE Android App SHALL update local data with server response
5. IF synchronization fails, THE Android App SHALL retry with exponential backoff

### Requirement 13: Security

**User Story:** As a user, I want my data to be secure, so that my credentials and feedback are protected.

#### Acceptance Criteria

1. THE Android App SHALL use HTTPS for all Backend API communications
2. THE Android App SHALL store authentication tokens using Android Keystore or equivalent secure storage
3. THE Android App SHALL NOT log sensitive user information
4. WHEN the app is backgrounded, THE Android App SHALL clear sensitive data from memory
5. THE Android App SHALL validate all server responses before processing

### Requirement 14: Navigation Integration

**User Story:** As a user, I want to navigate to a charging point, so that I can follow directions in real-time.

#### Acceptance Criteria

1. WHEN a route is displayed, THE Android App SHALL provide a "Start Navigation" button
2. WHEN "Start Navigation" is tapped, THE Android App SHALL launch Google Maps or equivalent navigation app
3. WHEN navigation is launched, THE Android App SHALL pass the destination coordinates
4. WHEN navigation completes, THE Android App SHALL return to the app state
5. THE Android App SHALL handle cases where no navigation app is installed

### Requirement 15: Charging Point Details

**User Story:** As a user, I want detailed information about charging points, so that I can make informed decisions.

#### Acceptance Criteria

1. WHEN a charging point marker is tapped, THE Android App SHALL display:
   - Location name
   - Full address
   - Connector type
   - Power level
   - Current availability status
   - Working count and problem count
2. WHEN the charging point details are displayed, THE Android App SHALL show feedback statistics
3. THE Android App SHALL allow users to report issues directly from the details screen
4. WHEN feedback is submitted, THE Android App SHALL update displayed counters
5. THE Android App SHALL display last feedback timestamp
6. IF no feedback was actually submitted, THE Android App SHALL NOT update counters

### Requirement 16: Search and Filter

**User Story:** As a user, I want to search and filter charging points, so that I can find what I need quickly.

#### Acceptance Criteria

1. WHEN the map screen is displayed, THE Android App SHALL provide a search bar
2. WHEN text entry stops (debounce delay), THE Android App SHALL filter charging points by name or address
3. WHERE a filter is applied, THE Android App SHALL update the map to show only matching points
4. THE Android App SHALL allow filtering by availability status
5. WHEN filters are cleared, THE Android App SHALL restore all charging points to display
6. IF no filter is currently active, THE Android App SHALL NOT update the map or show matching points

### Requirement 17: User Preferences

**User Story:** As a user, I want to customize my app experience, so that I can set my preferences.

#### Acceptance Criteria

1. THE Android App SHALL provide a settings screen
2. WHERE the user changes language preference, THE Android App SHALL apply the change immediately
3. WHERE the user changes map type preference, THE Android App SHALL update the map display
4. THE Android App SHALL remember user's last selected location
5. THE Android App SHALL allow toggling of offline mode notifications

### Requirement 18: Data Synchronization Strategy

**User Story:** As a developer, I want a clear data synchronization strategy, so that the app works reliably in all network conditions.

#### Acceptance Criteria

1. WHEN online, THE Android App SHALL prioritize Backend API data over local cache
2. WHEN offline, THE Android App SHALL use local cache as the primary data source
3. THE Android App SHALL implement a sync queue for feedback submissions
4. WHEN sync completes, THE Android App SHALL update local data with server responses
5. THE Android App SHALL handle sync conflicts by prioritizing server data
6. IF the local cache is empty or corrupted when offline, THE Android App SHALL still use the local cache

### Requirement 19: Map Click Interaction

**User Story:** As a user, I want to select locations by clicking on the map, so that I can set my starting point easily.

#### Acceptance Criteria

1. WHEN the user taps on the map, THE Android App SHALL allow setting a custom starting point
2. WHEN a custom location is selected, THE Android App SHALL find the nearest charging point
3. IF a charging point is within proximity, THE Android App SHALL use that point as the starting location
4. WHEN a starting location is set, THE Android App SHALL display a marker and enable route calculation
5. THE Android App SHALL allow switching between custom and charging point locations
6. IF no location has been established, THE Android App SHALL NOT enable location switching
7. IF the marker display or route calculation fails, THE Android App SHALL NOT consider the starting location successfully set

### Requirement 20: Share Route Functionality

**User Story:** As a user, I want to share routes with others, so that I can help them find charging points.

#### Acceptance Criteria

1. WHEN a route is calculated successfully, THE Android App SHALL provide a "Share Route" button
2. WHEN "Share Route" is tapped, THE Android App SHALL generate a shareable link or message
3. THE Android App SHALL include origin and destination information in the share content
4. WHEN shared, THE Android App SHALL open the device's share sheet
5. THE Android App SHALL handle cases where no sharing app is available

### Requirement 21: Filtrar por Tipo de Conector

**User Story:** As a user, I want to filter charging points by connector type, so that I can find stations compatible with my vehicle.

#### Acceptance Criteria

1. THE Android App SHALL display connector type filter options (Type 1, Type 2, CCS, CHAdeMO, Tesla, GB/T) accessible from the map screen
2. THE Android App SHALL support multi-selection of connector types simultaneously
3. WHEN the user selects one or more connector types, THE Android App SHALL display only charging points matching the selected connector types on the map
4. WHILE a connector filter is active, THE Android App SHALL display a badge on the filter button showing the count of active filter selections
5. WHEN filters are cleared, THE Android App SHALL restore all charging points to the map display
6. THE Android App SHALL persist the active connector filter selections in local storage across app sessions
7. WHEN the app is reopened, THE Android App SHALL restore the previously saved connector filter state

---

### Requirement 22: Indicador de Confiabilidade

**User Story:** As a user, I want to see a reliability indicator on each charging point marker, so that I can quickly assess station dependability.

#### Acceptance Criteria

1. THE Android App SHALL display a color-coded reliability icon on each charging point marker on the map
2. THE Android App SHALL use the reliability score provided by the Backend API (calculated as the ratio of working feedback to total feedback)
3. THE Android App SHALL apply the following color coding to reliability icons:
   - Green when reliability score is greater than 70%
   - Yellow when reliability score is between 40% and 70%
   - Red when reliability score is less than 40%
   - Gray when the charging point has fewer than 5 total feedback entries (insufficient data)
4. WHEN the user opens the charging point detail panel, THE Android App SHALL display the exact reliability percentage
5. WHEN new feedback is submitted for a charging point, THE Android App SHALL refresh the reliability indicator by fetching updated data from the Backend API

---

### Requirement 23: Distância até o Ponto de Carga

**User Story:** As a user, I want to see the distance from my current location to each charging point, so that I can choose the most convenient station.

#### Acceptance Criteria

1. WHEN location permissions are granted, THE Android App SHALL calculate the distance from the user's current GPS location to each visible charging point using the Haversine formula on-device
2. THE Android App SHALL display the calculated distance on each charging point marker and in the detail panel
3. WHEN the user's location changes by more than 50 meters, THE Android App SHALL recalculate and update all displayed distances
4. THE Android App SHALL display distance in kilometers with one decimal place for distances under 10 km and in whole kilometers for distances of 10 km or more
5. IF location permissions are denied, THEN THE Android App SHALL display "Distância indisponível" for all charging points and continue functioning without distance features

---

### Requirement 24: Feedback Aprimorado

**User Story:** As a user, I want to submit detailed feedback about charging point problems, so that I can provide specific information to help other users.

#### Acceptance Criteria

1. THE Android App SHALL retain the existing "Working" and "Problem" feedback options from Requirement 4
2. WHEN the user selects "Problem", THE Android App SHALL require selection of a Problem_Type before allowing submission, with options: broken, occupied, access_issues, payment_issues, cable_issues, slow_charging, other
3. THE Android App SHALL provide an optional free-text comment field accepting up to 500 characters
4. THE Android App SHALL display a character counter for the comment field
5. THE Android App SHALL validate that a Problem_Type is selected before submitting a "Problem" feedback
6. WHEN online, THE Android App SHALL submit the enhanced feedback (status, Problem_Type, comment) to the Backend API
7. IF the Backend API is unavailable, THEN THE Android App SHALL store the enhanced feedback in the Sync_Queue in the local Room database for later synchronization

---

### Requirement 25: Painel de Detalhe Completo

**User Story:** As a user, I want to see comprehensive information about a charging point in the detail panel, so that I can make a fully informed decision before navigating there.

#### Acceptance Criteria

1. WHEN the user taps a charging point marker, THE Android App SHALL display a detail panel with all available information including name, address, connector types, power level, availability status, reliability indicator, and distance
2. WHERE operating hours data is available from the Backend API, THE Android App SHALL display the operating hours in the detail panel
3. WHERE amenities data is available from the Backend API, THE Android App SHALL display amenities in the detail panel
4. THE Android App SHALL display the 20 most recent feedback entries in the detail panel with their type, Problem_Type (if applicable), comment, and relative timestamp
5. THE Android App SHALL display usage metrics (last check-in, Usage_Frequency, Usage_Trend) in the detail panel when available from the Backend API
6. THE Android App SHALL provide a "Navegar" button in the detail panel that opens the charging point coordinates in the device's preferred external navigation app
7. THE Android App SHALL provide a "Compartilhar" button in the detail panel that opens the native Android share sheet with the charging point name, address, and coordinates

---

### Requirement 26: Check-in no Ponto de Carga

**User Story:** As a user, I want to check in when I arrive at a charging point, so that I can track my charging history and contribute usage data.

#### Acceptance Criteria

1. THE Android App SHALL display a "Check-in" button in the charging point detail panel
2. WHEN the user taps "Check-in", THE Android App SHALL record the current timestamp, user identifier, and charging point identifier as a Check_In
3. THE Android App SHALL allow the user to add optional notes up to 200 characters during check-in
4. WHEN a check-in is active, THE Android App SHALL replace the "Check-in" button with a "Check-out" button and display the elapsed duration
5. WHEN the user taps "Check-out", THE Android App SHALL record the check-out timestamp and calculate the total duration
6. THE Android App SHALL display the user's check-in history in a dedicated "Meus Check-ins" screen
7. WHEN online, THE Android App SHALL submit check-in and check-out data to the Backend API immediately
8. IF the Backend API is unavailable, THEN THE Android App SHALL store check-in and check-out data in the Sync_Queue in the local Room database for later synchronization

---

### Requirement 27: Última Utilização e Métricas de Uso

**User Story:** As a user, I want to see when a charging point was last used and how frequently it is used, so that I can assess whether the station is actively functioning.

#### Acceptance Criteria

1. THE Android App SHALL display the last check-in timestamp for each charging point in the detail panel, formatted in relative time (e.g., "há 2 horas", "há 3 dias")
2. IF a charging point has no recorded check-ins, THEN THE Android App SHALL display "Nunca utilizado"
3. THE Android App SHALL display the Usage_Frequency indicator from the Backend API using the following labels: "Nunca" (never), "Raramente" (rarely), "Ocasionalmente" (occasionally), "Frequentemente" (frequently)
4. THE Android App SHALL display the Usage_Trend indicator from the Backend API using the following labels: "Crescendo" (increasing), "Estável" (stable), "Caindo" (decreasing)
5. THE Android App SHALL use color coding and icons for Usage_Frequency and Usage_Trend indicators to improve visual clarity in the detail panel

---

### Requirement 28: Reportar Inconsistência de Dados

**User Story:** As a user, I want to report data errors about a charging point, so that the information quality improves for all users.

#### Acceptance Criteria

1. THE Android App SHALL display a "Reportar Problema" button in the charging point detail panel
2. WHEN the user taps "Reportar Problema", THE Android App SHALL display an Inconsistency_Report form with a required dropdown of inconsistency types: localização errada, conector incorreto, potência errada, informação desatualizada, não existe, endereço incorreto, outro
3. THE Android App SHALL require a description field with minimum 1 character and maximum 500 characters
4. THE Android App SHALL display a character counter for the description field
5. THE Android App SHALL validate that both an inconsistency type and a description are provided before allowing submission
6. WHEN online, THE Android App SHALL submit the Inconsistency_Report to the Backend API
7. IF the Backend API is unavailable, THEN THE Android App SHALL store the Inconsistency_Report in the Sync_Queue in the local Room database for later synchronization
8. THE Android App SHALL provide a "Meus Reportes" screen displaying the user's submitted Inconsistency_Reports with their current status (pending, reviewed, resolved, rejected)

---

## Non-Functional Requirements

### Performance
- App launch time: < 3 seconds on mid-range devices
- Map rendering: < 2 seconds for charging points
- Route calculation: < 5 seconds
- UI responsiveness: 60 FPS for animations and scrolling

### Security
- All API communications must use HTTPS
- Authentication tokens must be stored securely
- No sensitive data in logs
- Session tokens must expire after inactivity

### Compatibility
- Minimum Android version: API 26 (Android 8.0)
- Target Android version: API 34 (Android 14)
- Support for both phone and tablet form factors

### Maintainability
- Code must follow Android best practices
- Use modern Android architecture components
- Implement proper error handling and logging
- Write unit tests for core functionality

### Accessibility
- Support screen readers (TalkBack)
- Provide sufficient color contrast
- Support text size scaling
- Ensure touch targets are at least 48dp

## Dependencies

- **Backend API**: Existing Flask web server (v2.0) on port 5001
- **Authentication**: Same user credentials system as Web App
- **Charging Point Data**: Same CSV source as Web App
- **Feedback System**: Same SQLite database schema as Web App
- **Mapping**: OpenRouteService API (primary) / Google Maps API (future alternative)
- **Routing**: OpenRouteService API (same as Web App) or offline routing library

## Assumptions

1. The Backend API will remain stable and maintain the same endpoints
2. The charging point data will be available through the Backend API
3. Users will have internet connectivity for initial setup and authentication
4. OpenRouteService API will be used for map display and routing (production)
5. Google Maps API can be added later as an alternative (future enhancement)
6. The OpenRouteService API will continue to provide route calculation services

## Constraints

1. The app must work with the existing Backend API without major modifications
2. The app must use the same authentication system as the Web App
3. The app must support the same charging point data format
4. The app must maintain the same feedback system and database schema
5. The app must support both Portuguese and English languages