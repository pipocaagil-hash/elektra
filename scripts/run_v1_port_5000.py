#!/usr/bin/env python
"""
Run Flask app v1.0 on port 5000 with ngrok tunnel

This script starts the Flask app with the original features on port 5000
and creates a public ngrok URL for remote access.

The new v2.0 with user feedback system runs on port 5001.

Usage:
    python run_v1_port_5000.py

Then access at: http://localhost:5000 or via ngrok URL
"""

import sys
import os

# Add project root to Python path
# PROJECT_ROOT is the parent of scripts/ folder
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

def main():
    print("=" * 70)
    print("Starting Route Mapping Web Application v1.0 with ngrok")
    print("=" * 70)
    print("\nFeatures in v1.0:")
    print("  ✓ Route mapping")
    print("  ✓ Charging point selection")
    print("  ✓ Address display")
    print("  ✓ Shareable URLs")
    print("  ✓ Error handling")
    print("\nPort: 5000")
    print("URL: http://localhost:5000")
    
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
    print("   Forwarding: ngrok -> http://localhost:5000\n")
    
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
                port=5000,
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
                requests.get('http://localhost:5000', timeout=1)
                break
            except:
                time.sleep(0.5)
        
        # Create ngrok tunnel
        public_url = ngrok.connect(5000, "http")
        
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
