# Scripts

This folder contains launcher scripts and utilities for running different versions of the application.

## Launchers

### v1.0 - Original Features (Port 5000)

```bash
python scripts/run_v1_port_5000.py
```

**Features:**
- Route mapping
- Charging point selection
- Address display
- Shareable URLs
- Error handling

**Access:**
- Local: http://localhost:5000
- Remote: ngrok URL (displayed in console)

### v2.0 - With User Feedback System (Port 5001)

```bash
python scripts/run_v2_port_5001.py
```

**Features (v1.0 + new):**
- User feedback system
- "Está Funcionando" button (green)
- "Reportar Problema" button (red) with 6 problem types
- SQLite database for feedback storage
- Feedback counters per charging point

**Access:**
- Local: http://localhost:5001
- Remote: ngrok URL (displayed in console)

## Running Both Simultaneously

**Terminal 1:**
```bash
python scripts/run_v1_port_5000.py
```

**Terminal 2:**
```bash
python scripts/run_v2_port_5001.py
```

Each version will have its own ngrok URL for remote access.

## Testing & Verification

### v2.0 Setup Verification

Verify that all v2.0 components are working correctly:

```bash
python scripts/test_v2_setup.py
```

This script checks:
- Database initialization
- Table structure
- Feedback functions
- Flask app and endpoints

**Expected output:**
```
✓ All tests passed! v2.0 is ready to run.
```

## Default Credentials

Both versions use the same credentials:

- Username: `admin`, Password: `password123`
- Username: `user`, Password: `password123`

## Troubleshooting

### Port already in use

If a port is already in use:
- v1.0 uses port 5000
- v2.0 uses port 5001

Kill the process using the port or modify the script.

### ngrok not working

Make sure you have:
1. `pyngrok` installed: `pip install pyngrok`
2. ngrok token configured in `data/credentials/ngrok_autotoken.py`

### Database issues

For v2.0, if you encounter database issues:

```bash
# Clear database and recreate
rm data/database/app.db
python scripts/run_v2_port_5001.py
```

## Notes

- All scripts use ngrok for remote access (no firewall configuration needed)
- Database is created automatically on first run
- Logs are displayed in the console
- Press Ctrl+C to stop the server
