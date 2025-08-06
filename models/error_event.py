
"""
Error event data model and utilities
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any
import json
import uuid

@dataclass
class ErrorEvent:
    """Represents an error event in the system"""
    timestamp: datetime
    event_type: str
    component: str
    error_category: str
    error_subcategory: str
    error_type: str
    error_reason: str
    severity: str
    impact: Optional[str] = None
    duration_ms: Optional[int] = None
    resolved: bool = False
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    system_state: Optional[str] = None
    sensor_value: Optional[str] = None
    expected_value: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    correlation_id: Optional[str] = None
    injection_id: Optional[str] = None

    def __post_init__(self):
        """Generate correlation_id if not provided"""
        if not self.correlation_id:
            self.correlation_id = str(uuid.uuid4())

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'event_type': self.event_type,
            'component': self.component,
            'error_category': self.error_category,
            'error_subcategory': self.error_subcategory,
            'error_type': self.error_type,
            'error_reason': self.error_reason,
            'severity': self.severity,
            'impact': self.impact,
            'duration_ms': self.duration_ms,
            'resolved': self.resolved,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'system_state': self.system_state,
            'sensor_value': self.sensor_value,
            'expected_value': self.expected_value,
            'metadata': self.metadata,
            'correlation_id': self.correlation_id,
            'injection_id': self.injection_id
        }

    @classmethod
    def from_dict(cls, data):
        """Create from dictionary"""
        return cls(
            timestamp=datetime.fromisoformat(data['timestamp']) if data['timestamp'] else None,
            event_type=data['event_type'],
            component=data['component'],
            error_category=data['error_category'],
            error_subcategory=data['error_subcategory'],
            error_type=data['error_type'],
            error_reason=data['error_reason'],
            severity=data['severity'],
            impact=data.get('impact'),
            duration_ms=data.get('duration_ms'),
            resolved=data.get('resolved', False),
            user_id=data.get('user_id'),
            session_id=data.get('session_id'),
            system_state=data.get('system_state'),
            sensor_value=data.get('sensor_value'),
            expected_value=data.get('expected_value'),
            metadata=data.get('metadata'),
            correlation_id=data.get('correlation_id'),
            injection_id=data.get('injection_id')
        )

@dataclass
class NormalEvent:
    """Represents a normal (non-error) event in the system"""
    timestamp: datetime
    event_type: str
    component: str
    value: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    system_state: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    correlation_id: Optional[str] = None

    def __post_init__(self):
        """Generate correlation_id if not provided"""
        if not self.correlation_id:
            self.correlation_id = str(uuid.uuid4())

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'event_type': self.event_type,
            'component': self.component,
            'value': self.value,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'system_state': self.system_state,
            'metadata': self.metadata,
            'correlation_id': self.correlation_id
        }

    @classmethod
    def from_dict(cls, data):
        """Create from dictionary"""
        return cls(
            timestamp=datetime.fromisoformat(data['timestamp']) if data['timestamp'] else None,
            event_type=data['event_type'],
            component=data['component'],
            value=data.get('value'),
            user_id=data.get('user_id'),
            session_id=data.get('session_id'),
            system_state=data.get('system_state'),
            metadata=data.get('metadata'),
            correlation_id=data.get('correlation_id')
        )

class ErrorEventModel:
    """Model for handling error event operations"""

    SEVERITY_LEVELS = ['Low', 'Medium', 'High', 'Critical']

    ERROR_CATEGORIES = {
        'Sensor Errors': ['Hardware Faults', 'Data Quality Issues'],
        'Communication Errors': ['Network Issues', 'Protocol Errors'],
        'System Errors': ['Resource Issues', 'Service Failures'],
        'UI/User Errors': ['Interface Issues', 'User Action Errors']
    }

    @classmethod
    def validate_error_event(cls, error_data):
        """Validate error event data"""
        required_fields = [
            'event_type', 'component', 'error_category', 'error_subcategory',
            'error_type', 'error_reason', 'severity'
        ]

        errors = []

        # Check required fields
        for field in required_fields:
            if field not in error_data or not error_data[field]:
                errors.append(f"Missing required field: {field}")

        # Validate severity
        if error_data.get('severity') not in cls.SEVERITY_LEVELS:
            errors.append(f"Invalid severity. Must be one of: {cls.SEVERITY_LEVELS}")

        # Validate error category
        if error_data.get('error_category') not in cls.ERROR_CATEGORIES:
            errors.append(f"Invalid error category. Must be one of: {list(cls.ERROR_CATEGORIES.keys())}")

        # Validate error subcategory
        if (error_data.get('error_category') in cls.ERROR_CATEGORIES and 
            error_data.get('error_subcategory') not in cls.ERROR_CATEGORIES[error_data['error_category']]):
            valid_subcategories = cls.ERROR_CATEGORIES[error_data['error_category']]
            errors.append(f"Invalid error subcategory. Must be one of: {valid_subcategories}")

        return errors

    @classmethod
    def calculate_impact_score(cls, error_event):
        """Calculate impact score for an error event"""
        severity_weights = {
            'Low': 1,
            'Medium': 2,
            'High': 3,
            'Critical': 4
        }

        component_weights = {
            'sensor': 1,
            'network': 2,
            'system': 3,
            'ui': 1
        }

        base_score = severity_weights.get(error_event.severity, 1)
        component_multiplier = component_weights.get(error_event.component, 1)

        # Duration impact (longer errors have higher impact)
        duration_multiplier = 1
        if error_event.duration_ms:
            if error_event.duration_ms > 30000:  # > 30 seconds
                duration_multiplier = 2
            elif error_event.duration_ms > 10000:  # > 10 seconds
                duration_multiplier = 1.5

        return base_score * component_multiplier * duration_multiplier

    @classmethod
    def get_error_pattern(cls, error_events):
        """Analyze error events to identify patterns"""
        if not error_events:
            return {}

        # Count by category
        category_counts = {}
        severity_counts = {}
        component_counts = {}

        for event in error_events:
            category_counts[event.error_category] = category_counts.get(event.error_category, 0) + 1
            severity_counts[event.severity] = severity_counts.get(event.severity, 0) + 1
            component_counts[event.component] = component_counts.get(event.component, 0) + 1

        return {
            'category_distribution': category_counts,
            'severity_distribution': severity_counts,
            'component_distribution': component_counts,
            'total_errors': len(error_events),
            'most_common_category': max(category_counts, key=category_counts.get) if category_counts else None,
            'most_affected_component': max(component_counts, key=component_counts.get) if component_counts else None
        }

    @classmethod
    def get_resolution_recommendations(cls, error_event):
        """Get resolution recommendations for an error event"""
        recommendations = {
            'Sensor Errors': {
                'Complete Sensor Failure': ['Check sensor power supply', 'Verify sensor connections', 'Replace sensor if needed'],
                'Bias/Drift Error': ['Recalibrate sensor', 'Check environmental conditions', 'Update sensor firmware'],
                'Missing Data': ['Check network connectivity', 'Verify sensor configuration', 'Restart sensor service']
            },
            'Communication Errors': {
                'Connection Timeout': ['Check network connectivity', 'Increase timeout values', 'Verify server status'],
                'Packet Loss': ['Check network infrastructure', 'Monitor bandwidth usage', 'Consider alternative routing'],
                'Authentication Failures': ['Verify credentials', 'Check token expiration', 'Update authentication config']
            },
            'System Errors': {
                'Memory Exhaustion': ['Restart services', 'Increase memory allocation', 'Check for memory leaks'],
                'CPU Overload': ['Scale resources', 'Optimize algorithms', 'Load balance requests'],
                'Database Connection Failed': ['Verify database status', 'Check connection strings', 'Restart database service']
            },
            'UI/User Errors': {
                'UI Render Failures': ['Clear browser cache', 'Update browser', 'Check JavaScript errors'],
                'Invalid User Input': ['Improve input validation', 'Update user interface', 'Provide better error messages'],
                'Session Expired': ['Extend session timeout', 'Implement auto-refresh', 'Notify user before expiration']
            }
        }

        category_recommendations = recommendations.get(error_event.error_category, {})
        return category_recommendations.get(error_event.error_type, ['Contact system administrator'])
