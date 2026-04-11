# Project Documentation: Route Mapping Application

## Overview
This is a Python-based route mapping application that uses the OpenRouteService API to compute and visualize routes between geographic coordinates. The application reads coordinates from CSV files and generates interactive HTML maps using Folium.

## Purpose
The application helps users:
- Visualize multiple geographic locations on an interactive map
- Calculate driving routes between coordinates
- Display distances between points
- Generate two types of route maps:
  - Multi-point routes connecting all markers
  - Point-to-point routes between specific locations

## Technology Stack
- **Python 3.x**: Core programming language
- **pandas**: CSV data processing
- **folium**: Interactive map generation
- **openrouteservice**: Route calculation API client

## Project Structure

```
app_gps_abastecer_carroeletrico/
├── coordinate_bases/          # CSV files with location coordinates
│   └── mock_coords_berlin.csv # Example Berlin locations
├── credentials/               # API credentials (not in repo)
│   └── api_tokens.py         # OpenRouteService API key
├── utils/                    # Utility functions
│   └── calc_functions.py    # Core routing and mapping functions
├── output/                   # Generated HTML maps
│   ├── route_map.html       # Multi-point route output
│   └── A_B_route_map.html   # Point-to-point route output
├── docs/                     # Project documentation
├── main.py                   # Application entry point
├── requirements.txt          # Python dependencies
└── README.md                # User guide
```

## Core Components

### 1. Main Application (`main.py`)
Entry point that:
- Loads coordinates from CSV
- Creates base map with markers
- Prompts user to select route type (case 1 or 2)
- Generates and saves the appropriate route map

### 2. Utility Functions (`utils/calc_functions.py`)

#### Data Processing
- `read_coordinates(csv_path)`: Reads CSV and returns list of (lat, lng) tuples

#### Map Creation
- `create_map(center, zoom_start=13)`: Creates Folium map instance
- `add_markers(m, coords)`: Adds basic markers to map
- `add_markers_with_distances(m, coords)`: Adds markers with distance calculations

#### Route Calculation
- `compute_route(coords, api_key)`: Calls OpenRouteService API for route
- `haversine_distance_km(coord1, coord2)`: Calculates great-circle distance
- `add_route_to_map(m, route_geojson)`: Renders route on map

#### High-Level Functions
- `plot_route_from_csv()`: Complete workflow for point-to-point routing
- `add_full_route_and_save_map()`: Complete workflow for multi-point routing

### 3. Data Format (`coordinate_bases/`)
CSV files must contain:
- `latitude`: Decimal degrees
- `longitude`: Decimal degrees
- `location_name`: Human-readable location identifier (required for Case 2 start location lookup)

Example:
```csv
latitude,longitude,location_name
52.520008,13.404954,Berlin Mitte
52.527759,13.302929,Tiergarten (Start Location)
```

For Case 2 routing, mark your start location by including "Start Location" (or custom text) in the location_name field.

## Features

### Case 1: Multi-Point Route
- Connects all coordinates in CSV order
- Shows cumulative distance at each point
- Useful for planning routes through multiple stops
- Output: `output/route_map.html`

### Case 2: Point-to-Point Route
- Routes from specified start coordinate to a destination by index
- Start location is automatically read from CSV by searching for a customizable location marker (default: "Start Location")
- Validates distance doesn't exceed 6000 km (API limit)
- Shows direct distance between points
- Output: `output/A_B_route_map.html`

## API Integration

### OpenRouteService
- **Purpose**: Calculate driving routes between coordinates
- **Profile**: `driving-car` (can be changed to cycling/walking)
- **Format**: GeoJSON response
- **Limitations**: 
  - Maximum route distance: 6000 km
  - Requires valid API key
  - Rate limits apply (check ORS documentation)

### Distance Validation
The application uses the Haversine formula to pre-validate distances before API calls, preventing requests that exceed the 6000 km limit.

## Configuration

### API Key Setup
1. Register at [OpenRouteService](https://openrouteservice.org/)
2. Create `credentials/api_tokens.py`:
```python
openroutesource_apikey = "YOUR_API_KEY_HERE"
```

### Dependencies
Install via pip:
```bash
pip install -r requirements.txt
```

## Usage Workflow

1. **Prepare Data**: Add CSV file to `coordinate_bases/`
2. **Configure**: Set API key in `credentials/api_tokens.py`
3. **Run**: Execute `python main.py`
4. **Select Mode**: 
   - Enter `1` for multi-point route
   - Enter `2` for point-to-point route
5. **View Output**: Open generated HTML file in browser

## Known Limitations

1. **API Distance Limit**: Routes cannot exceed 6000 km
2. **Error Handling**: Limited validation for invalid CSV formats
3. **Routing Profile**: Currently hardcoded to "driving-car"
4. **Static Configuration**: Start/destination points for Case 2 are hardcoded in main.py

## Future Enhancements

1. **Multiple Routing Profiles**: Support walking, cycling, driving options
2. **Dynamic Point Selection**: UI for selecting start/destination
3. **Enhanced Error Handling**: Better validation and user feedback
4. **Batch Processing**: Process multiple CSV files
5. **Route Optimization**: Find optimal order for multi-point routes
6. **Authentication System**: Secure access to the application (planned)

## Technical Notes

### Coordinate Format
- OpenRouteService expects (longitude, latitude)
- Folium expects (latitude, longitude)
- The application handles conversion automatically

### Distance Calculation
Uses Haversine formula for great-circle distance:
- Assumes Earth radius of 6371 km
- Provides approximate distances (not exact road distances)
- Used for validation before API calls

## Maintenance

### Adding New Coordinate Sets
1. Create CSV in `coordinate_bases/` with required columns
2. Update `csv_path` in `main.py`
3. Adjust `map_center` if needed for better initial view

### Updating API Configuration
- Modify profile in `compute_route()` function
- Adjust zoom levels in `create_map()` for different scales
- Change output paths in main.py as needed

## License
Educational and personal use. See README.md for details.
