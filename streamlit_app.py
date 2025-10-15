#!/usr/bin/env python3
"""
Professional Streamlit UI for Privacy Exposure Analysis System
Integrates all privacy analysis components with a modern, professional interface.
"""

import streamlit as st
import json
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from privacy_score.api_clients import APIClient
from privacy_score.ner_extractor import NERExtractor
from privacy_score.ml_model_fixed import MLModel
from privacy_score.scoring import PrivacyScoreCalculator

# Page configuration
st.set_page_config(
    page_title="Privacy Exposure Analyzer",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    /* Global text color improvements */
    .stApp {
        color: #ffffff;
    }
    
    .stMarkdown {
        color: #ffffff;
    }
    
    .stText {
        color: #ffffff;
    }
    
    /* Main content area */
    .main .block-container {
        color: #ffffff;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
    }
    
    /* Regular text */
    p, div, span {
        color: #ffffff !important;
    }
    
    /* Sidebar text */
    .css-1d391kg {
        color: #ffffff !important;
    }
    
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #ffffff !important;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #ffffff !important;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-bottom: 2px solid #667eea;
        padding-bottom: 0.5rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .risk-low {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    }
    
    .risk-medium {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    }
    
    .risk-high {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    }
    
    .risk-critical {
        background: linear-gradient(135deg, #7c2d12 0%, #991b1b 100%);
    }
    
    .info-box {
        background: #000000;
        border-left: 4px solid #3b82f6;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
    
    .warning-box {
        background: #000000;
        border-left: 4px solid #f59e0b;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
    
    .success-box {
        background: #000000;
        border-left: 4px solid #10b981;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 8px 8px 0;
    }
    
    .stTextInput > div > div > input {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
    }
    
    .stTextArea > div > div > textarea {
        border-radius: 8px;
        border: 2px solid #e5e7eb;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Dark theme improvements */
    .stApp > header {
        background-color: #1a1a1a;
    }
    
    .stApp > div {
        background-color: #0e1117;
    }
    
    /* Input fields */
    .stTextInput > div > div > input {
        background-color: #262730;
        color: #ffffff;
        border: 2px solid #667eea;
    }
    
    .stTextArea > div > div > textarea {
        background-color: #262730;
        color: #ffffff;
        border: 2px solid #667eea;
    }
    
    /* Select boxes */
    .stSelectbox > div > div {
        background-color: #262730;
        color: #ffffff;
    }
    
    /* Radio buttons */
    .stRadio > div {
        background-color: #262730;
        color: #ffffff;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #262730;
        color: #ffffff;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #1a1a1a;
    }
    
    /* Better contrast for all text elements */
    .stMarkdown p, .stMarkdown div, .stMarkdown span {
        color: #ffffff !important;
    }
    
    /* Code blocks */
    .stCode {
        background-color: #262730;
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

def initialize_components():
    """Initialize all privacy analysis components."""
    if 'api_client' not in st.session_state:
        st.session_state.api_client = APIClient()
    if 'ner_extractor' not in st.session_state:
        st.session_state.ner_extractor = NERExtractor()
    if 'ml_model' not in st.session_state:
        st.session_state.ml_model = MLModel()
    if 'calculator' not in st.session_state:
        st.session_state.calculator = PrivacyScoreCalculator(
            st.session_state.api_client,
            st.session_state.ner_extractor,
            st.session_state.ml_model
        )

def get_risk_color_class(risk_level):
    """Get CSS class for risk level."""
    risk_classes = {
        'low': 'risk-low',
        'medium': 'risk-medium', 
        'high': 'risk-high',
        'critical': 'risk-critical'
    }
    return risk_classes.get(risk_level.lower(), 'risk-medium')

def display_overview_metrics(result):
    """Display overview metrics in a professional layout."""
    st.markdown('<div class="sub-header">📊 Privacy Exposure Overview</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        risk_class = get_risk_color_class(result['risk_level'])
        st.markdown(f"""
        <div class="metric-card {risk_class}">
            <h3>Risk Level</h3>
            <h2>{result['risk_level'].upper()}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <h3>Overall Score</h3>
            <h2>{result['overall_score']}/100</h2>
            <p>Lower is better</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        total_breaches = result['leaked_details'].get('total_breaches', 0)
        st.markdown(f"""
        <div class="metric-card">
            <h3>Total Breaches</h3>
            <h2>{total_breaches}</h2>
            <p>Data exposures found</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        data_types = len(result['leaked_details'].get('data_types_exposed', []))
        st.markdown(f"""
        <div class="metric-card">
            <h3>Data Types</h3>
            <h2>{data_types}</h2>
            <p>Types of data exposed</p>
        </div>
        """, unsafe_allow_html=True)

def display_leaked_details(result):
    """Display detailed information about leaked data."""
    st.markdown('<div class="sub-header">🔓 What Details Have Been Leaked</div>', unsafe_allow_html=True)
    
    leaked_details = result['leaked_details']
    
    if leaked_details.get('total_breaches', 0) == 0:
        st.markdown("""
        <div class="success-box">
            <h4>✅ No Breaches Found</h4>
            <p>Great news! No data breaches were found for the provided information.</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Data types exposed
    if leaked_details.get('data_types_exposed'):
        st.markdown("**Data Types Exposed:**")
        for i, data_type in enumerate(leaked_details['data_types_exposed'], 1):
            risk_level = 'High' if 'password' in data_type.lower() or 'ssn' in data_type.lower() or 'credit' in data_type.lower() else 'Medium' if 'email' in data_type.lower() or 'phone' in data_type.lower() else 'Low'
            risk_color = '🔴' if risk_level == 'High' else '🟡' if risk_level == 'Medium' else '🟢'
            st.markdown(f"{i}. {risk_color} **{data_type}** ({risk_level} Risk)")
    
    # Sensitive data exposed
    if leaked_details.get('sensitive_data_exposed'):
        st.markdown("**Sensitive Data Exposed:**")
        for sensitive in leaked_details['sensitive_data_exposed']:
            st.markdown(f"""
            <div class="warning-box">
                <strong>⚠️ {sensitive['type']}</strong><br>
                Source: {sensitive['source']}<br>
                Date: {sensitive['date']}
            </div>
            """, unsafe_allow_html=True)
    
    # Breach timeline
    if leaked_details.get('breach_timeline'):
        st.markdown("**Breach Timeline:**")
        for i, breach in enumerate(leaked_details['breach_timeline'], 1):
            verified_icon = '✅' if breach['verified'] else '❓'
            st.markdown(f"""
            **{i}. {breach['name']}** {verified_icon}
            - **Date:** {breach['date']}
            - **Data Classes:** {', '.join(breach['data_classes'])}
            - **Verified:** {'Yes' if breach['verified'] else 'No'}
            """)

def display_leak_locations(result):
    """Display information about where data has been leaked."""
    st.markdown('<div class="sub-header">🌍 Where Data Has Been Leaked</div>', unsafe_allow_html=True)
    
    leak_locations = result['leak_locations']
    
    if not leak_locations.get('sources'):
        st.markdown("""
        <div class="info-box">
            <h4>ℹ️ No Leak Sources Found</h4>
            <p>No specific leak sources were identified.</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Source categories chart
    if leak_locations.get('categories'):
        categories = leak_locations['categories']
        if categories:
            fig = px.pie(
                values=list(categories.values()),
                names=list(categories.keys()),
                title="Breach Sources by Category",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
    
    # High-risk sources
    if leak_locations.get('risk_by_source'):
        st.markdown("**Source Risk Analysis:**")
        for source, info in leak_locations['risk_by_source'].items():
            risk_score = info['risk_score']
            risk_icon = '🔴' if risk_score > 0.7 else '🟡' if risk_score > 0.4 else '🟢'
            verified_icon = '✅' if info['verified'] else '❓'
            st.markdown(f"""
            **{source}** {risk_icon} {verified_icon}
            - **Category:** {info['category'].replace('_', ' ').title()}
            - **Risk Score:** {risk_score:.2f}
            - **Verified:** {'Yes' if info['verified'] else 'No'}
            """)

def display_future_risk(result):
    """Display future risk predictions."""
    st.markdown('<div class="sub-header">🔮 Future Risk Prediction</div>', unsafe_allow_html=True)
    
    future_risk = result['future_risk_prediction']
    
    if not future_risk.get('ml_available', False):
        st.markdown("""
        <div class="info-box">
            <h4>ℹ️ ML Prediction Unavailable</h4>
            <p>Machine learning prediction is not available at this time.</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk prediction gauge
        predicted_score = future_risk.get('predicted_risk_score', 0)
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = predicted_score * 100,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Future Breach Risk (%)"},
            delta = {'reference': 50},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 25], 'color': "lightgreen"},
                    {'range': [25, 50], 'color': "yellow"},
                    {'range': [50, 75], 'color': "orange"},
                    {'range': [75, 100], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Risk factors
        st.markdown("**Risk Factors:**")
        risk_factors = future_risk.get('risk_factors', [])
        if risk_factors:
            for factor in risk_factors:
                st.markdown(f"• {factor}")
        else:
            st.markdown("No specific risk factors identified.")
        
        # Confidence score
        confidence = future_risk.get('confidence', 0)
        st.markdown(f"**Confidence Score:** {confidence:.1%}")

def display_recommendations(result):
    """Display actionable recommendations."""
    st.markdown('<div class="sub-header">💡 Recommendations</div>', unsafe_allow_html=True)
    
    recommendations = result.get('recommendations', [])
    
    if not recommendations:
        st.markdown("""
        <div class="success-box">
            <h4>✅ No Immediate Actions Required</h4>
            <p>Your privacy exposure appears to be minimal. Continue following good security practices.</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    for i, rec in enumerate(recommendations, 1):
        st.markdown(f"""
        <div class="info-box">
            <strong>{i}. {rec}</strong>
        </div>
        """, unsafe_allow_html=True)

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🔒 Privacy Exposure Analyzer</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #6b7280;">
            Comprehensive privacy risk assessment and breach analysis system
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize components
    initialize_components()
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🔧 Analysis Options")
        
        analysis_type = st.radio(
            "Choose Analysis Type:",
            ["Email Analysis", "Text Analysis", "Comprehensive Analysis"]
        )
        
        st.markdown("---")
        st.markdown("## 📋 What This Tool Does")
        st.markdown("""
        - **🔓 Check What Details Leaked**: Identifies specific data types exposed in breaches
        - **🌍 Check Where Data Leaked**: Categorizes breach sources and locations  
        - **🔮 Predict Future Leaks**: Uses ML to predict future breach risk
        """)
        
        st.markdown("---")
        st.markdown("## ⚠️ Privacy Notice")
        st.markdown("""
        This tool analyzes your data locally and queries public breach databases. 
        No personal information is stored or transmitted to our servers.
        """)
    
    # Main content area
    if analysis_type == "Email Analysis":
        st.markdown('<div class="sub-header">📧 Email Privacy Analysis</div>', unsafe_allow_html=True)
        
        email = st.text_input(
            "Enter email address to analyze:",
            placeholder="example@email.com",
            help="Enter the email address you want to check for breaches"
        )
        
        if st.button("🔍 Analyze Email", type="primary"):
            if email and "@" in email:
                with st.spinner("Analyzing email for privacy exposure..."):
                    try:
                        result = st.session_state.calculator.calculate_comprehensive_score(email)
                        st.session_state.analysis_result = result
                        st.success("Analysis completed!")
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
            else:
                st.warning("Please enter a valid email address.")
    
    elif analysis_type == "Text Analysis":
        st.markdown('<div class="sub-header">📝 Text Privacy Analysis</div>', unsafe_allow_html=True)
        
        text_input = st.text_area(
            "Enter text containing personal information:",
            placeholder="Enter text that may contain personal information like names, emails, phone numbers, etc.",
            height=150,
            help="The system will extract and analyze any personal information found in the text"
        )
        
        if st.button("🔍 Analyze Text", type="primary"):
            if text_input.strip():
                with st.spinner("Extracting and analyzing personal information..."):
                    try:
                        # Extract entities from text
                        entities = st.session_state.ner_extractor.extract_entities(text_input)
                        
                        if entities:
                            # Create a mock email for analysis (using first email found or a placeholder)
                            email = next((ent['text'] for ent in entities if ent['label'] == 'EMAIL'), 'analysis@example.com')
                            
                            # Prepare personal data
                            personal_data = {
                                'text': text_input,
                                'entities': entities
                            }
                            
                            result = st.session_state.calculator.calculate_comprehensive_score(email, personal_data)
                            st.session_state.analysis_result = result
                            st.success("Analysis completed!")
                        else:
                            st.warning("No personal information detected in the text.")
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
            else:
                st.warning("Please enter some text to analyze.")
    
    else:  # Comprehensive Analysis
        st.markdown('<div class="sub-header">🔬 Comprehensive Privacy Analysis</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            email = st.text_input(
                "Email Address:",
                placeholder="example@email.com"
            )
        
        with col2:
            phone = st.text_input(
                "Phone Number (optional):",
                placeholder="+1-555-123-4567"
            )
        
        text_input = st.text_area(
            "Additional Personal Information:",
            placeholder="Enter any additional personal information like names, addresses, etc.",
            height=100
        )
        
        if st.button("🔍 Run Comprehensive Analysis", type="primary"):
            if email and "@" in email:
                with st.spinner("Running comprehensive privacy analysis..."):
                    try:
                        # Prepare personal data
                        personal_data = {}
                        if text_input.strip():
                            personal_data['text'] = text_input
                        if phone.strip():
                            personal_data['phone'] = phone
                        
                        result = st.session_state.calculator.calculate_comprehensive_score(email, personal_data)
                        st.session_state.analysis_result = result
                        st.success("Comprehensive analysis completed!")
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
            else:
                st.warning("Please enter a valid email address.")
    
    # Display results
    if 'analysis_result' in st.session_state:
        result = st.session_state.analysis_result
        
        st.markdown("---")
        
        # Overview metrics
        display_overview_metrics(result)
        
        # Detailed sections
        col1, col2 = st.columns(2)
        
        with col1:
            display_leaked_details(result)
        
        with col2:
            display_leak_locations(result)
        
        # Future risk and recommendations
        display_future_risk(result)
        display_recommendations(result)
        
        # Download results
        st.markdown("---")
        st.markdown('<div class="sub-header">📥 Download Results</div>', unsafe_allow_html=True)
        
        # Convert result to JSON for download
        result_json = json.dumps(result, indent=2, default=str)
        
        st.download_button(
            label="📄 Download Analysis Report (JSON)",
            data=result_json,
            file_name=f"privacy_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
        
        # Show raw data in expander
        with st.expander("🔍 View Raw Analysis Data"):
            st.json(result)

if __name__ == "__main__":
    main()
