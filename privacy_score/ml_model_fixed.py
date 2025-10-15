# Simple ML Model for Privacy Risk Prediction
import numpy as np
from typing import List, Dict, Any

class MLModel:
    """Simple ML model for privacy risk prediction"""
    
    def __init__(self):
        # Simple weights for risk factors (you can enhance this with real ML later)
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
        
    def predict_risk(self, features: np.ndarray) -> float:
        """Predict risk score (0-1)"""
        # Normalize features
        normalized_features = self._normalize_features(features)
        
        # Simple weighted sum
        risk_score = np.dot(normalized_features, self.feature_weights)
        
        # Ensure score is between 0 and 1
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
                
        if not risk_factors:
            risk_factors.append("Low risk profile detected")
            
        return risk_factors
    
    def get_prediction_confidence(self, features: np.ndarray) -> float:
        """Get confidence score for prediction (0-1)"""
        # Simple confidence based on data completeness
        if len(features) >= 8:
            return 0.85
        else:
            return 0.6
    
    def _normalize_features(self, features: np.ndarray) -> np.ndarray:
        """Normalize features to 0-1 range"""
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