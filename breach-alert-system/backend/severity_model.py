"""
AI Severity Scoring Model using GradientBoostingClassifier
Trains on synthetic breach data to predict severity levels
"""
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from typing import List, Tuple, Dict
import os
from datetime import datetime

class SeverityModel:
    def __init__(self, model_path: str = 'severity_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self.data_class_mapping = {
            'Passwords': 0,
            'Financial': 1,
            'Email': 2,
            'Phone': 3,
            'SSN': 4,
            'Address': 5,
            'Medical': 6
        }
        self.severity_labels = {0: 'Low', 1: 'Medium', 2: 'High', 3: 'Critical'}
        self.load_model()

    def generate_synthetic_data(self, n_samples: int = 500) -> pd.DataFrame:
        """Generate synthetic training data for breach severity prediction"""
        np.random.seed(42)
        
        data = []
        for _ in range(n_samples):
            # Random data classes exposed
            num_classes = np.random.randint(1, 5)
            data_classes = np.random.choice(list(self.data_class_mapping.keys()), num_classes, replace=False)
            
            # Number of records exposed (log-normal distribution)
            num_records = int(np.random.lognormal(mean=6, sigma=2))
            
            # Source type: public=0, forum=1, darkweb=2
            source_type = np.random.choice([0, 1, 2], p=[0.5, 0.3, 0.2])
            
            # Days since breach (0-365)
            days_since = np.random.randint(0, 365)
            
            # Determine severity based on rules
            base_score = 1  # Start at Low
            
            # Apply scoring rules
            if 'Passwords' in data_classes:
                base_score += 3
            if 'Financial' in data_classes:
                base_score += 2
            if 'Email' in data_classes and len(data_classes) == 1:
                base_score += 1
            if 'SSN' in data_classes or 'Medical' in data_classes:
                base_score += 3
            if source_type == 2:  # darkweb
                base_score += 1
            if num_records > 1000000:
                base_score += 1
            if days_since < 7:
                base_score += 1
            
            # Clamp to 0-3
            severity = min(3, max(0, base_score - 1))
            
            data.append({
                'Passwords': 1 if 'Passwords' in data_classes else 0,
                'Financial': 1 if 'Financial' in data_classes else 0,
                'Email': 1 if 'Email' in data_classes else 0,
                'Phone': 1 if 'Phone' in data_classes else 0,
                'SSN': 1 if 'SSN' in data_classes else 0,
                'Address': 1 if 'Address' in data_classes else 0,
                'Medical': 1 if 'Medical' in data_classes else 0,
                'num_records_exposed': num_records,
                'source_type': source_type,
                'days_since_breach': days_since,
                'severity': severity
            })
        
        return pd.DataFrame(data)

    def train_and_save(self, path: str = None):
        """Train the model on synthetic data and save to disk"""
        if path:
            self.model_path = path
        
        # Generate synthetic data
        df = self.generate_synthetic_data(500)
        
        # Split features and target
        feature_columns = ['Passwords', 'Financial', 'Email', 'Phone', 'SSN', 'Address', 'Medical', 
                          'num_records_exposed', 'source_type', 'days_since_breach']
        X = df[feature_columns]
        y = df['severity']
        
        # Scale features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42)
        
        # Train GradientBoostingClassifier
        self.model = GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=3,
            random_state=42
        )
        self.model.fit(X_train, y_train)
        
        # Evaluate
        train_score = self.model.score(X_train, y_train)
        test_score = self.model.score(X_test, y_test)
        print(f"Model trained. Train accuracy: {train_score:.3f}, Test accuracy: {test_score:.3f}")
        
        # Save model and scaler
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'data_class_mapping': self.data_class_mapping,
            'severity_labels': self.severity_labels
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to {self.model_path}")

    def load_model(self):
        """Load model from disk or train if not found"""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    model_data = pickle.load(f)
                self.model = model_data['model']
                self.scaler = model_data['scaler']
                self.data_class_mapping = model_data['data_class_mapping']
                self.severity_labels = model_data['severity_labels']
                print(f"Model loaded from {self.model_path}")
            except Exception as e:
                print(f"Error loading model: {e}. Training new model...")
                self.train_and_save()
        else:
            print(f"Model file not found at {self.model_path}. Training new model...")
            self.train_and_save()

    def predict(self, data_classes: List[str], num_records_exposed: int, 
                source_type: int, days_since_breach: int) -> Tuple[float, str]:
        """
        Predict severity score and label for a breach
        
        Args:
            data_classes: List of data types exposed (e.g., ['Passwords', 'Email'])
            num_records_exposed: Number of records exposed
            source_type: 0=public, 1=forum, 2=darkweb
            days_since_breach: Days since the breach occurred
        
        Returns:
            Tuple of (score: float 1-10, label: str 'Low'|'Medium'|'High'|'Critical')
        """
        if self.model is None or self.scaler is None:
            self.load_model()
        
        # Encode data classes as binary features
        features = {
            'Passwords': 1 if 'Passwords' in data_classes else 0,
            'Financial': 1 if 'Financial' in data_classes else 0,
            'Email': 1 if 'Email' in data_classes else 0,
            'Phone': 1 if 'Phone' in data_classes else 0,
            'SSN': 1 if 'SSN' in data_classes else 0,
            'Address': 1 if 'Address' in data_classes else 0,
            'Medical': 1 if 'Medical' in data_classes else 0,
            'num_records_exposed': num_records_exposed,
            'source_type': source_type,
            'days_since_breach': days_since_breach
        }
        
        # Convert to array and scale
        feature_order = ['Passwords', 'Financial', 'Email', 'Phone', 'SSN', 'Address', 'Medical',
                        'num_records_exposed', 'source_type', 'days_since_breach']
        X = np.array([features[col] for col in feature_order]).reshape(1, -1)
        X_scaled = self.scaler.transform(X)
        
        # Predict
        prediction = self.model.predict(X_scaled)[0]
        probabilities = self.model.predict_proba(X_scaled)[0]
        
        # Map to label
        label = self.severity_labels[prediction]
        
        # Calculate score (1-10) based on probability and class
        base_score = (prediction + 1) * 2.5  # Maps 0->2.5, 1->5, 2->7.5, 3->10
        confidence = probabilities[prediction]
        score = min(10, max(1, base_score * confidence))
        
        return round(score, 1), label

    def get_mitigation_actions(self, severity: str, data_classes: List[str]) -> List[str]:
        """Get recommended mitigation actions based on severity and data types"""
        actions = []
        
        if severity == 'Critical':
            actions.extend([
                "Immediately change all passwords on affected accounts",
                "Enable Two-Factor Authentication (2FA) everywhere",
                "Contact financial institutions to freeze accounts if financial data exposed",
                "Report to CERT-In (https://cert-in.org.in)",
                "Monitor credit reports for suspicious activity"
            ])
        elif severity == 'High':
            actions.extend([
                "Change passwords on affected accounts immediately",
                "Enable Two-Factor Authentication (2FA)",
                "Review account activity for unauthorized access",
                "Consider freezing credit if financial data exposed"
            ])
        elif severity == 'Medium':
            actions.extend([
                "Change passwords on affected accounts",
                "Enable Two-Factor Authentication (2FA) where available",
                "Monitor accounts for unusual activity"
            ])
        else:  # Low
            actions.extend([
                "Update passwords on affected accounts",
                "Review security settings"
            ])
        
        # Add specific actions based on data types
        if 'Passwords' in data_classes:
            actions.append("Use a password manager to generate strong, unique passwords")
        if 'Email' in data_classes:
            actions.append("Check email forwarding rules and filter settings")
        if 'Financial' in data_classes:
            actions.append("Set up transaction alerts with your bank")
        if 'SSN' in data_classes:
            actions.append("Consider placing a fraud alert with credit bureaus")
        
        return list(dict.fromkeys(actions))  # Remove duplicates while preserving order


# Global instance
severity_model = SeverityModel()
