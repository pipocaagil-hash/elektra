# Route Mapping with OpenRouteService & User Feedback System

This project provides a web application for:
- Interactive map-based route planning with click-to-select functionality
- Computing routes between locations using the [OpenRouteService API](https://openrouteservice.org/)
- Displaying charging points with real-time availability status
- Browser-based authentication with secure login functionality
- Remote access via ngrok tunnel (no firewall configuration needed)
- **User feedback system** - Report charging point status and problems

## Versions

- **v1.0** (Port 5000): Original features - route mapping, point selection, addresses, shareable URLs
  - **Note**: v1.0 is deprecated and kept only for reference/testing. Do not use in production.
- **v2.0** (Port 5001): v1.0 + User Feedback System with SQLite database
  - **Note**: v2.0 is the official and actively maintained version.

**Use v2.0 for all production purposes.** The v1.0 code is preserved only for historical comparison and testing.

## Requirements

Install the required dependencies listed in `requirements.txt`:

```bash
pip install -r requirements.txt
pip install pyngrok  # For remote access with ngrok
```

## Project Structure

```
app_gps_abastecer_carroeletrico/
├── src/                          # Source code
│   ├── auth/                     # Authentication module
│   │   ├── __init__.py
│   │   └── credential_store.py   # User credentials management
│   ├── core/                     # Core application logic
│   │   ├── web_main.py           # HTTP entry point
│   │   └── web_server.py         # Flask web server with authentication
│   ├── utils/                    # Utility functions
│   │   ├── calc_functions.py     # Route calculation and map creation
│   │   ├── csv_helpers.py        # CSV parsing and location management
│   │   └── db_helpers.py         # SQLite database layer (v2.0)
│   └── templates/                # HTML templates
│       ├── login.html            # Login page
│       ├── register.html         # Registration page
│       ├── main_app.html         # Dashboard
│       ├── map_view.html         # Interactive map (Leaflet-based)
│       └── case2.html            # Legacy route selection
├── data/                         # Data files
│   ├── coordinate_bases/         # CSV files with coordinates
│   │   └── mock_coords_berlin.csv
│   ├── database/                 # SQLite database (v2.0)
│   │   ├── app.db               # User feedback database
│   │   ├── .gitkeep             # Folder marker
│   │   └── .gitignore           # Ignore *.db files
│   ├── certificates/             # HTTPS certificates (auto-generated)
│   └── credentials/              # API tokens and user credentials
│       ├── api_tokens.py         # OpenRouteService API key
│       ├── ngrok_autotoken.py    # ngrok authentication token
│       └── users.json            # User accounts (auto-generated)
├── docs/                         # Project documentation
├── docs_kiro/                    # Kiro specification files
│   ├── README.md                 # Documentation index
│   ├── requirements.md           # Feature requirements
│   ├── feature_user_feedback_system.md  # v2.0 planning
│   └── archive/                  # Previous planning documents
├── output/                       # Generated HTML maps
├── generate_cert.py              # HTTPS certificate generator
├── scripts/                      # Launcher scripts and utilities
│   ├── README.md                # Scripts documentation
│   ├── run_v1_port_5000.py      # v1.0 launcher with ngrok
│   ├── run_v2_port_5001.py      # v2.0 launcher with ngrok
│   └── test_v2_setup.py         # v2.0 setup verification
├── run_with_ngrok.py             # Legacy remote access script
├── test_v2_setup.py              # v2.0 setup verification
├── RUN_VERSIONS.md               # Version running instructions
├── V2_IMPLEMENTATION_SUMMARY.md  # v2.0 implementation details
├── REMOTE_ACCESS.md              # Remote access instructions
├── requirements.txt              # Python dependencies
└── README.md
```

## API Key Setup

You need an API key from OpenRouteService.
Save it in `data/credentials/api_tokens.py`:

Source: https://account.heigit.org/manage/key

```python
openroutesource_apikey = "YOUR_API_KEY_HERE"
```

## Quick Start

### v2.0 (Official Version)

```bash
python scripts/run_v2_port_5001.py
```

Access: http://localhost:5001

**Default Credentials:**
- Username: `admin`, Password: `password123`
- Username: `user`, Password: `password123`

### v1.0 (Deprecated - For Reference Only)

```bash
python scripts/run_v1_port_5000.py
```

Access: http://localhost:5000

**Note**: v1.0 is deprecated and kept only for reference/testing. Use v2.0 for all production purposes.

### Run Both Simultaneously

**Terminal 1:**
```bash
python scripts/run_v1_port_5000.py
```

**Terminal 2:**
```bash
python scripts/run_v2_port_5001.py
```

Each version will have its own ngrok URL for remote access.

## v2.0 Features

### User Feedback System

**"Is Working" Button (Green)**
- Indicates that a charging point is working
- Stores: User, Point ID, Timestamp
- Updates working_count counter

**"Report Problem" Button (Red)**
- Reports problems with charging points
- Modal with 6 problem types (single selection required):
  - Charger not working
  - Incompatible or damaged connector
  - Not providing power
  - Point inaccessible (blocked/closed)
  - Parking spot occupied by non-electric vehicle
  - Equipment physically damaged
- Stores: User, Point ID, Problem Type, Timestamp
- Updates problem_count counter

### Database

- **Location**: `data/database/app.db`
- **Type**: SQLite
- **Tables**:
  - `points` - Charging point information with feedback counters
  - `point_feedback` - User feedback records with timestamps

Database is created automatically on first run.

## CSV Format

The CSV file should contain location data with availability status:

```csv
latitude,longitude,location_name,location_type,connector_type,potency,availability,address
52.520008,13.404954,Berlin Mitte,charging_station,Type2,22kW,Livre,"Mitte, Berlin"
52.527759,13.302929,Tiergarten,charging_station,CCS,50kW,Ocupado,"Tiergarten, Berlin"
52.515817,13.454597,Friedrichshain,charging_station,Type2,11kW,Em manutenção,"Friedrichshain, Berlin"
```

**availability values:**
- `Livre` - Available
- `Ocupado` - Occupied
- `Em manutenção` - Under maintenance
- `Desativado` - Disabled

## Map Features

- **Click to Select**: Click anywhere on the map to set your starting point
- **Charging Point Markers**: Color-coded by availability status
  - Green: Available
  - Red: Occupied
  - Orange: Under maintenance
  - Gray: Disabled
- **Popup Information**: Click markers to see detailed charging point info
- **Route Calculation**: Select destination and calculate optimal route
- **Shareable URLs**: Generate and share routes with others
- **User Feedback** (v2.0): Report point status and problems
- **Language Support**: Portuguese and English

## Authentication

The web application includes:
- Browser-based login and registration
- bcrypt password hashing with salt
- Session management
- Role-based access (admin/user)
- JSON credential storage

## Remote Access

Both versions support remote access via ngrok tunnel (no firewall configuration needed):

```bash
python run_v1_port_5000.py  # Creates ngrok URL for v1.0
python run_v2_port_5001.py  # Creates ngrok URL for v2.0
```

See `REMOTE_ACCESS.md` for detailed instructions.

## Testing v2.0

Run the setup verification script:

```bash
python scripts/test_v2_setup.py
```

This verifies:
- Database initialization
- Table structure
- Feedback functions
- Flask app and endpoints

## Documentation

- `scripts/README.md` - Script documentation and usage
- `docs_kiro/README.md` - Specification and design documents
- `RUN_VERSIONS.md` - Version comparison and running instructions
- `V2_IMPLEMENTATION_SUMMARY.md` - v2.0 implementation details
- `REMOTE_ACCESS.md` - Remote access instructions
- `docs_kiro/feature_user_feedback_system.md` - v2.0 planning and architecture

## Recent Improvements

- **v2.0 Release (Current)**: User feedback system with SQLite database
- Implemented pure Leaflet map (replaced Folium)
- Direct map click event handling
- Color-coded charging point markers
- Interactive marker popups with selection button
- Portuguese language support
- Real-time availability status display
- Remote access via ngrok tunnel (no firewall needed)
- Shareable route URLs
- Error handling and validation
- **Bug Fixes & Enhancements**:
  - Fixed share route modal close button (proper backdrop overlay)
  - Added success confirmation toast notifications for feedback submissions
  - Fixed "Está Funcionando" feedback submission (HTTP 400 error)
  - Share route button now disabled (gray) until route is calculated
  - Improved ngrok launcher script path resolution

## License

This project is for educational and personal use.

