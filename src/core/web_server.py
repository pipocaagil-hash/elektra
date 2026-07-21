"""
Flask Web Server with Authentication

This module provides a web server for the route mapping application
with login functionality and session management.
"""


from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from functools import wraps
import os
import json
import pandas as pd
import folium
from openrouteservice import Client, directions

from src.auth.credential_store import authenticate_user, ensure_credentials_exist
from src.utils.calc_functions import (
    read_coordinates, create_map, add_markers_with_distances,
    add_full_route_and_save_map, plot_route_from_csv
)
from src.utils.csv_helpers import find_start_location, display_destinations_menu, get_destination_by_index, get_destinations
from src.core.api import api as api_blueprint



# Get the absolute path to the src directory
SRC_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(SRC_DIR, 'templates')

app = Flask(__name__, template_folder=TEMPLATES_DIR)
app.secret_key = os.urandom(24)  # Secure secret key for sessions

# Register REST API blueprint
from flask_cors import CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})
app.register_blueprint(api_blueprint)

# Disable cache templates
app.jinja_env.auto_reload = True
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Import API key
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from data.credentials.api_tokens import openroutesource_apikey
API_KEY = openroutesource_apikey

# Ensure credentials exist on startup
ensure_credentials_exist("password123")

# Initialize database on startup
from src.utils.db_helpers import init_db
init_db()


@app.after_request
def add_ngrok_skip_header(response):
    """Add header to bypass ngrok browser warning page."""
    response.headers['ngrok-skip-browser-warning'] = 'true'
    return response


@app.route('/sw-ngrok.js')
def service_worker():
    """Serve Service Worker for ngrok browser warning bypass."""
    sw_path = os.path.join(TEMPLATES_DIR, 'sw-ngrok.js')
    return send_file(sw_path, mimetype='application/javascript')


def login_required(f):
    """Decorator to require authentication for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            flash('Please log in to access this page.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Root route - redirects to login if not authenticated, or to main app."""
    if 'user' in session:
        return redirect(url_for('main_app'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login route - serves login form and handles authentication."""
    # Check if user is already logged in
    if 'user' in session:
        return redirect(url_for('main_app'))
    
    if request.method == 'GET':
        # Check for logout message
        logout_message = session.pop('logout_message', None)
        success_message = None
        if logout_message:
            success_message = logout_message
        
        # Get flash messages for display
        return render_template('login.html', error=None, success=success_message)
    
    # POST request - handle login
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    
    if not username or not password:
        return render_template('login.html', 
                             error='Please enter both username and password',
                             success=None,
                             clear_password=True)
    
    user = authenticate_user(username, password)
    
    if user is None:
        # Generic error message - don't reveal which field is wrong
        return render_template('login.html', 
                             error='Invalid username or password',
                             success=None,
                             clear_password=True)
    
    # Authentication successful - create session
    session['user'] = {
        'username': user['username'],
        'role': user['role']
    }
    
    # Store success message in session to display after redirect
    session['login_success'] = True
    session['success_message'] = f'Welcome, {user["username"]}!'
    
    return redirect(url_for('main_app'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register route - serves registration form and handles new user creation."""
    # Check if user is already logged in
    if 'user' in session:
        return redirect(url_for('main_app'))
    
    if request.method == 'GET':
        return render_template('register.html', error=None, success=None)
    
    # POST request - handle registration
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    confirm_password = request.form.get('confirm_password', '')
    
    # Validation
    if not username or not password or not confirm_password:
        return render_template('register.html', 
                             error='All fields are required',
                             success=None,
                             username=username)
    
    if len(username) < 3:
        return render_template('register.html', 
                             error='Username must be at least 3 characters',
                             success=None,
                             username=username)
    
    if len(password) < 6:
        return render_template('register.html', 
                             error='Password must be at least 6 characters',
                             success=None,
                             username=username)
    
    if password != confirm_password:
        return render_template('register.html', 
                             error='Passwords do not match',
                             success=None,
                             username=username)
    
    # Check if user already exists
    import json
    import os
    
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    users_file = os.path.join(PROJECT_ROOT, 'data', 'credentials', 'users.json')
    
    try:
        with open(users_file, 'r') as f:
            users = json.load(f)
    except:
        users = []
    
    # Check if username already exists
    for user in users:
        if user['username'] == username:
            return render_template('register.html', 
                                 error='Username already exists',
                                 success=None,
                                 username=username)
    
    # Hash password and create new user
    import bcrypt
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    new_user = {
        'username': username,
        'password_hash': password_hash,
        'role': 'user',
        'active': True
    }
    
    # Add new user to list and save
    users.append(new_user)
    
    try:
        with open(users_file, 'w') as f:
            json.dump(users, f, indent=2)
        
        # Redirect to login with success message
        flash(f'Account created successfully! Please log in with your credentials.', 'success')
        return redirect(url_for('login'))
    except Exception as e:
        return render_template('register.html', 
                             error=f'Error creating account: {str(e)}',
                             success=None,
                             username=username)


@app.route('/logout')
def logout():
    """Logout route - clears session and redirects to login."""
    session.clear()
    # Use session to store logout message so it only appears on login page
    session['logout_message'] = 'Você foi desconectado com sucesso.'
    return redirect(url_for('login'))


@app.route('/app')
@login_required
def main_app():
    """Main application route - protected by authentication."""
    # Check for success message from login
    success_message = session.pop('login_success', None)
    if success_message:
        flash(session.pop('success_message', 'Welcome!'))
    
    return render_template('main_app.html', user=session['user'])


@app.route('/app/map')
@login_required
def map_view():
    """Map view with start location marked and destination selection."""
    try:
        # Get project root and build path to data folder
        PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        csv_path = os.path.join(PROJECT_ROOT, "data", "coordinate_bases", "mock_coords_berlin.csv")
        
        # Read all locations for both departure and arrival
        df = pd.read_csv(csv_path)
        
        # Etapa 1: Verificar se há dados no CSV
        if df.empty:
            flash('Nenhum ponto de carregamento disponível no momento.', 'error')
            return redirect(url_for('main_app'))
        
        # Get all unique locations (both start_location and destination)
        all_locations = []
        seen = set()
        for idx, row in df.iterrows():
            location_name = row.get('location_name', f"Localização {idx}")
            if location_name not in seen:
                all_locations.append({
                    'index': idx,
                    'name': location_name,
                    'lat': row['latitude'],
                    'lng': row['longitude'],
                    'location_type': row.get('location_type', 'N/D'),
                    'connector_type': row.get('connector_type', 'N/D'),
                    'potency': row.get('potency', 'N/D'),
                    'availability': row.get('availability', 'Desconhecido'),
                    'address': row.get('address', 'Endereço não disponível')
                })
                seen.add(location_name)
        
        # Etapa 1: Verificar se há localizações únicas
        if not all_locations:
            flash('Nenhum ponto de carregamento disponível no momento.', 'error')
            return redirect(url_for('main_app'))
        
        # Etapa 3: Processar parâmetros de URL (origem e destino)
        origin_lat = request.args.get('origin_lat', type=float)
        origin_lng = request.args.get('origin_lng', type=float)
        destination_index = request.args.get('destination_index', type=int)
        
        pre_selected_origin = None
        pre_selected_destination = None
        
        if origin_lat is not None and origin_lng is not None:
            pre_selected_origin = {
                'lat': origin_lat,
                'lng': origin_lng,
                'name': request.args.get('origin_name', f'Ponto ({origin_lat:.4f}, {origin_lng:.4f})')
            }
        
        if destination_index is not None:
            dest = next((loc for loc in all_locations if loc['index'] == destination_index), None)
            if dest:
                pre_selected_destination = dest['index']
        
        return render_template('map_view.html',
                             all_locations=all_locations,
                             user=session['user'],
                             pre_selected_origin=pre_selected_origin,
                             pre_selected_destination=pre_selected_destination)
    
    except FileNotFoundError:
        flash('Arquivo de dados não encontrado.', 'error')
        return redirect(url_for('main_app'))
    except pd.errors.EmptyDataError:
        flash('Arquivo de dados está vazio.', 'error')
        return redirect(url_for('main_app'))
    except Exception as e:
        flash(f'Erro ao carregar mapa: {str(e)}', 'error')
        return redirect(url_for('main_app'))


@app.route('/app/share-route', methods=['POST'])
@login_required
def share_route():
    """Generate shareable URL with origin and destination."""
    try:
        data = request.get_json()
        origin_lat = data.get('origin_lat')
        origin_lng = data.get('origin_lng')
        origin_name = data.get('origin_name', '')
        destination_index = data.get('destination_index')
        
        if origin_lat is None or origin_lng is None or destination_index is None:
            return {'success': False, 'error': 'Dados incompletos'}, 400
        
        # Converter para tipos corretos
        origin_lat = float(origin_lat)
        origin_lng = float(origin_lng)
        destination_index = int(destination_index)
        
        # Gerar URL compartilhável
        share_url = url_for('map_view', 
                           origin_lat=origin_lat,
                           origin_lng=origin_lng,
                           origin_name=origin_name,
                           destination_index=destination_index,
                           _external=True)
        
        return {
            'success': True,
            'share_url': share_url,
            'short_message': f'Rota de {origin_name} para destino'
        }
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'success': False, 'error': str(e)}, 500


@app.route('/app/destinations')
@login_required
def get_destinations_api():
    """Return list of destinations as JSON."""
    try:
        PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        csv_path = os.path.join(PROJECT_ROOT, "data", "coordinate_bases", "mock_coords_berlin.csv")
        destinations_df = get_destinations(csv_path)
        
        destinations = []
        for idx, row in destinations_df.iterrows():
            location_name = row.get('location_name', f"Localização {idx}")
            destinations.append({
                'index': idx,
                'name': location_name,
                'lat': row['latitude'],
                'lng': row['longitude']
            })
        
        return {'success': True, 'destinations': destinations}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}


@app.route('/app/calculate-route', methods=['POST'])
@login_required
def calculate_route():
    """Calculate route from selected start to selected destination."""
    try:
        data = request.get_json()
        destination_index = int(data.get('destination_index', 0))
        
        # Get start location from clicked coordinates or fallback to index
        start_lat = data.get('start_lat')
        start_lng = data.get('start_lng')
        start_name = data.get('start_name', 'Ponto de Partida')
        
        # If coordinates not provided, use index (backward compatibility)
        if start_lat is None or start_lng is None:
            start_index = int(data.get('start_index', 0))
            PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            csv_path = os.path.join(PROJECT_ROOT, "data", "coordinate_bases", "mock_coords_berlin.csv")
            df = pd.read_csv(csv_path)
            
            all_locations = []
            seen = set()
            for idx, row in df.iterrows():
                location_name = row.get('location_name', f"Localização {idx}")
                if location_name not in seen:
                    all_locations.append({
                        'index': idx,
                        'name': location_name,
                        'lat': row['latitude'],
                        'lng': row['longitude'],
                        'location_type': row.get('location_type', 'N/D'),
                        'connector_type': row.get('connector_type', 'N/D'),
                        'potency': row.get('potency', 'N/D'),
                        'availability': row.get('availability', 'Desconhecido'),
                        'address': row.get('address', 'Endereço não disponível')
                    })
                    seen.add(location_name)
            
            if start_index >= len(all_locations):
                return {'success': False, 'error': 'Invalid start location'}
            
            start_location = all_locations[start_index]
            start_lat = start_location['lat']
            start_lng = start_location['lng']
            start_name = start_location['name']
        else:
            start_lat = float(start_lat)
            start_lng = float(start_lng)
        
        # Get destination
        PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        csv_path = os.path.join(PROJECT_ROOT, "data", "coordinate_bases", "mock_coords_berlin.csv")
        df = pd.read_csv(csv_path)
        
        all_locations = []
        seen = set()
        for idx, row in df.iterrows():
            location_name = row.get('location_name', f"Localização {idx}")
            if location_name not in seen:
                all_locations.append({
                    'index': idx,
                    'name': location_name,
                    'lat': row['latitude'],
                    'lng': row['longitude'],
                    'location_type': row.get('location_type', 'N/D'),
                    'connector_type': row.get('connector_type', 'N/D'),
                    'potency': row.get('potency', 'N/D'),
                    'availability': row.get('availability', 'Desconhecido'),
                    'address': row.get('address', 'Endereço não disponível')
                })
                seen.add(location_name)
        
        # Find destination by index
        dest_location = next((loc for loc in all_locations if loc['index'] == destination_index), None)
        
        if dest_location is None:
            return {'success': False, 'error': 'Invalid destination'}
        
        dest_lat = dest_location['lat']
        dest_lng = dest_location['lng']
        dest_name = dest_location['name']
        
        # Calculate route using OpenRouteService
        client = Client(key=API_KEY)
        route_coords = [
            (start_lng, start_lat),
            (dest_lng, dest_lat)
        ]
        
        route = client.directions(
            coordinates=route_coords,
            profile='driving-car',
            format='geojson'
        )
        
        # Return route as GeoJSON
        route_geojson = None
        if route and 'features' in route and len(route['features']) > 0:
            route_geojson = route
        
        return {
            'success': True,
            'route_geojson': json.dumps(route_geojson) if route_geojson else None,
            'destination_name': dest_name,
            'start_name': start_name
        }
    
    except Exception as e:
        return {'success': False, 'error': str(e)}


@app.route('/app/submit-feedback', methods=['POST'])
@login_required
def submit_feedback():
    """Submit feedback about a charging point (working or problem report)."""
    try:
        data = request.get_json()
        point_id = data.get('point_id')
        point_name = data.get('point_name')
        feedback_type = data.get('feedback_type')
        problem_type = data.get('problem_type')
        
        # Validate required fields
        if point_id is None or not feedback_type:
            return {'success': False, 'error': 'Dados incompletos'}, 400
        
        # Convert point_id to int
        try:
            point_id = int(point_id)
        except (ValueError, TypeError):
            return {'success': False, 'error': 'point_id deve ser um número'}, 400
        
        # Validate feedback_type
        if feedback_type not in ['working', 'problem']:
            return {'success': False, 'error': 'Tipo de feedback inválido'}, 400
        
        # Validate problem_type if feedback_type is 'problem'
        if feedback_type == 'problem':
            if not problem_type:
                return {'success': False, 'error': 'Tipo de problema obrigatório'}, 400
            
            from src.utils.db_helpers import validate_problem_type
            if not validate_problem_type(problem_type):
                return {'success': False, 'error': 'Tipo de problema inválido'}, 400
        else:
            # For 'working' feedback, problem_type should be None
            problem_type = None
        
        # Insert feedback into database
        from src.utils.db_helpers import insert_feedback
        username = session['user']['username']
        
        insert_feedback(point_id, username, feedback_type, problem_type)
        
        return {
            'success': True,
            'message': f'Feedback registrado para {point_name}',
            'feedback_type': feedback_type,
            'problem_type': problem_type
        }
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'success': False, 'error': str(e)}, 500


@app.route('/app/case1')
@login_required
def route_case1():
    """Route mapping case 1 - all markers route."""
    try:
        PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        coordinate_base_folder = os.path.join(PROJECT_ROOT, "data", "coordinate_bases")
        csv_path = os.path.join(coordinate_base_folder, "mock_coords_berlin.csv")
        
        coords = read_coordinates(csv_path)
        if not coords:
            flash('No coordinates found in CSV.')
            return redirect(url_for('main_app'))
        
        map_center = coords[0]
        m = create_map(center=map_center)
        add_markers_with_distances(m, coords)
        
        output_map = os.path.join(SRC_DIR, "output", "route_map.html")
        add_full_route_and_save_map(
            m=m,
            coords=coords,
            api_key=API_KEY,
            output_map=output_map
        )
        
        return send_file(output_map)
    
    except Exception as e:
        flash(f'Error generating route: {str(e)}')
        return redirect(url_for('main_app'))


@app.route('/app/case2', methods=['GET', 'POST'])
@login_required
def route_case2():
    """Route mapping case 2 - point to point route."""
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    coordinate_base_folder = os.path.join(PROJECT_ROOT, "data", "coordinate_bases")
    csv_path = os.path.join(coordinate_base_folder, "mock_coords_berlin.csv")
    
    if request.method == 'GET':
        # Display destinations for selection
        try:
            destinations_df = get_destinations(csv_path)
            destinations = []
            for idx, row in destinations_df.iterrows():
                location_name = row.get('location_name', f"Localização {idx}")
                destinations.append({'index': idx, 'name': location_name})
            
            # Get start location
            start_location = find_start_location(csv_path)
            start_name = start_location[2] if start_location else "Start"
            
            return render_template('case2.html', 
                                 destinations=destinations,
                                 start_name=start_name,
                                 user=session['user'])
        except Exception as e:
            flash(f'Error loading destinations: {str(e)}')
            return redirect(url_for('main_app'))
    
    # POST - process destination selection
    try:
        destination_index = int(request.form.get('destination_index', 0))
        
        start_location = find_start_location(csv_path)
        if start_location is None:
            flash('No start location found in CSV.')
            return redirect(url_for('route_case2'))
        
        start_latitude, start_longitude, start_name = start_location
        
        dest_lat, dest_lng, dest_name, original_csv_index = get_destination_by_index(csv_path, destination_index)
        
        output_html = os.path.join(SRC_DIR, "output", "A_B_route_map.html")
        plot_route_from_csv(
            csv_path=csv_path,
            start_latitude=start_latitude,
            start_longitude=start_longitude,
            destination_index=original_csv_index,
            api_key=API_KEY,
            output_html=output_html
        )
        
        return send_file(output_html)
    
    except Exception as e:
        flash(f'Error generating route: {str(e)}')
        return redirect(url_for('route_case2'))


@app.route('/output/')
@login_required
def serve_output_file(filename):
    """Serve generated map files."""
    output_path = os.path.join(SRC_DIR, "output", filename)
    if os.path.exists(output_path):
        return send_file(output_path)
    else:
        flash('File not found.')
        return redirect(url_for('main_app'))


if __name__ == '__main__':
    # Get certificate paths
    import os
    cert_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'certificates')
    cert_file = os.path.join(cert_dir, 'cert.pem')
    key_file = os.path.join(cert_dir, 'key.pem')
    
    # Check if certificates exist
    if os.path.exists(cert_file) and os.path.exists(key_file):
        # Run with HTTPS
        print("🔐 Iniciando servidor com HTTPS...")
        print(f"   URL: https://localhost:5000")
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000,
            ssl_context=(cert_file, key_file)
        )
    else:
        # Run with HTTP
        print("⚠️  Certificados não encontrados. Iniciando com HTTP...")
        print(f"   URL: http://localhost:5000")
        print("   Para usar HTTPS, execute: python generate_cert.py")
        app.run(debug=True, host='0.0.0.0', port=5000)