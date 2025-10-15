import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import numpy as np
from collections import defaultdict

logger = logging.getLogger(__name__)

class PrivacyScoreCalculator:
    def __init__(self, api_client, ner_extractor, ml_model=None):
        self.api_client = api_client
        self.ner_extractor = ner_extractor
        self.ml_model = ml_model
        
        # Data type severity weights
        self.data_weights = {
            'PERSON': 0.8, 'EMAIL': 0.9, 'PHONE': 0.85, 'SSN': 1.0,
            'CREDIT_CARD': 0.95, 'ADDRESS': 0.7, 'PASSPORT': 1.0,
            'BANK_ACCOUNT': 0.95, 'DATE': 0.4, 'ORG': 0.3
        }

    def calculate_comprehensive_score(self, email: str, personal_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Calculate comprehensive privacy score with detailed analysis."""
        try:
            # 1. Check what details leaked
            breach_details = self._check_leaked_details(email, personal_data)
            
            # 2. Check where data leaked
            leak_locations = self._analyze_leak_locations(breach_details)
            
            # 3. Predict future risks
            future_risk = self._predict_future_risks(email, breach_details, personal_data)
            
            # Calculate overall score
            overall_score = self._calculate_overall_score(breach_details, leak_locations, future_risk)
            
            return {
                'email': email,
                'overall_score': overall_score,
                'risk_level': self._get_risk_level(overall_score),
                'leaked_details': breach_details,
                'leak_locations': leak_locations,
                'future_risk_prediction': future_risk,
                'recommendations': self._generate_recommendations(breach_details, future_risk),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating privacy score: {str(e)}")
            return {
                'email': email,
                'error': str(e),
                'overall_score': 0,
                'risk_level': 'unknown',
                'timestamp': datetime.now().isoformat()
            }

    def _check_leaked_details(self, email: str, personal_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Check what specific details have been leaked."""
        try:
            breach_data = self.api_client.check_breach(email)
            
            leaked_details = {
                'total_breaches': len(breach_data.get('breaches', [])),
                'data_types_exposed': set(),
                'breach_timeline': [],
                'sensitive_data_exposed': []
            }
            
            for breach in breach_data.get('breaches', []):
                breach_info = {
                    'name': breach.get('Name', 'Unknown'),
                    'date': breach.get('BreachDate', 'Unknown'),
                    'data_classes': breach.get('DataClasses', []),
                    'verified': breach.get('IsVerified', False)
                }
                
                leaked_details['breach_timeline'].append(breach_info)
                leaked_details['data_types_exposed'].update(breach_info['data_classes'])
                
                # Check for sensitive data
                sensitive_keywords = ['Passwords', 'Social security', 'Credit cards', 'Phone numbers']
                for data_class in breach_info['data_classes']:
                    if any(keyword in data_class for keyword in sensitive_keywords):
                        leaked_details['sensitive_data_exposed'].append({
                            'type': data_class,
                            'source': breach_info['name'],
                            'date': breach_info['date']
                        })
            
            # Analyze personal data if provided
            if personal_data:
                entities = self.ner_extractor.extract_entities(str(personal_data))
                leaked_details['personal_data_risk'] = self._analyze_personal_data_risk(entities)
            
            leaked_details['data_types_exposed'] = list(leaked_details['data_types_exposed'])
            return leaked_details
            
        except Exception as e:
            logger.error(f"Error checking leaked details: {str(e)}")
            return {'error': str(e), 'total_breaches': 0}

    def _analyze_leak_locations(self, breach_details: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze where data has been leaked."""
        leak_locations = {
            'sources': [],
            'categories': defaultdict(int),
            'risk_by_source': {}
        }
        
        try:
            for breach in breach_details.get('breach_timeline', []):
                source_name = breach['name']
                category = _categorize_breach_source(source_name)
                risk_score = _calculate_severity_score(breach['data_classes'])
                
                leak_locations['categories'][category] += 1
                leak_locations['risk_by_source'][source_name] = {
                    'category': category,
                    'risk_score': risk_score,
                    'verified': breach['verified']
                }
                
                leak_locations['sources'].append({
                    'name': source_name,
                    'category': category,
                    'date': breach['date'],
                    'risk_score': risk_score
                })
            
            leak_locations['categories'] = dict(leak_locations['categories'])
            return leak_locations
            
        except Exception as e:
            logger.error(f"Error analyzing leak locations: {str(e)}")
            return {'error': str(e)}

    def _predict_future_risks(self, email: str, breach_details: Dict[str, Any], 
                            personal_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Predict future leak risks using ML model."""
        try:
            if not self.ml_model:
                return {
                    'ml_available': False,
                    'estimated_risk': 'medium',
                    'risk_factors': ['No ML model available']
                }
            
            features = self._prepare_ml_features(email, breach_details, personal_data)
            risk_score = self.ml_model.predict_risk(features)
            risk_factors = self.ml_model.get_risk_factors(features)
            
            return {
                'ml_available': True,
                'predicted_risk_score': float(risk_score),
                'estimated_risk': self._get_risk_level(risk_score),
                'risk_factors': risk_factors,
                'confidence': self.ml_model.get_prediction_confidence(features)
            }
            
        except Exception as e:
            logger.error(f"Error predicting future risks: {str(e)}")
            return {'ml_available': False, 'error': str(e), 'estimated_risk': 'unknown'}

    def _prepare_ml_features(self, email: str, breach_details: Dict[str, Any], 
                           personal_data: Dict[str, Any] = None) -> np.ndarray:
        """Prepare features for ML model."""
        features = [
            len(email),
            email.count('@'),
            email.count('.'),
            int(any(char.isdigit() for char in email)),
            breach_details.get('total_breaches', 0),
            len(breach_details.get('data_types_exposed', [])),
            len(breach_details.get('sensitive_data_exposed', []))
        ]
        
        # Recent breach indicator
        recent_breaches = 0
        current_year = datetime.now().year
        for breach in breach_details.get('breach_timeline', []):
            try:
                breach_year = int(breach.get('date', '2000')[:4])
                if current_year - breach_year <= 1:
                    recent_breaches += 1
            except:
                pass
        features.append(recent_breaches)
        
        return np.array(features, dtype=float)

    def _calculate_overall_score(self, breach_details: Dict[str, Any], 
                               leak_locations: Dict[str, Any], 
                               future_risk: Dict[str, Any]) -> float:
        """Calculate overall privacy score (0-100, lower is better)."""
        score = 0
        
        # Breach count (0-40 points)
        score += min(breach_details.get('total_breaches', 0) * 5, 40)
        
        # Sensitive data (0-30 points)
        score += min(len(breach_details.get('sensitive_data_exposed', [])) * 10, 30)
        
        # High-risk sources (0-20 points)
        high_risk_sources = sum(1 for source in leak_locations.get('risk_by_source', {}).values() 
                               if source.get('risk_score', 0) > 0.7)
        score += min(high_risk_sources * 5, 20)
        
        # Future risk (0-10 points)
        if future_risk.get('ml_available'):
            score += min(future_risk.get('predicted_risk_score', 0) * 10, 10)
        
        return min(score, 100)

    def _analyze_personal_data_risk(self, entities: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze risk from personal data entities."""
        high_risk_entities = []
        risk_score = 0
        
        for entity in entities:
            entity_type = entity.get('label', 'UNKNOWN')
            weight = self.data_weights.get(entity_type, 0.5)
            
            if weight >= 0.8:
                high_risk_entities.append({
                    'text': entity.get('text', ''),
                    'type': entity_type,
                    'risk_weight': weight
                })
            risk_score += weight
        
        return {
            'entity_count': len(entities),
            'high_risk_entities': high_risk_entities,
            'risk_score': risk_score
        }

    def _get_risk_level(self, score: float) -> str:
        """Convert score to risk level."""
        if score <= 20: return 'low'
        elif score <= 50: return 'medium'
        elif score <= 80: return 'high'
        else: return 'critical'

    def _generate_recommendations(self, breach_details: Dict[str, Any], 
                                future_risk: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if breach_details.get('total_breaches', 0) > 0:
            recommendations.extend([
                "Change passwords for all affected accounts immediately",
                "Enable two-factor authentication on all accounts"
            ])
        
        if breach_details.get('sensitive_data_exposed'):
            recommendations.extend([
                "Monitor credit reports for suspicious activity",
                "Consider identity theft protection services"
            ])
        
        if future_risk.get('predicted_risk_score', 0) > 0.7:
            recommendations.extend([
                "Consider using a different email for sensitive accounts",
                "Regularly audit your online account security"
            ])
        
        return recommendations


def _categorize_breach_source(source_name: str) -> str:
    """Categorize breach source."""
    source_lower = source_name.lower()
    
    categories = {
        'social_media': ['facebook', 'twitter', 'instagram', 'linkedin'],
        'financial': ['bank', 'paypal', 'credit', 'financial'],
        'healthcare': ['health', 'medical', 'hospital'],
        'government': ['gov', 'government', 'irs'],
        'retail': ['store', 'shop', 'amazon', 'ebay'],
        'technology': ['tech', 'google', 'microsoft', 'apple']
    }
    
    for category, keywords in categories.items():
        if any(keyword in source_lower for keyword in keywords):
            return category
    return 'unknown'


def _calculate_severity_score(data_classes: List[str]) -> float:
    """Calculate severity score based on data types."""
    if not data_classes:
        return 0.0
    
    weights = {
        'passwords': 1.0, 'social security': 1.0, 'credit cards': 0.95,
        'phone numbers': 0.7, 'addresses': 0.6, 'dates of birth': 0.8,
        'email addresses': 0.5, 'names': 0.4, 'usernames': 0.3
    }
    
    total_score = 0
    for data_class in data_classes:
        class_lower = data_class.lower()
        score = next((weight for key, weight in weights.items() if key in class_lower), 0.2)
        total_score += score
    
    return min(total_score / len(data_classes), 1.0)