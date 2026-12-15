"""
Smart Irrigation System - Web Dashboard Module
==============================================

Flask-based web application providing a real-time dashboard for monitoring
and visualizing the smart irrigation system's operation.

Features:
    - Real-time sensor data display
    - AI prediction visualization
    - Decision status with explanations
    - RESTful API endpoints for data access
    - Dark-themed responsive UI

Endpoints:
    GET /           - Main dashboard page
    GET /api/data   - Current sensor and prediction data (JSON)
    GET /api/config - System configuration values (JSON)

Example:
    Run the web server:
    
        $ python app.py
        
    Then open http://localhost:5000 in your browser.

Author: Your Name
License: MIT
"""

import csv
import io
import logging
from flask import Flask, render_template, jsonify
from flask import Response
import joblib
import main
import config
from collections import deque
from datetime import datetime
import threading
import time

app = Flask(__name__)
logger = logging.getLogger(__name__)

# Global variable to store latest data for API responses
latest_data = {
    'timestamp': '',
    'updated_at': '',
    'state': 'LOADING',
    'soil_moisture': 0,
    'temperature': 0,
    'humidity': 0,
    'rainfall': 0,
    'rain_prob': 0,
    'ai_prediction': 0,
    'decision': 'LOADING',
    'final_duration': 0,
    'reason': 'System starting...',
    'location': f"{config.CITY}, {config.COUNTRY_CODE}"
}
history = deque(maxlen=60)
data_lock = threading.Lock()

# Load ML model at startup
try:
    model = joblib.load('irrigation_model.pkl')
except FileNotFoundError:
    model = None

if model is None:
    latest_data['state'] = 'MODEL_MISSING'
    latest_data['reason'] = "Model not found. Run 'python train_model.py' first."


def update_data():
    """Background thread function to continuously update irrigation data.
    
    Runs in a separate daemon thread to fetch sensor data, make AI
    predictions, and update the global latest_data dictionary without
    blocking the Flask request handlers.
    
    The update cycle:
        1. Fetch soil moisture (simulated or real)
        2. Fetch weather data from API
        3. Get rain probability forecast
        4. Run AI prediction
        5. Apply decision rules
        6. Update global data store
        7. Sleep for configured interval
    
    Note:
        This function runs indefinitely until the application exits.
        Errors are caught and logged to prevent thread crashes.
    """
    global latest_data
    
    while True:
        if model is None:
            time.sleep(5)
            continue
            
        try:
            # Get data using main.py functions
            soil_moisture = main.get_soil_moisture()
            temp, humidity, rainfall = main.get_weather_data()
            rain_prob = main.get_forecast_rain_prob()
            
            # AI prediction
            ai_duration = main.predict_irrigation(model, soil_moisture, temp, humidity, rainfall, rain_prob)
            
            # Decision
            status, final_duration, reason = main.make_decision(ai_duration, soil_moisture, temp, humidity, rain_prob)
            
            # Keep the latest readings for both the dashboard and history chart.
            now = datetime.now()
            snapshot = {
                'timestamp': now.strftime("%H:%M:%S"),
                'updated_at': now.astimezone().isoformat(),
                'state': 'OK',
                'soil_moisture': soil_moisture,
                'temperature': temp,
                'humidity': humidity,
                'rainfall': rainfall,
                'rain_prob': rain_prob,
                'ai_prediction': ai_duration,
                'decision': status,
                'final_duration': final_duration,
                'reason': reason,
                'location': f"{config.CITY}, {config.COUNTRY_CODE}"
            }
            with data_lock:
                latest_data = snapshot
                history.append(snapshot.copy())
        except Exception:
            logger.exception("Could not update irrigation readings")
            with data_lock:
                latest_data = latest_data.copy()
                latest_data.update({
                    'state': 'ERROR',
                    'decision': 'ERROR',
                    'final_duration': 0,
                    'reason': 'Could not refresh sensor readings.',
                })
        
        time.sleep(config.LOOP_INTERVAL)


@app.route('/')
def dashboard():
    """Serve the main dashboard page.
    
    Renders the HTML template for the irrigation system dashboard.
    The page uses JavaScript to periodically fetch updated data
    from the /api/data endpoint.
    
    Returns:
        str: Rendered HTML template for the dashboard.
    """
    return render_template('index.html')


@app.route('/api/data')
def get_data():
    """API endpoint to retrieve current irrigation data.
    
    Returns the latest sensor readings, AI predictions, and
    decision information as a JSON object.
    
    Returns:
        Response: JSON object containing:
            - timestamp (str): Time of last update (HH:MM:SS)
            - soil_moisture (float): Current soil moisture %
            - temperature (float): Temperature in Celsius
            - humidity (float): Humidity percentage
            - rainfall (float): Rainfall in mm
            - rain_prob (float): Rain probability %
            - ai_prediction (float): AI predicted duration (seconds)
            - decision (str): "IRRIGATE" or "SKIP"
            - final_duration (int): Adjusted duration (seconds)
            - reason (str): Decision explanation
            - location (str): City and country code
    """
    with data_lock:
        return jsonify(latest_data.copy())


@app.route('/api/history')
def get_history():
    """Return up to 60 recent sensor readings for dashboard charts."""
    with data_lock:
        return jsonify(list(history))


@app.route('/api/history.csv')
def download_history():
    """Download recent readings as a CSV file."""
    with data_lock:
        readings = list(history)

    output = io.StringIO(newline="")
    columns = (
        'timestamp', 'soil_moisture', 'temperature', 'humidity', 'rainfall',
        'rain_prob', 'ai_prediction', 'decision', 'final_duration', 'reason',
    )
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(readings)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=irrigation-history.csv'},
    )


@app.route('/api/config')
def get_config():
    """API endpoint to retrieve system configuration.
    
    Returns the current threshold values and system settings
    used by the decision engine.
    
    Returns:
        Response: JSON object containing:
            - soil_threshold_max (float): Max soil moisture threshold
            - rain_threshold (float): Rain probability threshold
            - humidity_threshold (float): High humidity threshold
            - temp_threshold (float): High temperature threshold
            - soil_dry_threshold (float): Dry soil threshold
            - loop_interval (int): Update interval in seconds
            - simulation_mode (bool): Whether using simulated data
    """
    return jsonify({
        'soil_threshold_max': config.SOIL_MOISTURE_THRESHOLD_MAX,
        'rain_threshold': config.RAIN_FORECAST_THRESHOLD,
        'humidity_threshold': config.HUMIDITY_HIGH_THRESHOLD,
        'temp_threshold': config.TEMP_HIGH_THRESHOLD,
        'soil_dry_threshold': config.SOIL_DRY_THRESHOLD,
        'loop_interval': config.LOOP_INTERVAL,
        'simulation_mode': config.SIMULATION_MODE
    })

if __name__ == '__main__':
    if model is None:
        print("❌ Model not found! Please run 'train_model.py' first.")
    else:
        print("🌿 Smart Irrigation Web Dashboard Starting...")
        print("📊 Dashboard available at: http://localhost:5000")
        print("🔄 Data updates every", config.LOOP_INTERVAL, "seconds")
        
        # Start background data update thread
        thread = threading.Thread(target=update_data, daemon=True)
        thread.start()
        
        # Run Flask app
        app.run(debug=True, host='0.0.0.0', port=5000)
