
import sqlite3
import threading
import time
import random
import json
import uuid
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_socketio import SocketIO, emit
from contextlib import contextmanager
import os
import traceback
import logging

from config import Config
from database import DatabaseManager
from error_injection import ErrorInjectionManager
from ml_data_manager import MLDataManager

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize SocketIO
socketio = SocketIO(app, async_mode="threading", cors_allowed_origins="*")

# Initialize managers
db_manager = DatabaseManager()
error_injection_manager = ErrorInjectionManager(db_manager, socketio)
ml_data_manager = MLDataManager(db_manager)

# Global state
SENSOR_STATE = {}
UI_DASHBOARD_OPEN = False
sensor_threads = {}

# Sensor configuration
SENSOR_LIST = [
    ('temperature', 'Temperature Sensor'),
    ('humidity', 'Humidity Sensor'), 
    ('light', 'Light Sensor'),
    ('gas', 'Gas Leak Sensor'),
    ('motion', 'Motion Sensor'),
]

def generate_sensor_value(sensor_type):
    """Generate realistic sensor values"""
    if sensor_type == 'temperature':
        return f"{random.randint(18, 35)}°C"
    elif sensor_type == 'humidity':
        return f"{random.randint(30, 80)}%"
    elif sensor_type == 'light':
        return f"{random.randint(0, 1000)} lux"
    elif sensor_type == 'gas':
        return f"{random.randint(0, 100)} ppm"
    elif sensor_type == 'motion':
        return "Motion Detected" if random.choice([True, False]) else "No Motion"
    else:
        return f"{random.randint(0, 100)}"

def upload_to_cloud_after_delay(sensor_name, value, inject_error=False):
    """Upload sensor data to cloud with optional error injection"""
    time.sleep(1)  # 1 second delay

    if inject_error and error_injection_manager.is_enabled() and random.random() < 0.1:
        # Inject communication error
        error_injection_manager.inject_communication_error(sensor_name, value)
        time.sleep(2)  # Simulate retry

    db_manager.log_cloud_event(sensor_name, "Received Sensor Data", value)
    db_manager.log_cloud_event(sensor_name, "New Data Entry", value)
    db_manager.log_normal_event('cloud_upload_success', sensor_name, value)

    socketio.emit('cloud_update', {
        'sensor': sensor_name,
        'value': value,
        'timestamp': datetime.now().isoformat()
    })

def sensor_reading_loop(sensor_name):
    """Enhanced sensor reading loop with error injection"""
    consecutive_failures = 0

    while True:
        if SENSOR_STATE[sensor_name]['on']:
            try:
                # Check for sensor error injection
                if error_injection_manager.should_inject_error():
                    error_result = error_injection_manager.inject_sensor_error(sensor_name)

                    if error_result and error_result.get('type') == 'Complete Sensor Failure':
                        SENSOR_STATE[sensor_name]['on'] = False
                        time.sleep(30)  # Sensor offline for 30 seconds
                        SENSOR_STATE[sensor_name]['on'] = True  # Auto-recover
                        continue
                    elif error_result and error_result.get('type') == 'Missing Data':
                        time.sleep(5)
                        continue
                    elif error_result:
                        # Use corrupted value
                        SENSOR_STATE[sensor_name]['value'] = error_result.get('value', generate_sensor_value(sensor_name))
                    else:
                        # Normal operation
                        SENSOR_STATE[sensor_name]['value'] = generate_sensor_value(sensor_name)
                        db_manager.log_normal_event('sensor_reading', sensor_name, SENSOR_STATE[sensor_name]['value'])
                else:
                    # Normal operation
                    new_value = generate_sensor_value(sensor_name)
                    SENSOR_STATE[sensor_name]['value'] = new_value
                    db_manager.log_normal_event('sensor_reading', sensor_name, new_value)

                SENSOR_STATE[sensor_name]['last_updated'] = datetime.now()
                db_manager.log_sensor_event(sensor_name, "New Value Generated", SENSOR_STATE[sensor_name]['value'])

                # Reset failure counter on success
                consecutive_failures = 0

                # Start background thread for cloud upload
                cloud_thread = threading.Thread(
                    target=upload_to_cloud_after_delay,
                    args=(sensor_name, SENSOR_STATE[sensor_name]['value'], True),
                    daemon=True
                )
                cloud_thread.start()

                # Emit real-time update
                socketio.emit('sensor_update', {
                    'sensor': sensor_name,
                    'value': SENSOR_STATE[sensor_name]['value'],
                    'timestamp': datetime.now().isoformat()
                })

            except Exception as e:
                consecutive_failures += 1
                error_injection_manager.log_system_error(
                    sensor_name, str(e), consecutive_failures
                )

                if consecutive_failures > 5:
                    SENSOR_STATE[sensor_name]['on'] = False

        time.sleep(5)

def initialize_sensors():
    """Initialize sensors with error injection capability"""
    global SENSOR_STATE, sensor_threads

    for sensor_key, sensor_label in SENSOR_LIST:
        SENSOR_STATE[sensor_key] = {
            'on': random.choice([True, False]),
            'value': generate_sensor_value(sensor_key),
            'last_updated': datetime.now(),
        }

        if SENSOR_STATE[sensor_key]['on']:
            db_manager.log_sensor_event(sensor_key, "Sensor ON")
            db_manager.log_sensor_event(sensor_key, "Started Reading")
            db_manager.log_normal_event('sensor_started', sensor_key)
        else:
            db_manager.log_sensor_event(sensor_key, "Sensor OFF")

        # Start sensor thread
        sensor_thread = threading.Thread(
            target=sensor_reading_loop,
            args=(sensor_key,),
            daemon=True
        )
        sensor_thread.start()
        sensor_threads[sensor_key] = sensor_thread

# HTML Routes
@app.route('/')
def index():
    """Home page - redirect to dashboard"""
    return redirect(url_for('dashboard'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard page"""
    global UI_DASHBOARD_OPEN
    UI_DASHBOARD_OPEN = True
    db_manager.log_ui_event("Interface Opened")

    dashboard_data = []
    for sensor_key, sensor_label in SENSOR_LIST:
        sensor_info = SENSOR_STATE[sensor_key].copy()
        sensor_info['key'] = sensor_key
        sensor_info['label'] = sensor_label

        if sensor_info['on']:
            db_manager.log_sensor_event(sensor_key, "UI Requested Sensor Data")
            db_manager.log_sensor_event(sensor_key, "Sent to UI", sensor_info['value'])
            db_manager.log_ui_event("Updated from Sensor", sensor_key, sensor_info['value'])
            sensor_info['source'] = 'sensor'
        else:
            # Get data from cloud
            cloud_data = db_manager.get_latest_cloud_data(sensor_key)
            if cloud_data:
                sensor_info['value'] = cloud_data['value']
                sensor_info['cloud_timestamp'] = cloud_data['timestamp']
                db_manager.log_cloud_event(sensor_key, "UI Requested Data from Cloud")
                db_manager.log_ui_event("Updated from Cloud", sensor_key, cloud_data['value'])
            else:
                sensor_info['value'] = None
            sensor_info['source'] = 'cloud'

        dashboard_data.append(sensor_info)

    return render_template('dashboard.html', 
                         sensors=dashboard_data,
                         error_categories=error_injection_manager.ERROR_CATEGORIES,
                         error_reasons=getattr(error_injection_manager, 'ERROR_REASONS', []),
                         injection_config=error_injection_manager.get_config())

@app.route('/error-dashboard')
def error_dashboard():
    """Dedicated error injection dashboard"""
    return render_template('error_dashboard.html',
                         error_categories=error_injection_manager.ERROR_CATEGORIES,
                         error_reasons=error_injection_manager.ERROR_REASONS,
                         injection_config=error_injection_manager.get_config())

@app.route('/analytics')
def analytics():
    """Analytics and ML dashboard"""
    stats = ml_data_manager.get_comprehensive_stats()
    return render_template('analytics.html',
                          stats=stats,
                          error_categories=error_injection_manager.ERROR_CATEGORIES,
                          error_reasons=getattr(error_injection_manager, 'ERROR_REASONS', []),
                          injection_config=error_injection_manager.get_config())

# API Routes for Error Injection
@app.route('/api/error-injection/toggle', methods=['POST'])
def toggle_error_injection():
    """Toggle error injection on/off"""
    try:
        result = error_injection_manager.toggle_injection()
        db_manager.log_normal_event('error_injection_toggled', 'system', str(result['enabled']))
        return jsonify(result)
    except Exception as e:
        app.logger.error(f"Error toggling injection: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/error-injection/config', methods=['GET', 'POST'])
def error_injection_config():
    """Get or update error injection configuration"""
    if request.method == 'GET':
        try:
            config = error_injection_manager.get_config()
            return jsonify(config)
        except Exception as e:
            app.logger.error(f"Error getting config: {str(e)}")
            return jsonify({'error': str(e)}), 500
    else:  # POST
        try:
            data = request.get_json()
            result = error_injection_manager.update_config(data)
            db_manager.log_normal_event('config_updated', 'system', json.dumps(data))
            return jsonify(result)
        except Exception as e:
            app.logger.error(f"Error updating config: {str(e)}")
            return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard_data', methods=['GET'])
def get_dashboard_data():
    """Get dashboard data for AJAX requests"""
    try:
        dashboard_data = []
        for sensor_key, sensor_label in SENSOR_LIST:
            sensor_info = SENSOR_STATE.get(sensor_key, {}).copy()
            sensor_info['key'] = sensor_key
            sensor_info['label'] = sensor_label
            
            if sensor_info.get('on'):
                db_manager.log_sensor_event(sensor_key, "API Requested Sensor Data")
                sensor_info['source'] = 'sensor'
            else:
                # Get data from cloud
                cloud_data = db_manager.get_latest_cloud_data(sensor_key)
                if cloud_data:
                    sensor_info['value'] = cloud_data['value']
                    sensor_info['cloud_timestamp'] = cloud_data['timestamp']
                    db_manager.log_cloud_event(sensor_key, "API Requested Data from Cloud")
                else:
                    sensor_info['value'] = None
                sensor_info['source'] = 'cloud'

            dashboard_data.append(sensor_info)

        return jsonify({
            'sensors': dashboard_data,
            'timestamp': datetime.now().isoformat(),
            'total_sensors': len(dashboard_data),
            'active_sensors': len([s for s in dashboard_data if s.get('on')])
        })
    except Exception as e:
        app.logger.error(f"Error getting dashboard data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats/errors', methods=['GET'])
def get_error_stats():
    """Get error statistics"""
    try:
        stats = ml_data_manager.get_realtime_stats()
        return jsonify(stats)
    except Exception as e:
        app.logger.error(f"Error getting error stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sensors/toggle', methods=['POST'])
def toggle_sensor():
    """Toggle sensor on/off"""
    try:
        data = request.get_json()
        sensor_key = data.get('sensor')
        if not sensor_key:
            return jsonify({'error': 'Sensor key required'}), 400
            
        if sensor_key not in SENSOR_STATE:
            return jsonify({'error': 'Invalid sensor'}), 400
            
        # Toggle sensor state
        SENSOR_STATE[sensor_key]['on'] = not SENSOR_STATE[sensor_key].get('on', False)
        
        # Log the action
        action = "enabled" if SENSOR_STATE[sensor_key]['on'] else "disabled"
        db_manager.log_sensor_event(sensor_key, f"Sensor {action}")
        
        return jsonify({
            'sensor': sensor_key,
            'enabled': SENSOR_STATE[sensor_key]['on'],
            'message': f"Sensor {sensor_key} {action}"
        })
    except Exception as e:
        app.logger.error(f"Error toggling sensor: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/ml/train', methods=['POST'])
def train_ml_model():
    """Train machine learning model"""
    try:
        data = request.get_json() or {}
        result = ml_data_manager.train_model(data)
        return jsonify(result)
    except Exception as e:
        app.logger.error(f"Error training ML model: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/ml-data', methods=['GET'])
def export_ml_data():
    """Export ML training data"""
    try:
        format_type = request.args.get('format', 'json')
        limit = int(request.args.get('limit', 1000))
        
        data = ml_data_manager.export_ml_data(format_type)
        
        if format_type == 'csv':
            from flask import Response
            return Response(data, mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=ml_training_data.csv'})
        else:
            return jsonify(data)
    except Exception as e:
        app.logger.error(f"Error exporting ML data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/events/<event_type>', methods=['GET'])
def get_events(event_type):
    """Get events by type (error, normal, etc.)"""
    try:
        limit = int(request.args.get('limit', 20))
        offset = int(request.args.get('offset', 0))
        
        events = db_manager.get_events(event_type, limit, offset)
            
        return jsonify({
            'events': events,
            'total': len(events),
            'limit': limit,
            'offset': offset
        })
    except Exception as e:
        app.logger.error(f"Error getting events: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/error-injection/inject', methods=['POST'])
def manual_error_injection():
    """Manually inject a specific error"""
    try:
        data = request.get_json()
        result = error_injection_manager.manual_inject_error(data)
        return jsonify(result)
    except Exception as e:
        app.logger.error(f"Error in manual injection: {str(e)}")
        return jsonify({'error': str(e)}), 500

# API Routes for Data

@app.route('/api/dashboard_close', methods=['POST'])
def dashboard_close():
    """Called when dashboard is closed"""
    global UI_DASHBOARD_OPEN
    UI_DASHBOARD_OPEN = False
    db_manager.log_ui_event("Interface Closed")
    return jsonify({'status': 'closed'})

# WebSocket Events
@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'data': 'Connected to error injection server'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('request_dashboard_data')
def handle_dashboard_request():
    """Handle real-time dashboard data requests"""
    dashboard_data = []
    for sensor_key, sensor_label in SENSOR_LIST:
        sensor_info = SENSOR_STATE[sensor_key].copy()
        sensor_info['key'] = sensor_key
        sensor_info['label'] = sensor_label
        sensor_info['source'] = 'sensor' if sensor_info['on'] else 'cloud'

        if sensor_info.get('last_updated'):
            sensor_info['last_updated'] = sensor_info['last_updated'].isoformat()

        dashboard_data.append(sensor_info)

    emit('dashboard_data', dashboard_data)

@socketio.on('request_error_stats')
def handle_error_stats_request():
    """Handle real-time error statistics requests"""
    try:
        stats = ml_data_manager.get_realtime_stats()
        emit('error_stats', {
            **stats,
            'injection_status': error_injection_manager.is_enabled(),
            'strategy': error_injection_manager.get_strategy()
        })
    except Exception as e:
        emit('error', {'message': str(e)})

@app.context_processor
def inject_request():
    return dict(request=request)

if __name__ == '__main__':
    # Initialize database and sensors
    db_manager.init_database()
    initialize_sensors()

    # Start error injection manager
    error_injection_manager.start()

    print("🏠 Starting Enhanced Home Automation Server with Error Injection...")
    print("📊 Main Dashboard: http://localhost:5000/dashboard")
    print("🐛 Error Dashboard: http://localhost:5000/error-dashboard")  
    print("📈 Analytics: http://localhost:5000/analytics")
    print("🔄 Real-time updates via WebSocket")
    print("🤖 ML Training Data: http://localhost:5000/api/export/ml-data")

    # Run with SocketIO
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
