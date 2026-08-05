#!/usr/bin/env python3
"""
Simple example script to run the Privacy Exposure Analysis System

This script demonstrates how to:
1. Check what details have been leaked
2. Check where the data has been leaked  
3. Predict future leaks using ML model
"""

from privacy_score.api_clients import APIClient
from privacy_score.ner_extractor import NERExtractor
from privacy_score.ml_model_fixed import MLModel
from privacy_score.scoring import PrivacyScoreCalculator
import json

def main():
    print("🔍 Privacy Exposure Analysis System")
    print("=" * 50)
    
    # Initialize components
    print("📡 Initializing API client...")
    api_client = APIClient()
    
    print("🧠 Initializing NER extractor...")
    ner_extractor = NERExtractor()
    
    print("🤖 Initializing ML model...")
    ml_model = MLModel()
    
    print("⚙️  Initializing privacy calculator...")
    calculator = PrivacyScoreCalculator(api_client, ner_extractor, ml_model)
    
    # Example email to check
    email = "test@example.com"
    
    # Example personal data
    personal_data = {
        "name": "John Doe",
        "phone": "555-123-4567",
        "address": "123 Main St, New York, NY"
    }
    
    print(f"\n🔍 Analyzing privacy exposure for: {email}")
    print("-" * 50)
    
    # Run comprehensive analysis
    result = calculator.calculate_comprehensive_score(email, personal_data)
    
    # Display results
    print(f"📊 Overall Privacy Score: {result['overall_score']}/100")
    print(f"⚠️  Risk Level: {result['risk_level'].upper()}")
    
    print(f"\n📋 Leaked Details:")
    leaked = result['leaked_details']
    print(f"   • Total breaches: {leaked.get('total_breaches', 0)}")
    print(f"   • Data types exposed: {len(leaked.get('data_types_exposed', []))}")
    print(f"   • Sensitive data exposed: {len(leaked.get('sensitive_data_exposed', []))}")
    
    print(f"\n🌍 Leak Locations:")
    locations = result['leak_locations']
    print(f"   • Number of sources: {len(locations.get('sources', []))}")
    print(f"   • Categories affected: {list(locations.get('categories', {}).keys())}")
    
    print(f"\n🔮 Future Risk Prediction:")
    future = result['future_risk_prediction']
    print(f"   • ML prediction available: {future.get('ml_available', False)}")
    print(f"   • Estimated risk: {future.get('estimated_risk', 'unknown')}")
    
    print(f"\n💡 Recommendations:")
    for i, rec in enumerate(result.get('recommendations', []), 1):
        print(f"   {i}. {rec}")
    
    print(f"\n📄 Full results saved to: privacy_analysis_result.json")
    
    # Save full results
    with open('privacy_analysis_result.json', 'w') as f:
        json.dump(result, f, indent=2, default=str)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Make sure all components are properly set up!")