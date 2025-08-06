
import sqlite3
import json
import os
import uuid
from datetime import datetime, timedelta
from contextlib import contextmanager
from config import Config

class DatabaseManager:
    """Manages all database operations for the home automation system"""

    def __init__(self, config=None):
        self.config = config or Config()
        self.database_path = self.config.DATABASE_PATH
        self.ml_database_path = self.config.ML_DATABASE_PATH

        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.database_path), exist_ok=True)
        os.makedirs(os.path.dirname(self.ml_database_path), exist_ok=True)

    @contextmanager
    def get_db_connection(self, db_path=None):
        """Context manager for database connections"""
        db_path = db_path or self.database_path
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def init_database(self):
        """Initialize SQLite database with all required tables"""
        self._init_main_database()
        self._init_ml_database()

    def _init_main_database(self):
        """Initialize main operational database"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()

            # Sensor logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sensor_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    sensor_name TEXT NOT NULL,
                    event TEXT NOT NULL,
                    value TEXT,
                    metadata TEXT
                )
            """)

            # Cloud logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cloud_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    sensor_name TEXT,
                    event TEXT NOT NULL,
                    value TEXT,
                    metadata TEXT
                )
            """)

            # UI logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ui_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    ui_event TEXT NOT NULL,
                    source TEXT,
                    value TEXT,
                    metadata TEXT
                )
            """)

            # Error events table (enhanced)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS error_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    component TEXT NOT NULL,
                    error_category TEXT NOT NULL,
                    error_subcategory TEXT NOT NULL,
                    error_type TEXT NOT NULL,
                    error_reason TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    impact TEXT,
                    duration_ms INTEGER,
                    resolved BOOLEAN DEFAULT FALSE,
                    user_id TEXT,
                    session_id TEXT,
                    system_state TEXT,
                    sensor_value TEXT,
                    expected_value TEXT,
                    metadata TEXT,
                    correlation_id TEXT,
                    injection_id TEXT
                )
            """)

            # Normal events table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS normal_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    component TEXT NOT NULL,
                    value TEXT,
                    user_id TEXT,
                    session_id TEXT,
                    system_state TEXT,
                    metadata TEXT,
                    correlation_id TEXT
                )
            """)

            # System metrics table for ML features
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    cpu_usage REAL,
                    memory_usage REAL,
                    network_latency REAL,
                    disk_io REAL,
                    active_connections INTEGER,
                    error_count_last_hour INTEGER,
                    metadata TEXT
                )
            """)

            # Create indexes for performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_error_events_timestamp ON error_events(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_error_events_category ON error_events(error_category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_normal_events_timestamp ON normal_events(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sensor_logs_timestamp ON sensor_logs(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_cloud_logs_timestamp ON cloud_logs(timestamp)")

            conn.commit()

    def _init_ml_database(self):
        """Initialize dedicated ML training database"""
        with self.get_db_connection(self.ml_database_path) as conn:
            cursor = conn.cursor()

            # ML features table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ml_features (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    component TEXT NOT NULL,
                    label TEXT NOT NULL,

                    -- Sensor Data Features
                    sensor_value REAL,
                    sensor_type TEXT,
                    last_update_interval REAL,
                    value_change_rate REAL,
                    deviation_from_baseline REAL,
                    consecutive_same_values INTEGER,
                    signal_to_noise_ratio REAL,
                    calibration_age INTEGER,
                    environmental_conditions TEXT,

                    -- System Metrics
                    cpu_usage REAL,
                    memory_usage REAL,
                    network_latency REAL,
                    disk_io REAL,
                    active_connections INTEGER,
                    error_count_last_hour INTEGER,
                    service_response_times REAL,

                    -- Communication Metrics
                    packet_loss_rate REAL,
                    connection_stability REAL,
                    retry_count INTEGER,
                    timeout_frequency REAL,
                    bandwidth_usage REAL,
                    signal_strength REAL,

                    -- User Context
                    user_session_duration REAL,
                    action_frequency REAL,
                    concurrent_users INTEGER,
                    time_since_last_action REAL,
                    user_role TEXT,
                    previous_error_count INTEGER,

                    -- Historical Patterns
                    error_frequency_trend REAL,
                    seasonal_patterns TEXT,
                    day_of_week_pattern INTEGER,
                    time_of_day_pattern REAL,
                    correlation_with_external_events TEXT,

                    -- Target Variables
                    error_category TEXT,
                    error_subcategory TEXT,
                    error_type TEXT,
                    error_reason TEXT,
                    severity TEXT,

                    -- Metadata
                    feature_version TEXT,
                    extraction_timestamp TEXT,
                    correlation_id TEXT
                )
            """)

            # ML training labels table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ml_labels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    correlation_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    component TEXT NOT NULL,
                    is_error BOOLEAN NOT NULL,
                    error_category TEXT,
                    error_subcategory TEXT,
                    error_type TEXT,
                    error_reason TEXT,
                    severity TEXT,
                    resolution_time_ms INTEGER,
                    impact_score REAL,
                    metadata TEXT
                )
            """)

            # Model performance tracking table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS model_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    model_version TEXT NOT NULL,
                    accuracy REAL,
                    precision_macro REAL,
                    recall_macro REAL,
                    f1_score_macro REAL,
                    confusion_matrix TEXT,
                    feature_importance TEXT,
                    training_data_count INTEGER,
                    test_data_count INTEGER,
                    metadata TEXT
                )
            """)

            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_ml_features_timestamp ON ml_features(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_ml_features_component ON ml_features(component)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_ml_features_label ON ml_features(label)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_ml_labels_correlation_id ON ml_labels(correlation_id)")

            conn.commit()

    def log_sensor_event(self, sensor_name, event, value=None, metadata=None):
        """Log sensor events to database"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO sensor_logs (timestamp, sensor_name, event, value, metadata) 
                VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                sensor_name,
                event,
                value,
                json.dumps(metadata) if metadata else None
            ))
            conn.commit()

    def log_cloud_event(self, sensor_name, event, value=None, metadata=None):
        """Log cloud events to database"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO cloud_logs (timestamp, sensor_name, event, value, metadata) 
                VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                sensor_name,
                event,
                value,
                json.dumps(metadata) if metadata else None
            ))
            conn.commit()

    def log_ui_event(self, ui_event, source=None, value=None, metadata=None):
        """Log UI events to database"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO ui_logs (timestamp, ui_event, source, value, metadata) 
                VALUES (?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                ui_event,
                source,
                value,
                json.dumps(metadata) if metadata else None
            ))
            conn.commit()

    def log_error_event(self, event_type, component, error_category, error_subcategory,
                       error_type, error_reason, severity='Medium', impact=None,
                       duration_ms=None, user_id=None, session_id=None,
                       sensor_value=None, expected_value=None, metadata=None,
                       injection_id=None):
        """Log error events with comprehensive details"""
        correlation_id = str(uuid.uuid4())

        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO error_events (
                    timestamp, event_type, component, error_category, error_subcategory,
                    error_type, error_reason, severity, impact, duration_ms, user_id,
                    session_id, system_state, sensor_value, expected_value, metadata,
                    correlation_id, injection_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(), event_type, component, error_category,
                error_subcategory, error_type, error_reason, severity, impact,
                duration_ms, user_id, session_id, self._get_system_state(),
                sensor_value, expected_value, json.dumps(metadata) if metadata else None,
                correlation_id, injection_id
            ))
            conn.commit()

        return correlation_id

    def log_normal_event(self, event_type, component, value=None, user_id=None,
                        session_id=None, metadata=None):
        """Log normal events for comparison"""
        correlation_id = str(uuid.uuid4())

        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO normal_events (
                    timestamp, event_type, component, value, user_id, session_id,
                    system_state, metadata, correlation_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(), event_type, component, value,
                user_id, session_id, self._get_system_state(),
                json.dumps(metadata) if metadata else None, correlation_id
            ))
            conn.commit()

        return correlation_id

    def get_events(self, event_type, limit=100, offset=0):
        """Get events by type"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()

            if event_type == 'error':
                cursor.execute("""
                    SELECT * FROM error_events 
                    ORDER BY timestamp DESC 
                    LIMIT ? OFFSET ?
                """, (limit, offset))
            elif event_type == 'normal':
                cursor.execute("""
                    SELECT * FROM normal_events 
                    ORDER BY timestamp DESC 
                    LIMIT ? OFFSET ?
                """, (limit, offset))
            else:  # all events
                cursor.execute("""
                    SELECT 'error' as source, * FROM error_events
                    UNION ALL
                    SELECT 'normal' as source, * FROM normal_events
                    ORDER BY timestamp DESC
                    LIMIT ? OFFSET ?
                """, (limit, offset))

            return [dict(row) for row in cursor.fetchall()]

    def get_latest_cloud_data(self, sensor_name):
        """Get latest cloud data for a sensor"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT value, timestamp FROM cloud_logs 
                WHERE sensor_name = ? AND value IS NOT NULL 
                ORDER BY timestamp DESC LIMIT 1
            """, (sensor_name,))

            row = cursor.fetchone()
            return dict(row) if row else None

    def _get_system_state(self):
        """Get current system state for context"""
        return json.dumps({
            'timestamp': datetime.now().isoformat(),
            'process_id': os.getpid(),
            'memory_info': 'placeholder',
            'active_threads': 'placeholder'
        })

    def cleanup_old_data(self, days_to_keep=30):
        """Cleanup old data beyond retention period"""
        cutoff_date = (datetime.now() - timedelta(days=days_to_keep)).isoformat()

        with self.get_db_connection() as conn:
            cursor = conn.cursor()

            tables = ['sensor_logs', 'cloud_logs', 'ui_logs', 'error_events', 'normal_events']
            for table in tables:
                cursor.execute(f"DELETE FROM {table} WHERE timestamp < ?", (cutoff_date,))

            conn.commit()

    def get_database_stats(self):
        """Get database statistics"""
        with self.get_db_connection() as conn:
            cursor = conn.cursor()

            stats = {}
            tables = ['sensor_logs', 'cloud_logs', 'ui_logs', 'error_events', 'normal_events']

            for table in tables:
                cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
                stats[table] = cursor.fetchone()['count']

            return stats
