
import random
import threading
import time
import json
import uuid
from datetime import datetime
from config import Config

class ErrorInjectionManager:
    """Manages error injection across the home automation system"""

    ERROR_CATEGORIES = {
        'Sensor Errors': {
            'Hardware Faults': [
                'Complete Sensor Failure',
                'Bias/Drift Error', 
                'Random Noise',
                'Precision Degradation'
            ],
            'Data Quality Issues': [
                'Missing Data',
                'Outlier Values',
                'Stuck Values'
            ]
        },
        'Communication Errors': {
            'Network Issues': [
                'Connection Timeout',
                'Packet Loss',
                'Connection Drops'
            ],
            'Protocol Errors': [
                'Malformed Requests',
                'Authentication Failures',
                'Rate Limiting'
            ]
        },
        'System Errors': {
            'Resource Issues': [
                'Memory Exhaustion',
                'CPU Overload',
                'Storage Full'
            ],
            'Service Failures': [
                'Database Connection Failed',
                'Service Unavailable',
                'Configuration Errors'
            ]
        },
        'UI/User Errors': {
            'Interface Issues': [
                'UI Render Failures',
                'Invalid User Input',
                'Session Expired'
            ],
            'User Action Errors': [
                'Unauthorized Actions',
                'Concurrent Modifications'
            ]
        }
    }

    ERROR_REASONS = {
        'Environmental': [
            'Temperature fluctuation',
            'Humidity changes', 
            'Electromagnetic interference',
            'Physical obstruction',
            'Vibration',
            'Light conditions'
        ],
        'Hardware': [
            'Component aging',
            'Manufacturing defects',
            'Power supply issues',
            'Connection problems',
            'Wear and tear',
            'Overheating'
        ],
        'Software': [
            'Bug in code',
            'Memory leaks',
            'Race conditions',
            'Configuration errors',
            'Version compatibility',
            'Resource exhaustion'
        ],
        'Network': [
            'Bandwidth limitations',
            'Router failures',
            'ISP issues',
            'DNS problems',
            'Firewall blocking',
            'Protocol errors'
        ],
        'User-related': [
            'Invalid inputs',
            'Unauthorized access',
            'Concurrent modifications',
            'Session timeouts',
            'User errors',
            'Malicious actions'
        ],
        'External': [
            'Third-party service outages',
            'API rate limits',
            'External system failures',
            'Weather conditions',
            'Power grid issues',
            'Internet connectivity'
        ]
    }

    def __init__(self, database_manager, socketio):
        self.db_manager = database_manager
        self.socketio = socketio

        # Configuration
        self.config = {
            'enabled': False,
            'strategy': 'random',
            'probability': 0.05,
            'duration_range': (1, 30),
            'target_components': 'all',
            'conditions': {
                'cpu_threshold': 80,
                'memory_threshold': 90,
                'peak_hours': [(9, 11), (18, 20)]
            }
        }

        self.injection_thread = None
        self.running = False

    def start(self):
        """Start the error injection manager"""
        self.running = True
        self.injection_thread = threading.Thread(target=self._injection_loop, daemon=True)
        self.injection_thread.start()

    def stop(self):
        """Stop the error injection manager"""
        self.running = False
        if self.injection_thread:
            self.injection_thread.join()

    def is_enabled(self):
        """Check if error injection is enabled"""
        return self.config['enabled']

    def get_config(self):
        """Get current configuration"""
        return self.config.copy()

    def get_strategy(self):
        """Get current injection strategy"""
        return self.config['strategy']

    def toggle_injection(self):
        """Toggle error injection on/off"""
        self.config['enabled'] = not self.config['enabled']
        return {
            'enabled': self.config['enabled'],
            'strategy': self.config['strategy']
        }

    def update_config(self, new_config):
        """Update error injection configuration"""
        for key, value in new_config.items():
            if key in self.config:
                self.config[key] = value

        return {'success': True, 'config': self.config}

    def should_inject_error(self):
        """Determine if an error should be injected"""
        if not self.config['enabled']:
            return False

        strategy = self.config['strategy']

        if strategy == 'random':
            return random.random() < self.config['probability']

        elif strategy == 'conditional':
            current_hour = datetime.now().hour
            peak_hours = self.config['conditions']['peak_hours']
            is_peak = any(start <= current_hour <= end for start, end in peak_hours)

            # Higher probability during peak hours
            multiplier = 3 if is_peak else 0.5
            return random.random() < (self.config['probability'] * multiplier)

        elif strategy == 'scheduled':
            # For scheduled strategy, return True at regular intervals
            # This is handled in the injection loop
            return False

        return False

    def inject_sensor_error(self, sensor_name):
        """Inject a sensor-specific error"""
        sensor_errors = self.ERROR_CATEGORIES['Sensor Errors']
        error_subcategory = random.choice(list(sensor_errors.keys()))
        error_type = random.choice(sensor_errors[error_subcategory])
        error_reason = self._get_random_reason(['Hardware', 'Environmental'])

        injection_id = str(uuid.uuid4())
        correlation_id = self.db_manager.log_error_event(
            event_type='sensor_error',
            component=sensor_name,
            error_category='Sensor Errors',
            error_subcategory=error_subcategory,
            error_type=error_type,
            error_reason=error_reason,
            severity=random.choice(['Low', 'Medium', 'High']),
            duration_ms=random.randint(*self.config['duration_range']) * 1000,
            injection_id=injection_id,
            metadata={
                'injection_strategy': self.config['strategy'],
                'artificial': True
            }
        )

        # Emit real-time update
        self.socketio.emit('error_event', {
            'timestamp': datetime.now().isoformat(),
            'component': sensor_name,
            'error_category': 'Sensor Errors',
            'error_type': error_type,
            'error_reason': error_reason,
            'correlation_id': correlation_id
        })

        # Return error details for sensor handling
        result = {
            'type': error_type,
            'subcategory': error_subcategory,
            'reason': error_reason,
            'injection_id': injection_id
        }

        # Handle specific error types
        if error_type == 'Bias/Drift Error':
            result['value'] = self._generate_biased_value(sensor_name)
        elif error_type == 'Random Noise':
            result['value'] = self._generate_noisy_value(sensor_name)
        elif error_type == 'Stuck Values':
            result['value'] = self._get_stuck_value(sensor_name)

        return result

    def inject_communication_error(self, component, value):
        """Inject a communication error"""
        comm_errors = self.ERROR_CATEGORIES['Communication Errors']
        error_subcategory = random.choice(list(comm_errors.keys()))
        error_type = random.choice(comm_errors[error_subcategory])
        error_reason = self._get_random_reason(['Network', 'Software'])

        injection_id = str(uuid.uuid4())
        self.db_manager.log_error_event(
            event_type='communication_error',
            component=component,
            error_category='Communication Errors',
            error_subcategory=error_subcategory,
            error_type=error_type,
            error_reason=error_reason,
            severity='Medium',
            sensor_value=value,
            injection_id=injection_id,
            metadata={
                'injection_strategy': self.config['strategy'],
                'artificial': True,
                'upload_attempt': True
            }
        )

        return injection_id

    def inject_system_error(self, component=None):
        """Inject a system error"""
        system_errors = self.ERROR_CATEGORIES['System Errors']
        error_subcategory = random.choice(list(system_errors.keys()))
        error_type = random.choice(system_errors[error_subcategory])
        error_reason = self._get_random_reason(['Software', 'Hardware'])
        component = component or 'system'

        injection_id = str(uuid.uuid4())
        self.db_manager.log_error_event(
            event_type='system_error',
            component=component,
            error_category='System Errors',
            error_subcategory=error_subcategory,
            error_type=error_type,
            error_reason=error_reason,
            severity=random.choice(['Medium', 'High', 'Critical']),
            duration_ms=random.randint(*self.config['duration_range']) * 1000,
            injection_id=injection_id,
            metadata={
                'injection_strategy': self.config['strategy'],
                'artificial': True
            }
        )

        return injection_id

    def inject_ui_error(self, user_id=None, session_id=None):
        """Inject a UI/User error"""
        ui_errors = self.ERROR_CATEGORIES['UI/User Errors']
        error_subcategory = random.choice(list(ui_errors.keys()))
        error_type = random.choice(ui_errors[error_subcategory])
        error_reason = self._get_random_reason(['User-related', 'Software'])

        injection_id = str(uuid.uuid4())
        self.db_manager.log_error_event(
            event_type='ui_error',
            component='ui',
            error_category='UI/User Errors',
            error_subcategory=error_subcategory,
            error_type=error_type,
            error_reason=error_reason,
            severity='Low' if 'User' in error_subcategory else 'Medium',
            user_id=user_id,
            session_id=session_id,
            injection_id=injection_id,
            metadata={
                'injection_strategy': self.config['strategy'],
                'artificial': True
            }
        )

        return injection_id

    def log_system_error(self, component, error_message, consecutive_failures):
        """Log system errors that occur naturally"""
        self.db_manager.log_error_event(
            event_type='system_exception',
            component=component,
            error_category='System Errors',
            error_subcategory='Service Failures',
            error_type='Service Unavailable',
            error_reason='Bug in code',
            severity='High' if consecutive_failures > 3 else 'Medium',
            metadata={
                'exception': error_message,
                'consecutive_failures': consecutive_failures,
                'natural_error': True
            }
        )

    def manual_inject_error(self, error_data):
        """Manually inject a specific error"""
        required_fields = ['error_category', 'error_subcategory', 'error_type', 
                          'component', 'error_reason']

        for field in required_fields:
            if field not in error_data:
                raise ValueError(f'Missing required field: {field}')

        injection_id = str(uuid.uuid4())
        correlation_id = self.db_manager.log_error_event(
            event_type='manual_injection',
            component=error_data['component'],
            error_category=error_data['error_category'],
            error_subcategory=error_data['error_subcategory'],
            error_type=error_data['error_type'],
            error_reason=error_data['error_reason'],
            severity=error_data.get('severity', 'Medium'),
            duration_ms=error_data.get('duration', 5) * 1000,
            injection_id=injection_id,
            metadata={
                'manual_injection': True,
                'user_triggered': True,
                'probability': error_data.get('probability', 1.0)
            }
        )

        return {
            'success': True, 
            'injection_id': injection_id,
            'correlation_id': correlation_id
        }

    def _injection_loop(self):
        """Main error injection loop"""
        while self.running:
            if self.config['enabled']:
                strategy = self.config['strategy']

                if strategy == 'random':
                    if random.random() < self.config['probability']:
                        self._inject_random_error()
                    time.sleep(5)

                elif strategy == 'scheduled':
                    self._inject_random_error()
                    time.sleep(300)  # Every 5 minutes

                elif strategy == 'conditional':
                    if self.should_inject_error():
                        self._inject_random_error()
                    time.sleep(10)
            else:
                time.sleep(10)

    def _inject_random_error(self):
        """Inject a random error"""
        error_category = random.choice(list(self.ERROR_CATEGORIES.keys()))

        if error_category == 'Sensor Errors':
            sensors = ['temperature', 'humidity', 'light', 'gas', 'motion']
            sensor = random.choice(sensors)
            self.inject_sensor_error(sensor)
        elif error_category == 'Communication Errors':
            self.inject_communication_error('network', 'test_value')
        elif error_category == 'System Errors':
            self.inject_system_error()
        elif error_category == 'UI/User Errors':
            self.inject_ui_error()

    def _get_random_reason(self, categories):
        """Get a random error reason from specified categories"""
        selected_category = random.choice(categories)
        return random.choice(self.ERROR_REASONS[selected_category])

    def _generate_biased_value(self, sensor_name):
        """Generate a biased sensor value"""
        base_value = self._generate_normal_value(sensor_name)
        if sensor_name == 'temperature':
            return f"{random.randint(40, 60)}°C"  # Biased high
        elif sensor_name == 'humidity':
            return f"{random.randint(90, 100)}%"  # Biased high
        else:
            return f"{base_value} (BIASED)"

    def _generate_noisy_value(self, sensor_name):
        """Generate a noisy sensor value"""
        base_value = self._generate_normal_value(sensor_name)
        return f"{base_value} (±{random.randint(5, 20)}% NOISE)"

    def _get_stuck_value(self, sensor_name):
        """Get a stuck sensor value"""
        stuck_values = {
            'temperature': '25°C',
            'humidity': '50%',
            'light': '500 lux',
            'gas': '0 ppm',
            'motion': 'No Motion'
        }
        return stuck_values.get(sensor_name, '0')

    def _generate_normal_value(self, sensor_name):
        """Generate normal sensor value for comparison"""
        if sensor_name == 'temperature':
            return f"{random.randint(18, 35)}°C"
        elif sensor_name == 'humidity':
            return f"{random.randint(30, 80)}%"
        elif sensor_name == 'light':
            return f"{random.randint(0, 1000)} lux"
        elif sensor_name == 'gas':
            return f"{random.randint(0, 100)} ppm"
        elif sensor_name == 'motion':
            return "Motion Detected" if random.choice([True, False]) else "No Motion"
        else:
            return f"{random.randint(0, 100)}"
