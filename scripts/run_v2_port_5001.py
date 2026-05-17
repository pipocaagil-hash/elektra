#!/usr/bin/env python
"""
Run Flask app v2.0 with user feedback system on port 5001 with ngrok tunnel

This script starts the Flask app with the new user feedback features
(working indicator and problem reporting) on port 5001 and creates a 
public ngrok URL for remote access.

The original v1.0 runs on port 5000.

Usage:
    python run_v2_port_5001.py

Then access at: http://localhost:5001 or via ngrok URL
"""

import sys
import os

# Add project root to Python path
# PROJECT_ROOT is the parent of scripts/ folder
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

def main():
    print("=" * 70)
    print("Starting Route Mapping Web Application v2.0 with ngrok")
    print("=" * 70)
    print("\nFeatures in v2.0:")
    print("  ✓ User Feedback System")
    print("  ✓ 'Está Funcionando' indicator button")
    print("  ✓ 'Reportar Problema' with 6 problem types")
    print("  ✓ SQLite database for feedback storage")
    print("\nPort: 5001")
    print("URL: http://localhost:5001")
    
    # Check if pyngrok is installed
    try:
        import pyngrok
    except ImportError:
        print("\nERROR: pyngrok not installed!")
        print("Install it with: pip install pyngrok")
        sys.exit(1)
    
    # Import ngrok token
    try:
        from data.credentials.ngrok_autotoken import ngrok_autotoken
    except ImportError:
        print("\nERROR: ngrok_autotoken not found!")
        print("Create file: data/credentials/ngrok_autotoken.py")
        print("With content: ngrok_autotoken='YOUR_TOKEN_HERE'")
        print("Get your token from: https://dashboard.ngrok.com/get-started/your-authtoken")
        sys.exit(1)
    
    # Import Flask app
    from src.core.web_server import app
    
    print("\nStarting ngrok tunnel...")
    print("   Forwarding: ngrok -> http://localhost:5001\n")
    
    try:
        from pyngrok import ngrok
        
        # Set ngrok authtoken
        ngrok.set_auth_token(ngrok_autotoken)
        
        # Start Flask app in background thread
        import threading
        flask_thread = threading.Thread(
            target=lambda: app.run(
                debug=False,
                host='0.0.0.0',
                port=5001,
                use_reloader=False
            ),
            daemon=True
        )
        flask_thread.start()
        
        # Wait for Flask to be ready
        import time
        import requests
        max_wait = 10
        for i in range(max_wait):
            try:
                requests.get('http://localhost:5001', timeout=1)
                break
            except:
                time.sleep(0.5)
        
        # Create ngrok tunnel
        public_url = ngrok.connect(5001, "http")
        
        print("SUCCESS: ngrok tunnel created!")
        print(f"\nPublic URL: {public_url}")
        print("\nDefault credentials:")
        print("  Username: admin")
        print("  Password: password123")
        print("\n  Or:")
        print("  Username: user")
        print("  Password: password123")
        print("\nPress Ctrl+C to stop the server and close the tunnel.\n")
        print("=" * 70 + "\n")
        
        # Keep main thread alive
        flask_thread.join()
        
    except Exception as e:
        print(f"ERROR: {e}")
        print("\nMake sure you have internet connection and pyngrok installed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
