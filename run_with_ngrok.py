#!/usr/bin/env python
"""
Run Flask app with ngrok tunnel for remote access

This script starts the Flask app and creates a public ngrok URL
so you can access it from anywhere without opening firewall ports.

Usage:
    python run_with_ngrok.py

Then share the ngrok URL with others to access your app remotely.
"""

import sys
import os

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

def main():
    print("Starting Route Mapping Web Application with ngrok tunnel...\n")
    
    # Check if pyngrok is installed
    try:
        import pyngrok
    except ImportError:
        print("ERROR: pyngrok not installed!")
        print("\nInstall it with:")
        print("   pip install pyngrok")
        print("\nThen run this script again.")
        sys.exit(1)
    
    # Import ngrok token
    try:
        from data.credentials.ngrok_autotoken import ngrok_autotoken
    except ImportError:
        print("ERROR: ngrok_autotoken not found!")
        print("\nCreate file: data/credentials/ngrok_autotoken.py")
        print("With content: ngrok_autotoken='YOUR_TOKEN_HERE'")
        print("\nGet your token from: https://dashboard.ngrok.com/get-started/your-authtoken")
        sys.exit(1)

    # Import static domain (optional but recommended)
    ngrok_static_domain = None
    try:
        from data.credentials.ngrok_autotoken import ngrok_static_domain
    except ImportError:
        pass  # Will use a random URL if not set
    
    # Import Flask app
    from src.core.web_server import app
    
    print("Starting ngrok tunnel...")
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
        
        # Create ngrok tunnel (use static domain if configured)
        if ngrok_static_domain:
            public_url = ngrok.connect(5001, "http", domain=ngrok_static_domain)
            print(f"SUCCESS: ngrok tunnel created with static domain!")
        else:
            public_url = ngrok.connect(5000, "http")
            print(f"SUCCESS: ngrok tunnel created (random URL — add ngrok_static_domain to fix it)!")
        print(f"\nPublic URL: {public_url}")
        print("\nShare this URL with others to access your app remotely!")
        print("\nDefault credentials:")
        print("   Username: admin")
        print("   Password: password123")
        print("\n   Or:")
        print("   Username: user")
        print("   Password: password123")
        print("\nWARNING: This URL is temporary and changes each time you run this script.")
        print("   Press Ctrl+C to stop the server and close the tunnel.\n")
        
        # Keep main thread alive
        flask_thread.join()
        
    except Exception as e:
        print(f"ERROR: {e}")
        print("\nMake sure you have internet connection and pyngrok installed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
