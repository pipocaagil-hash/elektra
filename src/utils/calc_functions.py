# Functions to compute a route between coordinates and plot them on a map

from math import radians, sin, cos, sqrt, atan2
import pandas as pd
import folium
from openrouteservice import Client, directions


def read_coordinates(csv_path):
    """
    Reads a CSV file and returns a list of (lat, lng) tuples.
    
    Args:
        csv_path (str): Path to the CSV file with coordinates.
                         Must contain columns 'latitude' and 'longitude'.

    Returns:
        List[tuple]: List of coordinate tuples [(lat1, lng1), ...]
    """
    df = pd.read_csv(csv_path)
    coords = list(zip(df["latitude"], df["longitude"]))
    return coords

def create_map(center, zoom_start=13):
    """
    Creates a Folium map centered on the given coordinates.
    
    Args:
        center (tuple): (latitude, longitude) for initial center.
        zoom_start (int): Initial zoom level.

    Returns:
        folium.Map: Folium map instance.
    """
    m = folium.Map(location=center, zoom_start=zoom_start)
    return m

def add_markers(m, coords):
    """
    Adds markers for each coordinate to the Folium map.
    
    Args:
        m (folium.Map): Map to add markers on.
        coords (List[tuple]): List of (lat, lng) coordinates.
    """
    for lat, lng in coords:
        folium.Marker(location=(lat, lng)).add_to(m)

def add_markers_with_distances(m, coords):
    """
    Adds markers for each coordinate and shows the distance from the
    previous marker in the popup. The first marker is labeled "Start".

    Args:
        m (folium.Map): Map to add markers on.
        coords (List[tuple]): List of (lat, lng) coordinates.
    """
    total_km = 0.0
    prev = None

    for i, (lat, lng) in enumerate(coords):
        if prev is None:
            popup = "Start"
        else:
            dist = haversine_distance_km(prev, (lat, lng))
            total_km += dist
            popup = f"Point {i}: {dist:.2f} km from previous — Total: {total_km:.2f} km"

        folium.Marker(location=(lat, lng), popup=popup).add_to(m)
        prev = (lat, lng)

def compute_route(coords, api_key):
    """
    Calls an open source routing API (e.g., OpenRouteService) to compute a route.

    Args:
        coords (List[tuple]): Ordered list of coordinates for routing.
        api_key (str): Your API key for the routing service.

    Returns:
        dict: The API response (likely with geometry/polyline)
    """
    # Reformat coords for openrouteservice: [(lng, lat), ...]
    ors_coords = [(lng, lat) for lat, lng in coords]

    client = Client(key=api_key)
    # A simple directions request: profile="driving-car"
    route = client.directions(
        coordinates=ors_coords,
        profile="driving-car",
        format="geojson"
    )
    return route

def add_route_to_map(m, route_geojson):
    """
    Adds the computed route (geojson) on the Folium map.

    Args:
        m (folium.Map): Map to draw the route on.
        route_geojson (dict): GeoJSON returned by routing API.
    """
    folium.GeoJson(
        route_geojson,
        name="Route"
    ).add_to(m)

def plot_route_from_csv(
    csv_path,
    start_latitude,
    start_longitude,
    destination_index,
    api_key,
    output_html="A_B_route_map.html"
):
    """
    Reads coordinates from a CSV file, selects a destination by index,
    calculates a route from a given start coordinate, and plots everything
    on an interactive map.

    CSV format required:
        latitude,longitude

    Args:
        csv_path (str): Path to CSV with coordinates.
        start_latitude (float): Starting point latitude.
        start_longitude (float): Starting point longitude.
        destination_index (int): Index of destination in CSV.
        api_key (str): OpenRouteService API key.
        output_html (str): Output HTML file name.
    """

    # ---- Read CSV ----
    df = pd.read_csv(csv_path)

    if df.empty:
        raise ValueError("CSV file is empty.")

    if destination_index not in df.index:
        raise IndexError("Destination index out of range.")

    # ---- Extract destination ----
    destination = (
        df.loc[destination_index, "latitude"],
        df.loc[destination_index, "longitude"]
    )

    start = (
        start_latitude,
        start_longitude
    )

     # ---- Distance sanity check (ORS limit ~6000 km) ----
    distance_km = haversine_distance_km(
        coord1=start,
        coord2=destination
    )

    if distance_km > 6000:
        raise ValueError(
            f"Route distance ({distance_km:.0f} km) exceeds "
            "OpenRouteService limit (6000 km). "
            "Check your coordinates."
        )



    # ---- Prepare routing client ----
    client = Client(key=api_key)

    # OpenRouteService expects (longitude, latitude)
    route_coords = [
        (start[1], start[0]),
        (destination[1], destination[0])
    ]

    # ---- Compute route ----
    route = client.directions(
        coordinates=route_coords,
        profile="driving-car",
        format="geojson"
    )

    # ---- Create map ----
    m = folium.Map(
        location=start,
        zoom_start=13
    )

    # ---- Add markers (include distance in destination popup) ----
    folium.Marker(
        location=start,
        popup=f"Start ({start[0]:.6f}, {start[1]:.6f})"
    ).add_to(m)

    folium.Marker(
        location=destination,
        popup=f"Destination — {distance_km:.2f} km from start"
    ).add_to(m)

    # ---- Add route ----
    folium.GeoJson(
        route,
        name="Route"
    ).add_to(m)

    # ---- Save map ----
    m.save(output_html)

    print(f"Map saved to {output_html}")


def haversine_distance_km(coord1, coord2):
    """
    Computes the great-circle distance between two coordinates using
    the Haversine formula.

    Args:
        coord1 (tuple): (latitude, longitude)
        coord2 (tuple): (latitude, longitude)

    Returns:
        float: Distance in kilometers.
    """
    lat1, lon1 = coord1
    lat2, lon2 = coord2

    r = 6371  # Earth radius in kilometers

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1))
        * cos(radians(lat2))
        * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return r * c

def add_full_route_and_save_map(
    m,
    coords,
    api_key,
    output_map="route_map.html"
):
    """
    Computes a route that passes through all given coordinates,
    adds it to the provided Folium map, and saves the map to disk.

    Args:
        m (folium.Map): Existing Folium map instance.
        coords (list[tuple]): List of (latitude, longitude) coordinates.
        api_key (str): OpenRouteService API key.
        output_map (str): Output HTML file name.
    """
    route_geojson = compute_route(
        coords=coords,
        api_key=api_key
    )

    add_route_to_map(
        m=m,
        route_geojson=route_geojson
    )

    m.save(output_map)

    print(f"Map saved to {output_map}")
