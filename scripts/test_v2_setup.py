#!/usr/bin/env python
"""
Test script to verify v2.0 setup is working correctly.

This script checks:
1. Database initialization
2. Database tables
3. Feedback functions
4. Flask app startup
"""

import sys
import os

# Add project root to Python path (parent of scripts folder)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

def test_database():
    """Test database initialization and tables."""
    print("\n" + "=" * 70)
    print("Testing Database Setup")
    print("=" * 70)
    
    from src.utils.db_helpers import get_db_path, init_db
    import sqlite3
    
    # Initialize database
    print("\n1. Initializing database...")
    init_db()
    print("   ✓ Database initialized")
    
    # Check database file
    db_path = get_db_path()
    if os.path.exists(db_path):
        size = os.path.getsize(db_path)
        print(f"   ✓ Database file exists: {db_path} ({size} bytes)")
    else:
        print(f"   ✗ Database file not found: {db_path}")
        return False
    
    # Check tables
    print("\n2. Checking database tables...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    if tables:
        print(f"   ✓ Found {len(tables)} tables:")
        for table in tables:
            print(f"     - {table[0]}")
    else:
        print("   ✗ No tables found")
        conn.close()
        return False
    
    # Check table structure
    print("\n3. Checking table structure...")
    
    cursor.execute("PRAGMA table_info(points)")
    points_cols = cursor.fetchall()
    print(f"   ✓ points table has {len(points_cols)} columns:")
    for col in points_cols:
        print(f"     - {col[1]} ({col[2]})")
    
    cursor.execute("PRAGMA table_info(point_feedback)")
    feedback_cols = cursor.fetchall()
    print(f"   ✓ point_feedback table has {len(feedback_cols)} columns:")
    for col in feedback_cols:
        print(f"     - {col[1]} ({col[2]})")
    
    conn.close()
    return True


def test_feedback_functions():
    """Test feedback database functions."""
    print("\n" + "=" * 70)
    print("Testing Feedback Functions")
    print("=" * 70)
    
    from src.utils.db_helpers import insert_feedback, get_point_feedback_stats, validate_problem_type
    
    print("\n1. Testing validate_problem_type()...")
    valid_types = ['not_working', 'incompatible_connector', 'no_power', 'inaccessible', 'occupied_by_ice', 'damaged_equipment']
    for ptype in valid_types:
        if validate_problem_type(ptype):
            print(f"   ✓ {ptype}")
        else:
            print(f"   ✗ {ptype}")
            return False
    
    print("\n2. Testing insert_feedback()...")
    try:
        insert_feedback(1, 'test_user', 'working', None)
        print("   ✓ Inserted 'working' feedback")
        
        insert_feedback(1, 'test_user', 'problem', 'not_working')
        print("   ✓ Inserted 'problem' feedback")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    print("\n3. Testing get_point_feedback_stats()...")
    try:
        stats = get_point_feedback_stats(1)
        print(f"   ✓ Point 1 stats: {stats}")
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False
    
    return True


def test_flask_app():
    """Test Flask app initialization."""
    print("\n" + "=" * 70)
    print("Testing Flask App")
    print("=" * 70)
    
    print("\n1. Importing Flask app...")
    try:
        from src.core.web_server import app
        print("   ✓ Flask app imported successfully")
    except Exception as e:
        print(f"   ✗ Error importing Flask app: {e}")
        return False
    
    print("\n2. Checking Flask routes...")
    routes = []
    for rule in app.url_map.iter_rules():
        if 'feedback' in rule.rule or 'submit' in rule.rule:
            routes.append(rule.rule)
    
    if '/app/submit-feedback' in routes:
        print("   ✓ /app/submit-feedback endpoint found")
    else:
        print("   ✗ /app/submit-feedback endpoint NOT found")
        print(f"   Available routes: {routes}")
        return False
    
    return True


def main():
    print("\n" + "=" * 70)
    print("v2.0 Setup Verification")
    print("=" * 70)
    
    all_passed = True
    
    # Test database
    if not test_database():
        all_passed = False
    
    # Test feedback functions
    if not test_feedback_functions():
        all_passed = False
    
    # Test Flask app
    if not test_flask_app():
        all_passed = False
    
    # Summary
    print("\n" + "=" * 70)
    if all_passed:
        print("✓ All tests passed! v2.0 is ready to run.")
        print("\nRun with: python run_v2_port_5001.py")
    else:
        print("✗ Some tests failed. Please check the errors above.")
    print("=" * 70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
