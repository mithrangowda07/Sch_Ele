
"""
Sensor data model and utilities
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any
import json

@dataclass
class SensorReading:
    """Represents a single sensor reading"""
    sensor_name: str
    timestamp: datetime
    value: str
    event_type: str
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'sensor_name': self.sensor_name,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'value': self.value,
            'event_type': self.event_type,
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data):
        """Create from dictionary"""
        return cls(
            sensor_name=data['sensor_name'],
            timestamp=datetime.fromisoformat(data['timestamp']) if data['timestamp'] else None,
            value=data['value'],
            event_type=data['event_type'],
            metadata=data.get('metadata')
        )

@dataclass
class SensorState:
    """Represents the current state of a sensor"""
    sensor_name: str
    label: str
    is_on: bool
    current_value: Optional[str]
    last_updated: Optional[datetime]
    source: str  # 'sensor' or 'cloud'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'sensor_name': self.sensor_name,
            'label': self.label,
            'is_on': self.is_on,
            'current_value': self.current_value,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None,
            'source': self.source
        }

class SensorModel:
    """Model for handling sensor operations"""

    SENSOR_TYPES = {
        'temperature': {
            'unit': '°C',
            'min_value': -40,
            'max_value': 100,
            'normal_range': (18, 35)
        },
        'humidity': {
            'unit': '%',
            'min_value': 0,
            'max_value': 100,
            'normal_range': (30, 80)
        },
        'light': {
            'unit': 'lux',
            'min_value': 0,
            'max_value': 100000,
            'normal_range': (0, 1000)
        },
        'gas': {
            'unit': 'ppm',
            'min_value': 0,
            'max_value': 1000,
            'normal_range': (0, 100)
        },
        'motion': {
            'unit': 'boolean',
            'values': ['Motion Detected', 'No Motion'],
            'normal_range': None
        }
    }

    @classmethod
    def get_sensor_config(cls, sensor_type):
        """Get configuration for a sensor type"""
        return cls.SENSOR_TYPES.get(sensor_type, {})

    @classmethod
    def is_value_normal(cls, sensor_type, value):
        """Check if a sensor value is within normal range"""
        config = cls.get_sensor_config(sensor_type)
        if not config or 'normal_range' not in config:
            return True

        if sensor_type == 'motion':
            return value in config['values']

        try:
            # Extract numeric value
            import re
            match = re.search(r'(\d+\.?\d*)', str(value))
            if match:
                numeric_value = float(match.group(1))
                min_val, max_val = config['normal_range']
                return min_val <= numeric_value <= max_val
        except:
            pass

        return False

    @classmethod
    def get_anomaly_score(cls, sensor_type, value, historical_values=None):
        """Calculate anomaly score for a sensor value"""
        if not cls.is_value_normal(sensor_type, value):
            return 1.0  # High anomaly score

        # Could implement more sophisticated anomaly detection here
        # using historical values, statistical methods, etc.
        return 0.0  # Normal value

    @classmethod
    def parse_sensor_value(cls, sensor_type, raw_value):
        """Parse raw sensor value into structured format"""
        try:
            if sensor_type == 'motion':
                return {
                    'raw_value': raw_value,
                    'boolean_value': 'Motion Detected' in str(raw_value),
                    'numeric_value': 1 if 'Motion Detected' in str(raw_value) else 0
                }
            else:
                import re
                match = re.search(r'(\d+\.?\d*)', str(raw_value))
                if match:
                    numeric_value = float(match.group(1))
                    return {
                        'raw_value': raw_value,
                        'numeric_value': numeric_value,
                        'unit': cls.get_sensor_config(sensor_type).get('unit', '')
                    }
        except Exception as e:
            pass

        return {
            'raw_value': raw_value,
            'numeric_value': None,
            'parse_error': True
        }
