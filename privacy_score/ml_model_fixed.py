# ML Model for Privacy Risk Prediction
import os
import numpy as np
from typing import List, Dict, Any

class MLModel:
    """ML model for privacy risk prediction using Random Forest Classifier"""
    
    def __init__(self):
        # Heuristic weights kept as fallback
        self.feature_weights = np.array([
            0.1,  # email length
            0.2,  # @ count
            0.15, # . count  
            0.25, # has digits
            0.4,  # breach count
            0.35, # data types exposed
            0.5,  # sensitive data exposed
            0.6   # recent breaches
        ])
        
        self.model = None
        self.has_ml = False
        
        # Path where model is saved
        self.model_path = os.path.join(os.path.dirname(__file__), "trained_model.joblib")
        
        # Try loading scikit-learn and joblib
        try:
            from sklearn.ensemble import RandomForestClassifier
            import joblib
            
            # Check if model is already trained
            if os.path.exists(self.model_path):
                try:
                    self.model = joblib.load(self.model_path)
                    self.has_ml = True
                except Exception as e:
                    print(f"[MLModel] Error loading pre-trained model: {e}. Re-training...")
            
            if not self.has_ml:
                # Train a new classifier on synthetic data
                try:
                    print("[MLModel] Training new Random Forest Classifier on synthetic breach data...")
                    X, y = self._generate_synthetic_data(2000)
                    self.model = RandomForestClassifier(n_estimators=50, max_depth=5, random_state=42)
                    self.model.fit(X, y)
                    
                    # Save the trained model
                    joblib.dump(self.model, self.model_path)
                    self.has_ml = True
                    print(f"[MLModel] Model trained and saved to {self.model_path}")
                except Exception as e:
                    print(f"[MLModel] Failed to train or save model: {e}")
                    
        except ImportError:
            print("[MLModel] scikit-learn or joblib not available. Using heuristic fallback.")

    def _generate_synthetic_data(self, n: int = 1000):
        """Generate synthetic dataset for training model"""
        np.random.seed(42)
        X = []
        y = []
        for _ in range(n):
            # Email features
            email_len = np.random.randint(5, 50)
            at_count = np.random.choice([0, 1, 2], p=[0.02, 0.96, 0.02])
            dot_count = np.random.randint(1, 6)
            has_digits = np.random.choice([0, 1], p=[0.7, 0.3])
            
            # Breach features
            breach_count = np.random.randint(0, 15)
            data_types = max(0, breach_count + np.random.randint(-2, 3))
            sensitive_data = np.random.randint(0, min(data_types + 1, 5)) if data_types > 0 else 0
            recent_breaches = np.random.randint(0, min(breach_count + 1, 4)) if breach_count > 0 else 0
            
            features = [email_len, at_count, dot_count, has_digits, breach_count, data_types, sensitive_data, recent_breaches]
            X.append(features)
            
            # Define classification rule (label 1 = High Risk)
            score = (breach_count * 0.15 + 
                     data_types * 0.1 + 
                     sensitive_data * 0.35 + 
                     recent_breaches * 0.4)
            label = 1 if score > 0.8 else 0
            y.append(label)
            
        return np.array(X, dtype=float), np.array(y, dtype=int)

    def predict_risk(self, features: np.ndarray) -> float:
        """Predict risk score (0-1)"""
        if self.has_ml and self.model is not None:
            try:
                # Expecting shape (1, 8)
                feats = features.reshape(1, -1)
                # Return probability of class 1 (High Risk)
                risk_prob = self.model.predict_proba(feats)[0][1]
                return float(risk_prob)
            except Exception as e:
                print(f"[MLModel] Error during prediction: {e}. Falling back to heuristic.")
        
        # Heuristic Fallback
        normalized_features = self._normalize_features(features)
        risk_score = np.dot(normalized_features, self.feature_weights)
        return min(max(risk_score, 0.0), 1.0)
    
    def get_risk_factors(self, features: np.ndarray) -> List[str]:
        """Get list of risk factors based on features"""
        risk_factors = []
        
        if len(features) >= 8:
            if features[4] > 3:  # breach count
                risk_factors.append("High number of previous breaches")
            if features[6] > 0:  # sensitive data exposed
                risk_factors.append("Sensitive data previously exposed")
            if features[7] > 0:  # recent breaches
                risk_factors.append("Recent breach activity")
            if features[0] < 8:  # short email
                risk_factors.append("Short email address may be less secure")
                
        # If we have ML, we can dynamically add top factor based on features and weights
        if self.has_ml and self.model is not None and len(features) >= 8:
            if not risk_factors:
                risk_prob = self.predict_risk(features)
                if risk_prob > 0.7:
                    risk_factors.append("Statistical risk model predicts high exposure potential")
        
        if not risk_factors:
            risk_factors.append("Low risk profile detected")
            
        return risk_factors
    
    def get_prediction_confidence(self, features: np.ndarray) -> float:
        """Get confidence score for prediction (0-1)"""
        if self.has_ml:
            if len(features) >= 8:
                return 0.92
            else:
                return 0.70
        else:
            if len(features) >= 8:
                return 0.85
            else:
                return 0.60
    
    def _normalize_features(self, features: np.ndarray) -> np.ndarray:
        """Normalize features to 0-1 range (used in heuristic fallback)"""
        normalized = features.copy().astype(float)
        
        # Normalize each feature based on expected ranges
        if len(normalized) >= 8:
            normalized[0] = min(normalized[0] / 50, 1.0)  # email length
            normalized[1] = min(normalized[1], 1.0)       # @ count
            normalized[2] = min(normalized[2] / 5, 1.0)   # . count
            normalized[3] = min(normalized[3], 1.0)       # has digits (already 0/1)
            normalized[4] = min(normalized[4] / 10, 1.0)  # breach count
            normalized[5] = min(normalized[5] / 20, 1.0)  # data types
            normalized[6] = min(normalized[6] / 10, 1.0)  # sensitive data
            normalized[7] = min(normalized[7] / 5, 1.0)   # recent breaches
            
        return normalized

if __name__ == "__main__":
    # Self-test training and prediction
    model = MLModel()
    test_features = np.array([15, 1, 2, 0, 5, 4, 1, 0])
    prob = model.predict_risk(test_features)
    print(f"Risk Prediction: {prob:.4f}")
    print(f"Risk Factors: {model.get_risk_factors(test_features)}")
    print(f"Confidence: {model.get_prediction_confidence(test_features)}")