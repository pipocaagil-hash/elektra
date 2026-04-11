"""
Database helpers for user feedback system.

Manages SQLite database for storing charging point feedback
(working indicators and problem reports).
"""

import sqlite3
import os
from datetime import datetime


def get_db_path():
    """Get path to SQLite database."""
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(PROJECT_ROOT, 'data', 'database', 'app.db')


def init_db():
    """Initialize database with required tables."""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create points table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            location_name TEXT NOT NULL,
            location_type TEXT,
            connector_type TEXT,
            potency TEXT,
            availability TEXT,
            address TEXT,
            working_count INTEGER DEFAULT 0,
            problem_count INTEGER DEFAULT 0,
            last_feedback DATETIME,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create feedback table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS point_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            point_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            feedback_type TEXT NOT NULL,
            problem_type TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (point_id) REFERENCES points(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully")
    
    # Sync points from CSV
    sync_points_from_csv()


def insert_feedback(point_id, username, feedback_type, problem_type=None):
    """Insert feedback into database and update counters."""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Validate inputs
        if not isinstance(point_id, int):
            raise ValueError(f"point_id must be int, got {type(point_id)}")
        if not isinstance(username, str):
            raise ValueError(f"username must be str, got {type(username)}")
        if feedback_type not in ['working', 'problem']:
            raise ValueError(f"feedback_type must be 'working' or 'problem', got {feedback_type}")
        
        # Insert feedback
        cursor.execute('''
            INSERT INTO point_feedback (point_id, username, feedback_type, problem_type)
            VALUES (?, ?, ?, ?)
        ''', (point_id, username, feedback_type, problem_type))
        
        # Update point counters
        if feedback_type == 'working':
            cursor.execute('''
                UPDATE points SET working_count = working_count + 1, last_feedback = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (point_id,))
        elif feedback_type == 'problem':
            cursor.execute('''
                UPDATE points SET problem_count = problem_count + 1, last_feedback = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (point_id,))
        
        conn.commit()
        print(f"[DB] Feedback inserted: point_id={point_id}, type={feedback_type}, user={username}")
        return True
    
    except Exception as e:
        conn.rollback()
        print(f"[DB] Error inserting feedback: {str(e)}")
        raise
    
    finally:
        conn.close()


def get_point_feedback_stats(point_id):
    """Get feedback statistics for a point."""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT working_count, problem_count FROM points WHERE id = ?
        ''', (point_id,))
        
        result = cursor.fetchone()
        
        if result:
            return {'working': result[0], 'problems': result[1]}
        return {'working': 0, 'problems': 0}
    
    finally:
        conn.close()


def get_point_feedback_history(point_id, limit=10):
    """Get feedback history for a point."""
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT username, feedback_type, problem_type, timestamp
            FROM point_feedback
            WHERE point_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (point_id, limit))
        
        results = cursor.fetchall()
        
        history = []
        for row in results:
            history.append({
                'username': row[0],
                'feedback_type': row[1],
                'problem_type': row[2],
                'timestamp': row[3]
            })
        
        return history
    
    finally:
        conn.close()


def validate_problem_type(problem_type):
    """Validate problem type against allowed values."""
    ALLOWED_PROBLEM_TYPES = [
        'not_working',
        'incompatible_connector',
        'no_power',
        'inaccessible',
        'occupied_by_ice',
        'damaged_equipment'
    ]
    return problem_type in ALLOWED_PROBLEM_TYPES


def sync_points_from_csv():
    """Sync charging points from CSV file to database."""
    try:
        import pandas as pd
        
        # Get CSV path
        PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        csv_path = os.path.join(PROJECT_ROOT, 'data', 'coordinate_bases', 'mock_coords_berlin.csv')
        
        if not os.path.exists(csv_path):
            print(f"[DB] CSV file not found: {csv_path}")
            return
        
        # Read CSV
        df = pd.read_csv(csv_path)
        
        # Get database connection
        db_path = get_db_path()
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if points already exist
        cursor.execute('SELECT COUNT(*) FROM points')
        count = cursor.fetchone()[0]
        
        if count > 0:
            print(f"[DB] Points table already populated with {count} points")
            conn.close()
            return
        
        # Insert points from CSV
        inserted = 0
        for idx, row in df.iterrows():
            try:
                cursor.execute('''
                    INSERT INTO points (
                        latitude, longitude, location_name, location_type,
                        connector_type, potency, availability, address
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    float(row['latitude']),
                    float(row['longitude']),
                    str(row.get('location_name', f'Point {idx}')),
                    str(row.get('location_type', 'N/D')),
                    str(row.get('connector_type', 'N/D')),
                    str(row.get('potency', 'N/D')),
                    str(row.get('availability', 'Desconhecido')),
                    str(row.get('address', 'Endereço não disponível'))
                ))
                inserted += 1
            except Exception as e:
                print(f"[DB] Error inserting point {idx}: {e}")
                continue
        
        conn.commit()
        conn.close()
        print(f"[DB] Synced {inserted} points from CSV to database")
    
    except Exception as e:
        print(f"[DB] Error syncing points from CSV: {e}")
