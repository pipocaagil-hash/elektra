"""
Helper functions for reading and searching CSV coordinate files.
"""

import pandas as pd


def find_start_location(csv_path):
    """
    Finds the start location in a CSV file by looking for location_type='start_location'.
    
    Args:
        csv_path (str): Path to the CSV file with coordinates.
    
    Returns:
        tuple: (latitude, longitude, location_name) if found, None if not found.
    
    Raises:
        ValueError: If the CSV doesn't have required columns.
    """
    df = pd.read_csv(csv_path)
    
    # Check if required columns exist
    if 'latitude' not in df.columns or 'longitude' not in df.columns:
        raise ValueError("CSV must contain 'latitude' and 'longitude' columns.")
    
    if 'location_type' not in df.columns:
        raise ValueError("CSV must contain 'location_type' column.")
    
    # Search for start_location
    mask = df['location_type'].str.lower() == 'start_location'
    matches = df[mask]
    
    if matches.empty:
        return None
    
    # Return the first match
    first_match = matches.iloc[0]
    location_name = first_match.get('location_name', 'Start Location')
    return (first_match['latitude'], first_match['longitude'], location_name)


def get_destinations(csv_path):
    """
    Gets all destinations from the CSV file (location_type='destination').
    
    Args:
        csv_path (str): Path to the CSV file with coordinates.
    
    Returns:
        pandas.DataFrame: DataFrame with only destination rows.
    """
    df = pd.read_csv(csv_path)
    
    if 'location_type' not in df.columns:
        raise ValueError("CSV must contain 'location_type' column.")
    
    # Filter for destinations only
    destinations = df[df['location_type'].str.lower() == 'destination'].copy()
    destinations.reset_index(drop=True, inplace=True)
    
    return destinations


def display_destinations_menu(csv_path):
    """
    Displays a numbered list of destination locations from the CSV file.
    
    Args:
        csv_path (str): Path to the CSV file with coordinates.
    
    Returns:
        pandas.DataFrame: DataFrame with destination data.
    """
    destinations = get_destinations(csv_path)
    
    if destinations.empty:
        raise ValueError("No destinations found in CSV.")
    
    print("\nAvailable destinations:")
    print("-" * 50)
    for idx, row in destinations.iterrows():
        location_name = row.get('location_name', f"Location {idx}")
        print(f"{idx + 1}: {location_name}")
    print("-" * 50)
    
    return destinations


def get_destination_by_index(csv_path, index):
    """
    Gets coordinates for a destination by its index in the destinations list.
    
    Args:
        csv_path (str): Path to the CSV file with coordinates.
        index (int): Index of the destination (from the destinations list, not the full CSV).
    
    Returns:
        tuple: (latitude, longitude, location_name, original_csv_index)
    
    Raises:
        IndexError: If index is out of range.
    """
    destinations = get_destinations(csv_path)
    
    if index not in destinations.index:
        raise IndexError(f"Index {index} is out of range. Valid range: 0-{len(destinations)-1}")
    
    row = destinations.loc[index]
    location_name = row.get('location_name', f"Destination {index}")
    
    # Get the original CSV index for this destination
    df = pd.read_csv(csv_path)
    original_index = df[(df['latitude'] == row['latitude']) & 
                        (df['longitude'] == row['longitude'])].index[0]
    
    return (row['latitude'], row['longitude'], location_name, original_index)
