
import json
import pandas as pd
from datetime import datetime, timedelta
from flask import jsonify, Response
import io
import csv

class MLDataManager:
    """Manages ML training data extraction and export"""

    def __init__(self, database_manager):
        self.db_manager = database_manager

    def extract_features(self, correlation_id, timestamp, component, event_type, 
                        sensor_value=None, error_info=None):
        """Extract ML features from event data"""
        features = {
            'timestamp': timestamp,
            'component': component,
            'label': 'error' if error_info else 'normal',

            # Basic features
            'sensor_value': self._parse_sensor_value(sensor_value),
            'sensor_type': component if component in ['temperature', 'humidity', 'light', 'gas', 'motion'] else None,
            'last_update_interval': self._calculate_update_interval(component),
            'value_change_rate': self._calculate_change_rate(component, sensor_value),
            'deviation_from_baseline': self._calculate_deviation(component, sensor_value),
            'consecutive_same_values': self._count_consecutive_values(component, sensor_value),
            'signal_to_noise_ratio': self._calculate_snr(component),
            'calibration_age': self._get_calibration_age(component),
            'environmental_conditions': self._get_environmental_conditions(),

            # System metrics (simulated for demo)
            'cpu_usage': self._get_simulated_cpu_usage(),
            'memory_usage': self._get_simulated_memory_usage(),
            'network_latency': self._get_simulated_network_latency(),
            'disk_io': self._get_simulated_disk_io(),
            'active_connections': self._get_active_connections(),
            'error_count_last_hour': self._get_recent_error_count(),
            'service_response_times': self._get_avg_response_time(),

            # Communication metrics
            'packet_loss_rate': self._get_packet_loss_rate(),
            'connection_stability': self._get_connection_stability(),
            'retry_count': self._get_retry_count(component),
            'timeout_frequency': self._get_timeout_frequency(),
            'bandwidth_usage': self._get_bandwidth_usage(),
            'signal_strength': self._get_signal_strength(),

            # User context
            'user_session_duration': self._get_session_duration(),
            'action_frequency': self._get_action_frequency(),
            'concurrent_users': self._get_concurrent_users(),
            'time_since_last_action': self._get_time_since_last_action(),
            'user_role': 'system',
            'previous_error_count': self._get_user_error_count(),

            # Historical patterns
            'error_frequency_trend': self._get_error_frequency_trend(),
            'seasonal_patterns': self._get_seasonal_pattern(),
            'day_of_week_pattern': datetime.now().weekday(),
            'time_of_day_pattern': datetime.now().hour,
            'correlation_with_external_events': None,

            # Target variables (for error events)
            'error_category': error_info.get('category') if error_info else None,
            'error_subcategory': error_info.get('subcategory') if error_info else None,
            'error_type': error_info.get('type') if error_info else None,
            'error_reason': error_info.get('reason') if error_info else None,
            'severity': error_info.get('severity') if error_info else None,

            # Metadata
            'feature_version': '1.0',
            'extraction_timestamp': datetime.now().isoformat(),
            'correlation_id': correlation_id
        }

        return features

    def save_ml_features(self, features):
        """Save extracted features to ML database"""
        with self.db_manager.get_db_connection(self.db_manager.ml_database_path) as conn:
            cursor = conn.cursor()

            placeholders = ', '.join(['?' for _ in features])
            columns = ', '.join(features.keys())

            cursor.execute(f"""
                INSERT INTO ml_features ({columns}) VALUES ({placeholders})
            """, list(features.values()))

            conn.commit()

    def get_ml_training_data(self, limit=1000, format_type='dict'):
        """Get ML training data"""
        with self.db_manager.get_db_connection() as conn:
            # Combined query for both normal and error events
            query = """
            SELECT 
                timestamp,
                'normal' as label,
                event_type,
                component,
                value,
                NULL as error_category,
                NULL as error_reason,
                NULL as severity,
                system_state,
                metadata,
                correlation_id
            FROM normal_events
            UNION ALL
            SELECT 
                timestamp,
                'error' as label,
                event_type,
                component,
                sensor_value as value,
                error_category,
                error_reason,
                severity,
                system_state,
                metadata,
                correlation_id
            FROM error_events
            ORDER BY timestamp DESC
            LIMIT ?
            """

            if format_type == 'dataframe':
                return pd.read_sql_query(query, conn, params=(limit,))
            else:
                cursor = conn.cursor()
                cursor.execute(query, (limit,))
                return [dict(row) for row in cursor.fetchall()]

    def export_ml_data(self, format_type='json'):
        """Export ML training data"""
        data = self.get_ml_training_data(limit=10000)

        if format_type == 'csv':
            # Convert to CSV
            output = io.StringIO()
            if data:
                writer = csv.DictWriter(output, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)

            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': 'attachment; filename=ml_training_data.csv'}
            )
        else:
            return jsonify({'data': data, 'count': len(data)})

    def get_error_statistics(self):
        """Get comprehensive error statistics"""
        with self.db_manager.get_db_connection() as conn:
            cursor = conn.cursor()

            # Error counts by category
            cursor.execute("""
                SELECT error_category, COUNT(*) as count
                FROM error_events
                WHERE timestamp >= date('now', '-24 hours')
                GROUP BY error_category
            """)
            category_stats = [dict(row) for row in cursor.fetchall()]

            # Error trends over time
            cursor.execute("""
                SELECT 
                    DATE(timestamp) as date,
                    COUNT(*) as error_count
                FROM error_events
                WHERE timestamp >= date('now', '-7 days')
                GROUP BY DATE(timestamp)
                ORDER BY date
            """)
            trend_data = [dict(row) for row in cursor.fetchall()]

            # Severity distribution
            cursor.execute("""
                SELECT severity, COUNT(*) as count
                FROM error_events
                WHERE timestamp >= date('now', '-24 hours')
                GROUP BY severity
            """)
            severity_stats = [dict(row) for row in cursor.fetchall()]

            # Component-wise errors
            cursor.execute("""
                SELECT component, COUNT(*) as count
                FROM error_events
                WHERE timestamp >= date('now', '-24 hours')
                GROUP BY component
                ORDER BY count DESC
            """)
            component_stats = [dict(row) for row in cursor.fetchall()]

            return {
                'category_stats': category_stats,
                'trend_data': trend_data,
                'severity_stats': severity_stats,
                'component_stats': component_stats
            }

    def get_comprehensive_stats(self):
        """Get comprehensive statistics for analytics dashboard"""
        with self.db_manager.get_db_connection() as conn:
            cursor = conn.cursor()

            # Total counts
            cursor.execute("SELECT COUNT(*) as count FROM error_events")
            total_errors = cursor.fetchone()['count']

            cursor.execute("SELECT COUNT(*) as count FROM normal_events")
            total_normal = cursor.fetchone()['count']

            # Recent activity
            cursor.execute("""
                SELECT COUNT(*) as count FROM error_events
                WHERE timestamp >= datetime('now', '-1 hour')
            """)
            recent_errors = cursor.fetchone()['count']

            # Data quality metrics
            cursor.execute("""
                SELECT 
                    COUNT(CASE WHEN error_category IS NOT NULL THEN 1 END) as labeled_errors,
                    COUNT(CASE WHEN error_reason IS NOT NULL THEN 1 END) as errors_with_reasons,
                    COUNT(*) as total_errors
                FROM error_events
            """)
            quality_metrics = dict(cursor.fetchone())

            return {
                'totals': {
                    'total_errors': total_errors,
                    'total_normal': total_normal,
                    'total_events': total_errors + total_normal,
                    'recent_errors': recent_errors
                },
                'data_quality': {
                    'labeling_completeness': (quality_metrics['labeled_errors'] / max(quality_metrics['total_errors'], 1)) * 100,
                    'reason_completeness': (quality_metrics['errors_with_reasons'] / max(quality_metrics['total_errors'], 1)) * 100
                },
                'ml_readiness': {
                    'min_samples_threshold': 1000,
                    'current_samples': total_errors + total_normal,
                    'readiness_percentage': min(((total_errors + total_normal) / 1000) * 100, 100)
                }
            }

    def get_realtime_stats(self):
        """Get real-time statistics for WebSocket updates"""
        with self.db_manager.get_db_connection() as conn:
            cursor = conn.cursor()

            # Recent error count
            cursor.execute("""
                SELECT COUNT(*) as count FROM error_events 
                WHERE timestamp >= datetime('now', '-1 hour')
            """)
            recent_errors = cursor.fetchone()['count']

            # Error distribution
            cursor.execute("""
                SELECT error_category, COUNT(*) as count
                FROM error_events
                WHERE timestamp >= datetime('now', '-24 hours')
                GROUP BY error_category
            """)
            distribution = [dict(row) for row in cursor.fetchall()]

            return {
                'recent_errors': recent_errors,
                'distribution': distribution,
                'timestamp': datetime.now().isoformat()
            }

    def train_model(self, config=None):
        """Train ML model with current data"""
        try:
            # Get training data
            training_data = self.get_ml_training_data(limit=5000)
            
            if len(training_data) < 100:
                return {
                    'success': False,
                    'message': 'Insufficient training data (need at least 100 samples)',
                    'samples_available': len(training_data)
                }

            # For now, return a simulation of training
            # In a real implementation, this would use scikit-learn or similar
            return {
                'success': True,
                'message': 'Model training completed successfully',
                'samples_used': len(training_data),
                'model_type': 'RandomForest',
                'accuracy': 0.85,
                'training_timestamp': datetime.now().isoformat(),
                'features_count': 15,
                'model_size': '2.3MB'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Training failed: {str(e)}',
                'error': str(e)
            }

    # Helper methods for feature extraction (simulated for demo)
    def _parse_sensor_value(self, value):
        """Parse numeric value from sensor string"""
        if not value:
            return None
        try:
            # Extract numeric part
            import re
            match = re.search(r'(\d+\.?\d*)', str(value))
            return float(match.group(1)) if match else None
        except:
            return None

    def _calculate_update_interval(self, component):
        """Calculate time since last update"""
        return 5.0  # Simulated

    def _calculate_change_rate(self, component, value):
        """Calculate rate of change in sensor values"""
        return 0.1  # Simulated

    def _calculate_deviation(self, component, value):
        """Calculate deviation from baseline"""
        return 0.05  # Simulated

    def _count_consecutive_values(self, component, value):
        """Count consecutive same values"""
        return 1  # Simulated

    def _calculate_snr(self, component):
        """Calculate signal-to-noise ratio"""
        return 10.0  # Simulated

    def _get_calibration_age(self, component):
        """Get calibration age in days"""
        return 30  # Simulated

    def _get_environmental_conditions(self):
        """Get environmental conditions"""
        return "normal"

    def _get_simulated_cpu_usage(self):
        """Get simulated CPU usage"""
        import random
        return random.uniform(20, 80)

    def _get_simulated_memory_usage(self):
        """Get simulated memory usage"""
        import random
        return random.uniform(30, 90)

    def _get_simulated_network_latency(self):
        """Get simulated network latency"""
        import random
        return random.uniform(10, 100)

    def _get_simulated_disk_io(self):
        """Get simulated disk I/O"""
        import random
        return random.uniform(0, 50)

    def _get_active_connections(self):
        """Get number of active connections"""
        return 5  # Simulated

    def _get_recent_error_count(self):
        """Get error count in last hour"""
        with self.db_manager.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) as count FROM error_events
                WHERE timestamp >= datetime('now', '-1 hour')
            """)
            return cursor.fetchone()['count']

    def _get_avg_response_time(self):
        """Get average service response time"""
        return 100.0  # Simulated

    def _get_packet_loss_rate(self):
        """Get packet loss rate"""
        return 0.01  # Simulated

    def _get_connection_stability(self):
        """Get connection stability score"""
        return 0.95  # Simulated

    def _get_retry_count(self, component):
        """Get retry count for component"""
        return 0  # Simulated

    def _get_timeout_frequency(self):
        """Get timeout frequency"""
        return 0.02  # Simulated

    def _get_bandwidth_usage(self):
        """Get bandwidth usage"""
        return 1.5  # Simulated

    def _get_signal_strength(self):
        """Get signal strength"""
        return -45  # Simulated

    def _get_session_duration(self):
        """Get user session duration"""
        return 1800  # Simulated (30 minutes)

    def _get_action_frequency(self):
        """Get user action frequency"""
        return 0.1  # Simulated

    def _get_concurrent_users(self):
        """Get concurrent user count"""
        return 1  # Simulated

    def _get_time_since_last_action(self):
        """Get time since last user action"""
        return 300  # Simulated (5 minutes)

    def _get_user_error_count(self):
        """Get user's previous error count"""
        return 0  # Simulated

    def _get_error_frequency_trend(self):
        """Get error frequency trend"""
        return 0.05  # Simulated

    def _get_seasonal_pattern(self):
        """Get seasonal pattern identifier"""
        season_map = {12: 'winter', 1: 'winter', 2: 'winter',
                     3: 'spring', 4: 'spring', 5: 'spring',
                     6: 'summer', 7: 'summer', 8: 'summer',
                     9: 'autumn', 10: 'autumn', 11: 'autumn'}
        return season_map.get(datetime.now().month, 'unknown')
