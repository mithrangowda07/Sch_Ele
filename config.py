
import os
from datetime import timedelta

class Config:
    """Application configuration"""

    # Flask configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', True)

    # Database configuration
    DATABASE_PATH = os.path.join(os.getcwd(), 'data', 'home_automation_enhanced.db')
    ML_DATABASE_PATH = os.path.join(os.getcwd(), 'data', 'ml_training_data.db')

    # Error injection configuration
    DEFAULT_ERROR_PROBABILITY = 0.05  # 5%
    DEFAULT_DURATION_RANGE = (1, 30)  # seconds
    DEFAULT_INJECTION_STRATEGY = 'random'

    # Sensor configuration
    SENSOR_READING_INTERVAL = 5  # seconds
    CLOUD_UPLOAD_DELAY = 1      # seconds

    # ML training configuration
    ML_FEATURE_EXTRACTION_INTERVAL = 60  # seconds
    ML_DATA_RETENTION_DAYS = 30

    # WebSocket configuration
    SOCKETIO_ASYNC_MODE = 'threading'
    SOCKETIO_CORS_ALLOWED_ORIGINS = "*"

    # Logging configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

    # Error injection timing
    PEAK_HOURS = [(9, 11), (18, 20)]  # Morning and evening peaks
    ERROR_INJECTION_CHECK_INTERVAL = 10  # seconds

    # Database connection settings
    DB_CONNECTION_TIMEOUT = 30  # seconds
    DB_MAX_RETRIES = 3

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'production-secret-key'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_PATH = ':memory:'
    ML_DATABASE_PATH = ':memory:'

# Configuration mapping
config_map = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config():
    """Get configuration based on environment"""
    env = os.environ.get('FLASK_ENV', 'default')
    return config_map.get(env, DevelopmentConfig)
