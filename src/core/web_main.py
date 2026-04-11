"""
Web Launcher for Route Mapping Application

This module provides a web-based interface for the route mapping application.
Launch this file to start the Flask web server with authentication.

Usage:
    python src/core/web_main.py

Then open http://localhost:5000 in your browser.
"""

import sys
import os

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, PROJECT_ROOT)

# Import and launch web server
from src.core.web_server import app

if __name__ == "__main__":
    import socket
    
    # Get local IP address
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except:
        local_ip = "localhost"
    
    print("Starting Route Mapping Web Application...")
    print("\nDefault credentials:")
    print("  Username: admin | Password: password123")
    print("  Username: user  | Password: password123")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Run with HTTP (better for network access)
    print("Starting server with HTTP...")
    print(f"   Local:  http://localhost:5000")
    print(f"   Remote: http://{local_ip}:5000")
    print("\nWARNING: Make sure port 5000 is open in Windows Firewall!")
    print("   If you can't connect, add an exception in Windows Firewall.\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)