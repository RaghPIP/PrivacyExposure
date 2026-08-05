#!/usr/bin/env python3
"""
Main privacy exposure analysis script with enhanced capabilities.

This script demonstrates the three core functionalities using the updated OOP pipeline:
1. Check what details have been leaked
2. Check where the data has been leaked
3. Predict future leaks using ML model

Usage:
    python main_analysis.py "Your text with PII here"
    python main_analysis.py --file path/to/textfile.txt
    python main_analysis.py --interactive
"""

import sys
import argparse
import json
import os
from datetime import datetime

from privacy_score.api_clients import APIClient
from privacy_score.ner_extractor import NERExtractor
from privacy_score.ml_model_fixed import MLModel
from privacy_score.scoring import PrivacyScoreCalculator

def analyze_text(text, verbose=False):
    """
    Perform comprehensive privacy exposure analysis on the given text.
    
    Args:
        text (str): Text to analyze for PII
        verbose (bool): Whether to show detailed output
    
    Returns:
        dict: Complete analysis results
    """
    if verbose:
        print("🔍 Starting Privacy Exposure Analysis...")
        print("=" * 50)
    
    # Initialize components
    if verbose:
        print("📡 Initializing API client, NER extractor, and ML model...")
    api_client = APIClient()
    ner_extractor = NERExtractor()
    ml_model = MLModel()
    calculator = PrivacyScoreCalculator(api_client, ner_extractor, ml_model)
    
    # Extract entities
    if verbose:
        print("📝 Extracting personal entities from input text...")
    entities = ner_extractor.extract_entities(text)
    
    if not entities:
        return {
            "error": "No personal information detected in the text."
        }
    
    if verbose:
        print(f"📝 Entities Detected ({len(entities)}):")
        for ent in entities:
            print(f"  • {ent['text']} ({ent['label']})")
    
    # Find the first email address in the extracted entities to query the API
    email = next((ent['text'] for ent in entities if ent['label'] == 'EMAIL'), 'analysis@example.com')
    
    if verbose:
        print(f"🔬 Querying breach database and calculating score for target: {email}")
        
    try:
        personal_data = {
            'text': text,
            'entities': entities
        }
        
        result = calculator.calculate_comprehensive_score(email, personal_data)
        result["timestamp"] = datetime.now().isoformat()
        result["input_text_preview"] = text[:100] + "..." if len(text) > 100 else text
        return result
        
    except Exception as e:
        return {
            "error": f"Analysis failed: {str(e)}",
            "entities_found": len(entities)
        }

def print_summary_report(result):
    """Print a concise summary report."""
    if "error" in result:
        print(f"⚠️  {result['error']}")
        return
        
    print("\n📊 PRIVACY EXPOSURE SUMMARY")
    print("=" * 40)
    
    # Overall status
    risk_level = result["risk_level"].upper()
    risk_emoji = {
        "LOW": "🟢",
        "MEDIUM": "🟡", 
        "HIGH": "🔴",
        "CRITICAL": "⚠️"
    }.get(risk_level, "❓")
    
    print(f"\n{risk_emoji} Overall Risk Level: {risk_level}")
    print(f"📈 Privacy Exposure Score: {result['overall_score']:.1f}/100 (lower is better)")
    
    # Quick stats
    leaked = result['leaked_details']
    locations = result['leak_locations']
    future = result['future_risk_prediction']
    
    print(f"\n📊 Quick Stats:")
    print(f"  • Total Breaches Found: {leaked.get('total_breaches', 0)}")
    print(f"  • Exposed Data Types: {len(leaked.get('data_types_exposed', []))}")
    print(f"  • Sensitive Fields Leaked: {len(leaked.get('sensitive_data_exposed', []))}")
    
    # Top data types
    if leaked.get("data_types_exposed"):
        print(f"\n🔓 Exposed Data Types:")
        for dt in list(leaked["data_types_exposed"])[:3]:
            print(f"  • {dt}")
            
    # Breach locations
    if locations.get("categories"):
        print(f"\n🌐 Breach Source Categories:")
        for cat, count in list(locations["categories"].items())[:3]:
            print(f"  • {cat.replace('_', ' ').title()} ({count})")
            
    # Future Risk
    if future.get("ml_available"):
        print(f"\n🔮 Future Breach Risk: {future.get('predicted_risk_score', 0.0) * 100:.1f}%")
        print(f"🎯 Prediction Confidence: {future.get('confidence', 0.0) * 100:.1f}%")
        if future.get("risk_factors"):
            print("🚨 Core Risk Factors:")
            for rf in future["risk_factors"]:
                print(f"  • {rf}")
                
    # Recommendations
    if result.get("recommendations"):
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(result["recommendations"][:3], 1):
            print(f"  {i}. {rec}")
            
    print(f"\n📅 Analysis completed at: {result.get('timestamp', 'Unknown')}")

def print_detailed_report(result):
    """Print a comprehensive detailed report."""
    if "error" in result:
        print(f"⚠️  {result['error']}")
        return
        
    print("\n📄 COMPREHENSIVE PRIVACY EXPOSURE REPORT")
    print("=" * 60)
    
    # Executive Summary
    print(f"\n🎯 EXECUTIVE SUMMARY")
    print(f"  Target Email: {result['email']}")
    print(f"  Overall Risk Level: {result['risk_level'].upper()}")
    print(f"  Overall Score: {result['overall_score']:.1f}/100")
    
    leaked = result['leaked_details']
    locations = result['leak_locations']
    future = result['future_risk_prediction']
    
    print(f"  Breaches Discovered: {leaked.get('total_breaches', 0)}")
    print(f"  Sensitive Fields Leaked: {len(leaked.get('sensitive_data_exposed', []))}")
    print(f"  Confidence Score: {future.get('confidence', 0.0):.1%}")
    
    # Detailed Findings
    print(f"\n🔍 DETAILED FINDINGS")
    if leaked.get("data_types_exposed"):
        print(f"  Data Types Exposed:")
        for dt in leaked["data_types_exposed"]:
            print(f"    • {dt}")
            
    if leaked.get("sensitive_data_exposed"):
        print(f"  Sensitive Exposures:")
        for item in leaked["sensitive_data_exposed"]:
            print(f"    • [!] {item['type']} leaked in {item['source']} ({item['date']})")
            
    if locations.get("categories"):
        print(f"  Breach Source Categories:")
        for cat, count in locations["categories"].items():
            print(f"    • {cat.replace('_', ' ').title()}: {count}")
            
    if locations.get("sources"):
        print(f"  Breach Locations:")
        for src in locations["sources"][:10]: # limit to top 10
            print(f"    • {src['name']} ({src['category']}) - Date: {src['date']}, Risk Score: {src['risk_score']:.2f}")
            
    # Risk Assessment
    print(f"\n⚡ RISK ASSESSMENT")
    print(f"  Current Exposure Level: {result['risk_level'].upper()}")
    if future.get("ml_available"):
        print(f"  ML Predicted Future Risk Probability: {future.get('predicted_risk_score', 0.0):.1%}")
        if future.get("risk_factors"):
            print("  Core Risk Factors:")
            for rf in future["risk_factors"]:
                print(f"    • {rf}")
                
    # Recommendations
    if result.get("recommendations"):
        print(f"\n💡 RECOMMENDATIONS")
        for i, rec in enumerate(result["recommendations"], 1):
            print(f"    {i}. {rec}")

def main():
    parser = argparse.ArgumentParser(
        description="Privacy Exposure Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main_analysis.py "John Doe's email is john@example.com"
  python main_analysis.py --file document.txt --detailed
  python main_analysis.py --interactive --save-results results.json
        """
    )
    
    parser.add_argument("text", nargs="?", help="Text to analyze (if not using --file or --interactive)")
    parser.add_argument("--file", "-f", help="Path to text file to analyze")
    parser.add_argument("--interactive", "-i", action="store_true", help="Interactive mode")
    parser.add_argument("--detailed", "-d", action="store_true", help="Show detailed report")
    parser.add_argument("--save-results", "-s", help="Save results to JSON file")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Get input text
    text = None
    
    if args.interactive:
        print("🔍 Privacy Exposure Analysis Tool - Interactive Mode")
        print("Enter text to analyze (press Ctrl+D or Ctrl+Z when done):")
        print("-" * 50)
        try:
            text = sys.stdin.read()
        except KeyboardInterrupt:
            print("\n❌ Analysis cancelled.")
            return
    elif args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                text = f.read()
        except FileNotFoundError:
            print(f"❌ File not found: {args.file}")
            return
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return
    elif args.text:
        text = args.text
    else:
        parser.print_help()
        return
    
    if not text or not text.strip():
        print("❌ No text provided for analysis.")
        return
    
    # Perform analysis
    result = analyze_text(text, verbose=args.verbose)
    
    # Display results
    if args.detailed:
        print_detailed_report(result)
    else:
        print_summary_report(result)
    
    # Save results if requested
    if args.save_results and "error" not in result:
        try:
            # Handle datetime serialization
            def json_serial(obj):
                if hasattr(obj, 'isoformat'):
                    return obj.isoformat()
                raise TypeError(f"Type {type(obj)} not serializable")
            
            with open(args.save_results, 'w') as f:
                json.dump(result, f, indent=2, default=json_serial)
            print(f"\n💾 Results saved to: {args.save_results}")
        except Exception as e:
            print(f"❌ Failed to save results: {e}")

if __name__ == "__main__":
    main()