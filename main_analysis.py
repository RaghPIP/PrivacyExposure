#!/usr/bin/env python3
"""
Main privacy exposure analysis script with enhanced capabilities.

This script demonstrates the three core functionalities:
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
from privacy_score.ner_extractor import extract
from privacy_score.scoring import analyze_entities, generate_comprehensive_report
from privacy_score.ml_model import train_model_synthetic, load_model
import json
import os
from datetime import datetime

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
    
    # Extract entities
    entities = extract(text)
    
    if not entities:
        return {
            "status": "no_entities",
            "message": "No personal information detected in the text."
        }
    
    if verbose:
        print(f"\n📝 Entities Detected ({len(entities)}):")
        for ent in entities:
            print(f"  • {ent['entity']} ({ent['type']})")
    
    # Ensure ML model exists
    model_path = "data/processed/leak_predictor.pkl"
    if not os.path.exists(model_path):
        if verbose:
            print("\n🤖 Training ML model (first time setup)...")
        os.makedirs("data/processed", exist_ok=True)
        try:
            train_model_synthetic(n=1000, save_path=model_path)
            if verbose:
                print("✅ ML model ready!")
        except Exception as e:
            if verbose:
                print(f"⚠️  ML model training failed: {e}")
    
    # Perform comprehensive analysis
    if verbose:
        print("\n🔬 Analyzing breach data...")
    
    try:
        analysis_result = analyze_entities(entities)
        analysis_result["timestamp"] = datetime.now().isoformat()
        analysis_result["input_text_preview"] = text[:100] + "..." if len(text) > 100 else text
        
        return analysis_result
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Analysis failed: {str(e)}",
            "entities_found": len(entities)
        }

def print_summary_report(analysis_result):
    """Print a concise summary report."""
    
    if analysis_result.get("status") in ["no_entities", "error"]:
        print(f"⚠️  {analysis_result['message']}")
        return
    
    summary = analysis_result["summary"]
    leaked_details = analysis_result["leaked_details"]
    leak_sources = analysis_result["leak_sources"]
    future_risk = analysis_result["future_risk"]
    
    print("\n📊 PRIVACY EXPOSURE SUMMARY")
    print("=" * 40)
    
    # Overall status
    risk_level = summary["overall_risk_level"]
    risk_emoji = {
        "LOW": "🟢",
        "MEDIUM": "🟡", 
        "HIGH": "🔴",
        "CRITICAL": "⚠️"
    }.get(risk_level, "❓")
    
    print(f"\n{risk_emoji} Overall Risk Level: {risk_level}")
    print(f"📈 Rule-based Score: {analysis_result['rule_score']:.1f}")
    print(f"🎯 Confidence: {future_risk['confidence_score']:.1%}")
    
    # Quick stats
    print(f"\n📊 Quick Stats:")
    print(f"  • Entities Analyzed: {summary['total_entities_analyzed']}")
    print(f"  • Breaches Found: {summary['total_breaches_found']}")
    print(f"  • Critical Exposures: {summary['critical_exposures_count']}")
    print(f"  • High-Risk Sources: {summary['high_risk_sources_count']}")
    
    # What was leaked
    if leaked_details["data_types_exposed"]:
        print(f"\n🔓 Top Data Types Exposed:")
        for data_type, count in list(leaked_details["data_types_exposed"].most_common(3)):
            print(f"  • {data_type} ({count}x)")
    
    # Where it was leaked
    if leak_sources["source_categories"]:
        print(f"\n🌐 Breach Source Categories:")
        for category, count in list(leak_sources["source_categories"].most_common(3)):
            print(f"  • {category.replace('_', ' ').title()} ({count})")
    
    # Future risk
    if future_risk["ml_prediction"] and future_risk["ml_prediction"].get("probability"):
        ml_prob = future_risk["ml_prediction"]["probability"]
        print(f"\n🔮 Future Breach Probability: {ml_prob:.1%}")
    
    # Top recommendations
    if future_risk["recommendations"]:
        print(f"\n💡 Top Recommendations:")
        for i, rec in enumerate(future_risk["recommendations"][:3], 1):
            print(f"  {i}. {rec}")
    
    print(f"\n📅 Analysis completed at: {analysis_result.get('timestamp', 'Unknown')}")

def print_detailed_report(analysis_result):
    """Print a comprehensive detailed report."""
    
    if analysis_result.get("status") in ["no_entities", "error"]:
        print(f"⚠️  {analysis_result['message']}")
        return
    
    # Generate and display comprehensive report
    report = generate_comprehensive_report(analysis_result)
    
    print("\n📄 COMPREHENSIVE PRIVACY EXPOSURE REPORT")
    print("=" * 60)
    
    # Executive Summary
    exec_summary = report["executive_summary"]
    print(f"\n🎯 EXECUTIVE SUMMARY")
    print(f"  Overall Risk: {exec_summary['overall_risk_level']}")
    print(f"  Entities Analyzed: {exec_summary['entities_analyzed']}")
    print(f"  Breaches Discovered: {exec_summary['breaches_discovered']}")
    print(f"  Critical Exposures: {exec_summary['critical_exposures']}")
    print(f"  Urgency Level: {exec_summary['recommendation_urgency']}")
    print(f"  Confidence Score: {exec_summary['confidence_score']:.1%}")
    
    # Detailed Findings
    findings = report["detailed_findings"]
    print(f"\n🔍 DETAILED FINDINGS")
    
    if findings["data_types_exposed"]:
        print(f"  Data Types Exposed:")
        for data_type, count in findings["data_types_exposed"].items():
            print(f"    • {data_type}: {count}")
    
    sensitive = findings["sensitive_information"]
    print(f"  Sensitive Information Categories:")
    for category, count in sensitive.items():
        if count > 0:
            print(f"    • {category.replace('_', ' ').title()}: {count}")
    
    if findings["source_categories"]:
        print(f"  Breach Source Categories:")
        for category, count in findings["source_categories"].items():
            print(f"    • {category.replace('_', ' ').title()}: {count}")
    
    # Risk Assessment
    risk_assessment = report["risk_assessment"]
    print(f"\n⚡ RISK ASSESSMENT")
    print(f"  Current Exposure Level: {risk_assessment['current_exposure']['level']}")
    print(f"  Rule-based Score: {risk_assessment['current_exposure']['rule_based_score']:.1f}")
    
    ml_pred = risk_assessment['current_exposure']['ml_prediction']
    if ml_pred and ml_pred.get('probability') is not None:
        print(f"  ML Prediction: {ml_pred['probability']:.1%} future breach probability")
    
    print(f"  Future Risk Timeline:")
    for timeframe, risk in risk_assessment["future_risk_timeline"].items():
        print(f"    • {timeframe.replace('_', ' ').title()}: {risk:.1f}%")
    
    # Recommendations
    recommendations = report["recommendations"]
    print(f"\n💡 RECOMMENDATIONS")
    
    if recommendations["immediate_actions"]:
        print(f"  Immediate Actions:")
        for i, action in enumerate(recommendations["immediate_actions"], 1):
            print(f"    {i}. {action}")
    
    if recommendations["long_term_security"]:
        print(f"  Long-term Security:")
        for i, action in enumerate(recommendations["long_term_security"], 1):
            print(f"    {i}. {action}")

def main():
    parser = argparse.ArgumentParser(
        description="Privacy Exposure Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main_analysis.py "John Doe's email is john@example.com"
  python main_analysis.py --file document.txt --detailed
  python main_analysis.py --interactive --save-results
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
    if args.save_results:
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