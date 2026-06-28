# Requirements Document

# Desktop Web Sprint Integration

## Introduction

This document specifies the requirements for integrating three sprints of new features into the existing **Flask-based web application** for the Electric Vehicle Charging Network. The focus is on **online-first functionality** with desktop/browser usage in mind, allowing users to find compatible charging stations and make informed decisions based on community feedback.

**Primary Focus: Online Desktop Web Experience**
- Connector type filtering
- Reliability indicators and community ratings display
- Distance calculation from user location
- Enhanced feedback submission
- Check-in functionality  
- Usage metrics and data quality reporting

**Optional/Future Features (Lower Priority):**
- Offline PWA capabilities
- Mobile-responsive optimizations
- Advanced caching strategies
- Analytics dashboard

## Glossary

- **Web_App**: The existing Flask-based web application for the Electric Vehicle Charging Network
- **Charging_Point**: A physical location with electric vehicle charging infrastructure displayed in the Web_App
- **User**: An authenticated person using the Web_App via a web browser
- **Connector_Type**: The physical connector standard for electric vehicle charging (Type 1, Type 2, CCS, CHAdeMO, Tesla, GB/T)
- **Reliability_Indicator**: A color-coded visual representation of Charging_Point reliability based on User feedback
- **Feedback**: User-submitted information about Charging_Point status (Working or Problem)
- **Problem_Type**: A predefined category describing a specific Charging_Point issue (broken, occupied, access issues, payment issues, cable issues, slow charging, other)
- **Check_In**: A User action recording their presence at a Charging_Point
- **Inconsistency_Report**: A User-submitted report about incorrect or outdated Charging_Point data
- **Backend**: The Flask server providing REST endpoints and rendering HTML templates for the Web_App
- **Database**: The SQLite database storing all application data on the server
- **Distance**: The calculated geodesic proximity from User location to a Charging_Point
- **Last_Usage**: The timestamp when a Charging_Point was most recently used by any User
- **Usage_Frequency**: A calculated metric indicating how often a Charging_Point is used over time
- **Usage_Trend**: A calculated metric showing whether Charging_Point usage is increasing, stable, or decreasing
- **Filter_State**: The set of active filters applied to Charging_Point display
- **Session**: Server-side session storage for maintaining user state and authentication

## Requirements

### Requirement 1: Filter Charging Points by Connector Type

**User Story:** As a User, I want to filter Charging_Points by Connector_Type using the web interface, so that I can find charging stations compatible with my electric vehicle.

#### Acceptance Criteria

1. THE Web_App SHALL display Connector_Type filter options in a filter panel accessible from the map view
2. THE Web_App SHALL support all Connector_Types including Type 1, Type 2, CCS, CHAdeMO, Tesla, and GB/T
3. THE Web_App SHALL allow multi-selection of Connector_Types using checkboxes
4. WHEN the User selects one or more Connector_Types, THE Web_App SHALL display only Charging_Points matching the selected Connector_Types on the map
5. WHEN the User applies a filter, THE Web_App SHALL update the map display within 1 second using AJAX requests
6. THE Web_App SHALL store the Filter_State in the user Session to maintain selections during the browsing session
7. THE Web_App SHALL provide a "Clear Filters" button that restores all Charging_Points to the display
8. WHILE a filter is active, THE Web_App SHALL display a visual indicator badge showing the count of active filters
9. WHILE a filter is active, THE Web_App SHALL display the count of filtered Charging_Points
10. THE Web_App SHALL persist filter selections when the user navigates between pages within the same session

---

### Requirement 2: Display Recent User Ratings and Feedback

**User Story:** As a User, I want to view recent ratings and feedback for Charging_Points on the web interface, so that I can make informed decisions about which charging station to use based on community experience.

#### Acceptance Criteria

1. THE Web_App SHALL display working count and problem count for each Charging_Point on map markers
2. THE Web_App SHALL display the timestamp of the last Feedback for each Charging_Point
3. WHEN the User clicks a Charging_Point marker on the map, THE Web_App SHALL display the recent feedback history in a modal or side panel
4. THE Web_App SHALL display visual color-coded indicators for rating quality on Charging_Point map markers using CSS classes
5. THE Web_App SHALL provide a filter option to show only Charging_Points meeting a minimum reliability threshold
6. THE Web_App SHALL retrieve rating data from the Backend within 2 seconds
7. THE Web_App SHALL display the most recent 20 feedback entries in the feedback history view with pagination for older entries
8. THE Web_App SHALL format feedback timestamps in relative time format (e.g., "2 hours ago", "3 days ago") using JavaScript

---

### Requirement 3: Calculate and Display Reliability Indicator

**User Story:** As a User, I want to see a reliability indicator for each Charging_Point on the web map, so that I can quickly assess which stations are most dependable.

#### Acceptance Criteria

1. THE Backend SHALL calculate a reliability score as the ratio of working feedback count to total feedback count for each Charging_Point
2. THE Web_App SHALL display the Reliability_Indicator on Charging_Point markers using color-coded icons
3. THE Web_App SHALL display the exact reliability percentage in the Charging_Point detail view
4. THE Web_App SHALL use color coding where green indicates reliable (greater than 70% working), yellow indicates moderate (40% to 70% working), and red indicates unreliable (less than 40% working)
5. WHEN new Feedback is submitted for a Charging_Point, THE Backend SHALL recalculate the Reliability_Indicator within 2 seconds
6. THE Web_App SHALL automatically update the displayed Reliability_Indicator after feedback submission using AJAX
7. THE Web_App SHALL provide tooltip help text explaining the reliability calculation method to Users
8. IF a Charging_Point has fewer than 5 total feedback entries, THEN THE Web_App SHALL display "Insufficient data" instead of a Reliability_Indicator
9. THE Backend SHALL cache calculated Reliability_Indicators in the Database to avoid redundant calculations

---

### Requirement 4: Calculate and Display Distance to Charging Points

**User Story:** As a User, I want to see the Distance from my current location to each Charging_Point on the web interface, so that I can choose the most convenient charging station.

#### Acceptance Criteria

1. THE Web_App SHALL request location permissions from the User browser using the Geolocation API before accessing location data
2. WHEN location permissions are granted, THE Web_App SHALL calculate the Distance from the User current location to each visible Charging_Point using the Haversine formula via JavaScript
3. THE Web_App SHALL display the Distance on each Charging_Point marker tooltip and in list views
4. WHEN the User location changes by more than 50 meters, THE Web_App SHALL recalculate and update displayed distances
5. THE Web_App SHALL display Distance in the User preferred unit (kilometers or miles) as configured in user settings
6. IF location permissions are denied, THEN THE Web_App SHALL display "Distance unavailable" for all Charging_Points and continue functioning with degraded functionality
7. THE Web_App SHALL calculate Distance with accuracy within 50 meters of actual geodesic distance
8. THE Web_App SHALL display Distance with one decimal place for distances under 10 units and whole numbers for distances over 10 units
9. WHEN location permissions are granted, THE Web_App SHALL start calculating distances immediately without requiring page reload

---

### Requirement 5: Display Comprehensive Charging Point Details

**User Story:** As a User, I want to view detailed information about a specific Charging_Point in the web interface, so that I can decide whether it meets my charging needs.

#### Acceptance Criteria

1. WHEN the User clicks a Charging_Point marker on the map, THE Web_App SHALL open a detail modal or side panel within 1 second
2. THE Web_App SHALL display all available Charging_Point information including name, address, Connector_Type, potency, and availability status in the detail view
3. THE Web_App SHALL display the calculated Distance from the User location in the detail view
4. THE Web_App SHALL display the Reliability_Indicator, working count, and problem count in the detail view
5. WHERE operating hours data is available for a Charging_Point, THE Web_App SHALL display the operating hours in the detail view
6. THE Web_App SHALL provide a "Navigate" button that opens the Charging_Point location in an external mapping service (Google Maps) in a new browser tab
7. THE Web_App SHALL display User Feedback history and comments in the detail view with scrollable content
8. WHEN the User dismisses the detail view, THE Web_App SHALL return to the map view
9. THE Web_App SHALL provide a share button that allows the User to copy a direct link to the Charging_Point to the clipboard
10. THE Web_App SHALL display amenities information if available for the Charging_Point

---

### Requirement 6: Submit Enhanced Feedback for Charging Points

**User Story:** As a User, I want to add detailed feedback about Charging_Points using the web interface, so that I can help other Users make informed decisions and improve data quality.

#### Acceptance Criteria

1. THE Web_App SHALL provide a feedback submission form in the Charging_Point detail view
2. THE Web_App SHALL support two Feedback types: "Working" and "Problem" using radio buttons
3. WHEN the User selects "Problem" as the Feedback type, THE Web_App SHALL display and require selection of a Problem_Type from a dropdown with predefined categories (broken, occupied, access issues, payment issues, cable issues, slow charging, other)
4. THE Web_App SHALL provide an optional free-text comment textarea accepting up to 500 characters
5. THE Web_App SHALL display a character counter for the comment field using JavaScript
6. IF the User is not authenticated, THEN THE Web_App SHALL redirect the User to the login page before allowing Feedback submission
7. THE Web_App SHALL validate Feedback before submission using client-side and server-side validation ensuring all required fields are completed
8. WHEN Feedback is submitted, THE Web_App SHALL send the data to the Backend via AJAX within 5 seconds
9. WHEN Feedback submission succeeds, THE Web_App SHALL display a success notification to the User
10. WHEN Feedback is submitted, THE Web_App SHALL update the displayed Reliability_Indicator and counters immediately without page reload

---

### Requirement 7: Record Check-In at Charging Points

**User Story:** As a User, I want to check in when I arrive at a Charging_Point using the web interface, so that I can track my charging history and contribute usage data to the community.

#### Acceptance Criteria

1. THE Web_App SHALL provide a prominent "Check-in" button in the Charging_Point detail view
2. WHEN the User clicks the Check-in button, THE Web_App SHALL record the timestamp, User identifier, and Charging_Point identifier as a Check_In
3. IF the User is not authenticated, THEN THE Web_App SHALL redirect the User to the login page before recording the Check_In
4. THE Backend SHALL store Check_In data in the Database immediately upon recording
5. WHEN a Check_In is recorded, THE Web_App SHALL send the data to the Backend via AJAX within 5 seconds
6. WHEN a Check_In is successfully recorded, THE Web_App SHALL display a confirmation notification to the User
7. THE Web_App SHALL allow the User to add optional notes with maximum 200 characters during Check_In using a textarea
8. THE Web_App SHALL provide a Check_In history page displaying the User Check_In history in a table format
9. THE Web_App SHALL support optional check-out recording to track Check_In duration with a separate "Check-out" button

---

### Requirement 8: Display Last Usage Timestamp and Usage Metrics

**User Story:** As a User, I want to see when a Charging_Point was last used and how frequently it is used on the web interface, so that I can assess whether the station is actively maintained and functional.

#### Acceptance Criteria

1. THE Web_App SHALL display the Last_Usage timestamp in the Charging_Point detail view
2. THE Web_App SHALL format the Last_Usage timestamp in relative time format using JavaScript (e.g., "2 hours ago", "3 days ago")
3. IF a Charging_Point has no recorded Check_Ins, THEN THE Web_App SHALL display "Never used"
4. WHEN a new Check_In occurs for a Charging_Point, THE Backend SHALL update the Last_Usage timestamp within 1 hour
5. THE Backend SHALL calculate and the Web_App SHALL display a Usage_Frequency indicator with values: never used, rarely used (less than 0.5 check-ins per day over 30 days), occasionally used (0.5 to 2.0 check-ins per day), frequently used (greater than 2.0 check-ins per day)
6. THE Backend SHALL calculate and the Web_App SHALL display a Usage_Trend indicator showing whether usage is increasing (20% or more increase comparing recent 30 days to previous 30 days), stable (less than 20% change), or decreasing (20% or more decrease)
7. THE Web_App SHALL use color coding and icons for Usage_Frequency indicators to improve visual clarity

---

### Requirement 9: Report Data Inconsistencies

**User Story:** As a User, I want to report inconsistencies or errors about Charging_Point data using the web interface, so that the information quality improves for all Users through collaborative quality control.

#### Acceptance Criteria

1. THE Web_App SHALL provide a "Report Issue" button in the Charging_Point detail view
2. THE Web_App SHALL display a report form with inconsistency types in a dropdown including wrong location, incorrect Connector_Type, wrong potency, outdated information, does not exist, incorrect address, and other
3. WHEN the User selects an inconsistency type, THE Web_App SHALL require a description textarea with minimum 1 character and maximum 500 characters
4. THE Web_App SHALL display a character counter for the Inconsistency_Report description field using JavaScript
5. IF the User is not authenticated, THEN THE Web_App SHALL redirect the User to the login page before allowing Inconsistency_Report submission
6. THE Web_App SHALL validate the Inconsistency_Report before submission using client-side and server-side validation ensuring required fields are completed
7. WHEN an Inconsistency_Report is submitted, THE Web_App SHALL send the report to the Backend via AJAX within 5 seconds
8. WHEN an Inconsistency_Report submission succeeds, THE Web_App SHALL display a confirmation notification to the User
9. THE Web_App SHALL provide a "My Reports" page displaying the User submitted Inconsistency_Reports with their status (pending, reviewed, resolved, rejected) in a table format
10. THE Backend SHALL send an email notification to administrators when a new Inconsistency_Report is submitted

---

### Requirement 10: Location Permission Handling

**User Story:** As a User, I want to understand why the Web_App needs my location, so that I can make an informed decision about granting browser permissions.

#### Acceptance Criteria

1. WHEN the Web_App first requires location access, THE Web_App SHALL display an informational message explaining the need for location permissions before requesting permissions via the browser Geolocation API
2. THE Web_App SHALL request high-accuracy location data from the browser
3. IF the User denies location permissions, THEN THE Web_App SHALL continue functioning with degraded functionality (no Distance display or location-based features)
4. THE Web_App SHALL display a clear message with instructions on how to enable location permissions in browser settings if permissions are denied
5. WHEN location permissions are granted after initial denial, THE Web_App SHALL start calculating and displaying distances immediately
6. IF location services are disabled in the browser, THEN THE Web_App SHALL display a prompt with instructions to enable location services

---

### Requirement 11: Settings and User Preferences

**User Story:** As a User, I want to customize web app settings, so that the Web_App works according to my preferences.

#### Acceptance Criteria

1. THE Web_App SHALL provide a settings page accessible from the main navigation menu
2. THE Web_App SHALL allow the User to select preferred distance unit (kilometers or miles) using radio buttons
3. THE Web_App SHALL allow the User to select language preference (Portuguese or English) using a dropdown
4. THE Backend SHALL persist all User preferences in the Database associated with the User account
5. WHEN the User changes a preference, THE Web_App SHALL apply the change immediately throughout the app without requiring page reload using AJAX
6. THE Web_App SHALL display app version and build information in the settings page footer
7. THE Web_App SHALL allow the User to select their preferred external navigation service (Google Maps, Waze, OpenStreetMap) using radio buttons

---

### Requirement 12: Authentication Integration

**User Story:** As a User, I want to authenticate securely on the web interface, so that my feedback, check-ins, and reports are attributed to me and my data is protected.

#### Acceptance Criteria

1. THE Web_App SHALL reuse the existing authentication system for User login with username and password
2. THE Backend SHALL store authentication session data securely using Flask sessions with secure cookies
3. WHEN a session expires, THE Web_App SHALL redirect the User to the login page
4. THE Backend SHALL require authentication tokens in all requests for authenticated features (Feedback submission, Check_In recording, Inconsistency_Report submission)
5. IF a request returns 401 unauthorized status, THEN THE Web_App SHALL clear the session and redirect the User to the login page
6. THE Web_App SHALL provide a logout button in the navigation menu that clears the session and redirects to the login page
7. THE Backend SHALL not log or expose authentication tokens or session data in error messages or logs

---

### Requirement 13: Performance Optimization

**User Story:** As a User, I want the Web_App to respond quickly, so that I can find charging stations without frustrating delays.

#### Acceptance Criteria

1. THE Web_App SHALL load the map view with Charging_Points within 2 seconds of page load
2. WHEN filters are applied to Charging_Points, THE Web_App SHALL update the map display within 1 second using AJAX
3. WHEN the User clicks a Charging_Point marker, THE Web_App SHALL open the detail view within 1 second
4. WHEN the User location changes, THE Web_App SHALL recalculate and display Distance updates within 500 milliseconds using JavaScript
5. WHEN retrieving data from the Backend, THE Web_App SHALL display a loading spinner if the request has not completed within 1 second
6. THE Backend SHALL implement request throttling to limit API requests to a maximum of 10 requests per second per user
7. THE Web_App SHALL use pagination when displaying lists with more than 50 items (feedback history, check-in history, reports list)
8. THE Web_App SHALL implement map marker clustering using a JavaScript library for displaying large numbers of Charging_Points (more than 100 visible markers)

---

### Requirement 14: Error Handling and User Feedback

**User Story:** As a User, I want to receive clear error messages on the web interface, so that I understand what went wrong and how to resolve issues.

#### Acceptance Criteria

1. WHEN a network error occurs, THE Web_App SHALL display "No internet connection. Please check your connection." with a retry button using a notification banner
2. WHEN an authentication error occurs, THE Web_App SHALL display "Invalid credentials. Please log in again." and redirect to the login page
3. WHEN a Backend error occurs, THE Web_App SHALL display "Failed to load data. Please try again." with a retry button
4. WHEN a location permission error occurs, THE Web_App SHALL display "Location permission required" with an explanation and instructions in a modal dialog
5. WHEN a timeout occurs during Backend communication, THE Web_App SHALL display "Request timed out. Please try again." with a retry button
6. THE Backend SHALL log all errors to a server log file for debugging purposes
7. THE Web_App SHALL not expose technical error details, stack traces, or authentication tokens to the User in error messages

---

### Requirement 15: Accessibility Compliance

**User Story:** As a User with accessibility needs, I want the Web_App to be usable with assistive technologies, so that I can access all features regardless of my abilities.

#### Acceptance Criteria

1. THE Web_App SHALL provide ARIA labels for all interactive UI elements including buttons, markers, and form controls
2. THE Web_App SHALL support keyboard navigation for all interactive features with visible focus indicators
3. THE Web_App SHALL maintain minimum click target size of 44x44 pixels for all interactive elements
4. THE Web_App SHALL provide sufficient color contrast with a minimum ratio of 4.5:1 for all text and interactive elements according to WCAG 2.1 Level AA
5. THE Web_App SHALL support browser zoom up to 200% without loss of functionality
6. THE Web_App SHALL use semantic HTML5 elements for proper screen reader interpretation
7. THE Web_App SHALL provide alternative text descriptions for all icons, images, and map markers

---

### Requirement 16: Security and Data Protection

**User Story:** As a User, I want my data to be protected on the web platform, so that my personal information and usage patterns remain secure and private.

#### Acceptance Criteria

1. THE Backend SHALL support HTTPS for all web traffic when SSL certificates are configured *(optional for local/development deployments — HTTP is acceptable)*
2. THE Backend SHALL validate SSL/TLS certificates when HTTPS is enabled *(optional — only required when HTTPS is configured)*
3. THE Backend SHALL not store User passwords in plain text (use bcrypt or similar hashing)
4. THE Backend SHALL implement CSRF protection for all form submissions
5. THE Web_App SHALL set secure, httpOnly, and sameSite flags on session cookies
6. THE Backend SHALL sanitize all user input to prevent XSS attacks
7. THE Backend SHALL implement rate limiting to prevent brute force attacks on authentication endpoints

---

### Requirement 17: Navigation Integration with External Services

**User Story:** As a User, I want to navigate to a Charging_Point using my preferred mapping service from the web interface, so that I can receive turn-by-turn directions.

#### Acceptance Criteria

1. THE Web_App SHALL provide a "Navigate" button in the Charging_Point detail view
2. WHEN the User clicks the Navigate button, THE Web_App SHALL open the Charging_Point location in the User preferred external mapping service in a new browser tab
3. THE Web_App SHALL support launching Google Maps, Waze, and OpenStreetMap with the Charging_Point coordinates
4. THE Web_App SHALL pass the Charging_Point name and address as the destination to the external mapping service
5. THE Web_App SHALL remember the User preferred navigation service selection in their settings
