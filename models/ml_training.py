
"""
ML Training utilities and model management
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib
import json
from datetime import datetime
from typing import Dict, List, Tuple, Any

class MLFeatureExtractor:
    """Extracts ML features from event data"""

    def __init__(self):
        self.feature_columns = [
            # Sensor features
            'sensor_value_numeric', 'sensor_type_encoded', 'last_update_interval',
            'value_change_rate', 'deviation_from_baseline', 'consecutive_same_values',
            'signal_to_noise_ratio', 'calibration_age',

            # System features
            'cpu_usage', 'memory_usage', 'network_latency', 'disk_io',
            'active_connections', 'error_count_last_hour', 'service_response_times',

            # Communication features
            'packet_loss_rate', 'connection_stability', 'retry_count',
            'timeout_frequency', 'bandwidth_usage', 'signal_strength',

            # Temporal features
            'hour_of_day', 'day_of_week', 'is_peak_hour', 'is_weekend',

            # Historical features
            'error_frequency_trend', 'recent_error_count'
        ]

        self.label_encoders = {}
        self.scaler = StandardScaler()

    def extract_features(self, events_df: pd.DataFrame) -> pd.DataFrame:
        """Extract ML features from events dataframe"""
        if events_df.empty:
            return pd.DataFrame()

        # Create feature dataframe
        features_df = pd.DataFrame()

        # Temporal features
        events_df['timestamp'] = pd.to_datetime(events_df['timestamp'])
        features_df['hour_of_day'] = events_df['timestamp'].dt.hour
        features_df['day_of_week'] = events_df['timestamp'].dt.dayofweek
        features_df['is_peak_hour'] = features_df['hour_of_day'].isin([9, 10, 11, 18, 19, 20])
        features_df['is_weekend'] = features_df['day_of_week'].isin([5, 6])

        # Sensor value features
        features_df['sensor_value_numeric'] = self._extract_numeric_values(events_df['value'])
        features_df['sensor_type_encoded'] = self._encode_categorical(events_df['component'], 'component')

        # System features (simulated for demonstration)
        features_df['cpu_usage'] = np.random.uniform(20, 80, len(events_df))
        features_df['memory_usage'] = np.random.uniform(30, 90, len(events_df))
        features_df['network_latency'] = np.random.uniform(10, 100, len(events_df))
        features_df['disk_io'] = np.random.uniform(0, 50, len(events_df))
        features_df['active_connections'] = np.random.randint(1, 10, len(events_df))
        features_df['service_response_times'] = np.random.uniform(50, 200, len(events_df))

        # Communication features
        features_df['packet_loss_rate'] = np.random.uniform(0, 0.05, len(events_df))
        features_df['connection_stability'] = np.random.uniform(0.8, 1.0, len(events_df))
        features_df['retry_count'] = np.random.randint(0, 3, len(events_df))
        features_df['timeout_frequency'] = np.random.uniform(0, 0.1, len(events_df))
        features_df['bandwidth_usage'] = np.random.uniform(0.5, 5.0, len(events_df))
        features_df['signal_strength'] = np.random.uniform(-80, -30, len(events_df))

        # Calculated features
        features_df['last_update_interval'] = 5.0  # Fixed for demo
        features_df['value_change_rate'] = 0.1     # Fixed for demo
        features_df['deviation_from_baseline'] = 0.05  # Fixed for demo
        features_df['consecutive_same_values'] = 1      # Fixed for demo
        features_df['signal_to_noise_ratio'] = 10.0    # Fixed for demo
        features_df['calibration_age'] = 30            # Fixed for demo
        features_df['error_frequency_trend'] = 0.05    # Fixed for demo

        # Error count features
        features_df['error_count_last_hour'] = self._calculate_recent_errors(events_df)
        features_df['recent_error_count'] = self._calculate_recent_errors(events_df, hours=24)

        # Target variable
        features_df['is_error'] = (events_df['label'] == 'error').astype(int)
        features_df['error_category'] = events_df.get('error_category', '')
        features_df['severity'] = events_df.get('severity', '')

        return features_df

    def _extract_numeric_values(self, values):
        """Extract numeric values from sensor readings"""
        numeric_values = []
        for value in values:
            if pd.isna(value) or value is None:
                numeric_values.append(0.0)
                continue

            try:
                import re
                match = re.search(r'(\d+\.?\d*)', str(value))
                if match:
                    numeric_values.append(float(match.group(1)))
                else:
                    numeric_values.append(0.0)
            except:
                numeric_values.append(0.0)

        return numeric_values

    def _encode_categorical(self, values, column_name):
        """Encode categorical values"""
        if column_name not in self.label_encoders:
            self.label_encoders[column_name] = LabelEncoder()
            return self.label_encoders[column_name].fit_transform(values.fillna('unknown'))
        else:
            # Handle unseen categories
            unique_values = set(self.label_encoders[column_name].classes_)
            values_filled = values.fillna('unknown')

            # Replace unseen values with 'unknown'
            values_mapped = [v if v in unique_values else 'unknown' for v in values_filled]

            return self.label_encoders[column_name].transform(values_mapped)

    def _calculate_recent_errors(self, events_df, hours=1):
        """Calculate recent error count"""
        # Simplified calculation for demo
        return np.random.randint(0, 5, len(events_df))

class MLTrainingModel:
    """Manages ML model training and evaluation"""

    def __init__(self):
        self.feature_extractor = MLFeatureExtractor()
        self.model = RandomForestClassifier(
            n_estimators=100,
            random_state=42,
            class_weight='balanced'
        )
        self.model_metadata = {}
        self.is_trained = False

    def prepare_training_data(self, events_data: List[Dict]) -> Tuple[pd.DataFrame, np.ndarray]:
        """Prepare training data from events"""
        if not events_data:
            raise ValueError("No training data provided")

        # Convert to DataFrame
        events_df = pd.DataFrame(events_data)

        # Extract features
        features_df = self.feature_extractor.extract_features(events_df)

        if features_df.empty:
            raise ValueError("No features could be extracted from the data")

        # Prepare feature matrix
        X = features_df[self.feature_extractor.feature_columns].fillna(0)
        y = features_df['is_error'].values

        return X, y

    def train_model(self, training_data: List[Dict]) -> Dict[str, Any]:
        """Train the ML model"""
        X, y = self.prepare_training_data(training_data)

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # Scale features
        X_train_scaled = self.feature_extractor.scaler.fit_transform(X_train)
        X_test_scaled = self.feature_extractor.scaler.transform(X_test)

        # Train model
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True

        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)

        # Calculate metrics
        metrics = self._calculate_metrics(y_test, y_pred, y_pred_proba)

        # Feature importance
        feature_importance = dict(zip(
            self.feature_extractor.feature_columns,
            self.model.feature_importances_
        ))

        # Store metadata
        self.model_metadata = {
            'training_timestamp': datetime.now().isoformat(),
            'training_samples': len(X_train),
            'test_samples': len(X_test),
            'features_count': len(self.feature_extractor.feature_columns),
            'model_type': 'RandomForestClassifier',
            'hyperparameters': self.model.get_params(),
            'metrics': metrics,
            'feature_importance': feature_importance
        }

        return self.model_metadata

    def predict(self, event_data: Dict) -> Dict[str, Any]:
        """Predict if an event is likely to be an error"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")

        # Convert single event to DataFrame format
        events_df = pd.DataFrame([event_data])

        # Extract features
        features_df = self.feature_extractor.extract_features(events_df)
        X = features_df[self.feature_extractor.feature_columns].fillna(0)

        # Scale features
        X_scaled = self.feature_extractor.scaler.transform(X)

        # Make prediction
        prediction = self.model.predict(X_scaled)[0]
        prediction_proba = self.model.predict_proba(X_scaled)[0]

        return {
            'is_error_predicted': bool(prediction),
            'error_probability': float(prediction_proba[1]) if len(prediction_proba) > 1 else 0.0,
            'confidence': float(max(prediction_proba)),
            'model_version': self.model_metadata.get('training_timestamp', 'unknown')
        }

    def _calculate_metrics(self, y_true, y_pred, y_pred_proba) -> Dict[str, float]:
        """Calculate model performance metrics"""
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

        metrics = {
            'accuracy': float(accuracy_score(y_true, y_pred)),
            'precision': float(precision_score(y_true, y_pred, average='weighted', zero_division=0)),
            'recall': float(recall_score(y_true, y_pred, average='weighted', zero_division=0)),
            'f1_score': float(f1_score(y_true, y_pred, average='weighted', zero_division=0))
        }

        # Add AUC if binary classification
        if len(np.unique(y_true)) == 2:
            metrics['auc_roc'] = float(roc_auc_score(y_true, y_pred_proba[:, 1]))

        return metrics

    def save_model(self, filepath: str):
        """Save trained model to file"""
        if not self.is_trained:
            raise ValueError("No trained model to save")

        model_data = {
            'model': self.model,
            'feature_extractor': self.feature_extractor,
            'metadata': self.model_metadata
        }

        joblib.dump(model_data, filepath)

    def load_model(self, filepath: str):
        """Load trained model from file"""
        model_data = joblib.load(filepath)

        self.model = model_data['model']
        self.feature_extractor = model_data['feature_extractor']
        self.model_metadata = model_data['metadata']
        self.is_trained = True

    def get_model_summary(self) -> Dict[str, Any]:
        """Get summary of trained model"""
        if not self.is_trained:
            return {'status': 'untrained'}

        return {
            'status': 'trained',
            'metadata': self.model_metadata,
            'feature_count': len(self.feature_extractor.feature_columns),
            'top_features': self._get_top_features(5)
        }

    def _get_top_features(self, n: int = 5) -> List[Tuple[str, float]]:
        """Get top N most important features"""
        if not self.is_trained or 'feature_importance' not in self.model_metadata:
            return []

        importance = self.model_metadata['feature_importance']
        sorted_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)

        return sorted_features[:n]

    def evaluate_data_quality(self, events_data: List[Dict]) -> Dict[str, Any]:
        """Evaluate the quality of training data"""
        if not events_data:
            return {'quality_score': 0, 'issues': ['No data provided']}

        df = pd.DataFrame(events_data)
        issues = []
        quality_metrics = {}

        # Check data completeness
        total_rows = len(df)
        complete_rows = len(df.dropna())
        completeness = complete_rows / total_rows if total_rows > 0 else 0
        quality_metrics['completeness'] = completeness

        if completeness < 0.8:
            issues.append(f"Low data completeness: {completeness:.2%}")

        # Check label balance
        if 'label' in df.columns:
            label_counts = df['label'].value_counts()
            if len(label_counts) > 1:
                balance_ratio = min(label_counts) / max(label_counts)
                quality_metrics['label_balance'] = balance_ratio

                if balance_ratio < 0.1:
                    issues.append(f"Highly imbalanced labels: {balance_ratio:.2%}")

        # Check temporal coverage
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            time_span = (df['timestamp'].max() - df['timestamp'].min()).days
            quality_metrics['temporal_span_days'] = time_span

            if time_span < 7:
                issues.append(f"Limited temporal coverage: {time_span} days")

        # Check feature diversity
        if 'component' in df.columns:
            component_diversity = len(df['component'].unique()) / len(df['component'])
            quality_metrics['component_diversity'] = component_diversity

            if component_diversity < 0.1:
                issues.append("Low component diversity")

        # Calculate overall quality score
        quality_score = np.mean([
            quality_metrics.get('completeness', 0),
            quality_metrics.get('label_balance', 0),
            min(quality_metrics.get('temporal_span_days', 0) / 30, 1),  # Normalize to 30 days
            quality_metrics.get('component_diversity', 0)
        ])

        return {
            'quality_score': quality_score,
            'metrics': quality_metrics,
            'issues': issues,
            'recommendations': self._get_quality_recommendations(issues)
        }

    def _get_quality_recommendations(self, issues: List[str]) -> List[str]:
        """Get recommendations for improving data quality"""
        recommendations = []

        for issue in issues:
            if 'completeness' in issue.lower():
                recommendations.append("Implement better data validation and error handling")
            elif 'imbalanced' in issue.lower():
                recommendations.append("Collect more diverse error samples or use resampling techniques")
            elif 'temporal' in issue.lower():
                recommendations.append("Collect data over a longer period for better temporal patterns")
            elif 'diversity' in issue.lower():
                recommendations.append("Include more components and error types in data collection")

        return recommendations
