import streamlit as st
import json
from streamlit_lottie import st_lottie
import requests
import time

def load_lottie_url(url: str):
    """Load Lottie animation from URL with improved error handling"""
    try:
        for attempt in range(2):  # Reduced attempts
            try:
                r = requests.get(url, timeout=5)  # Shorter timeout
                if r.status_code == 200:
                    return r.json()
                break
            except:
                if attempt == 0:
                    time.sleep(1)
                continue
        return None
    except:
        return None

def load_lottie_file(filepath: str):
    """Load Lottie animation from local file"""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except:
        return None

def render_home_animation():
    """Render simple animated header"""
    lottie_legal = load_lottie_url("https://assets5.lottiefiles.com/packages/lf20_n8mXNr.json")
    if lottie_legal:
        st_lottie(lottie_legal, height=80, key="legal_docs_home")

def render_analysis_animation(tab_key=""):
    """Render simple analysis animation"""
    lottie_analysis = load_lottie_url("https://assets9.lottiefiles.com/packages/lf20_bdlrkrqv.json")
    if lottie_analysis:
        st_lottie(lottie_analysis, height=60, key=f"analysis_{tab_key}")

def render_loading_animation(tab_key=""):
    """Render simple loading animation"""
    with st.spinner("Processing..."):
        pass

def render_success_animation(tab_key=""):
    """Simple success message"""
    st.success("Operation completed successfully!")

def render_error_animation(tab_key=""):
    """Simple error message"""
    st.error("An error occurred during processing")

def enhanced_metric_card(title, value, delta=None, delta_color="normal", icon=None):
    """Clean metric card with minimal styling"""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric(label=title, value=value, delta=delta)
    if icon:
        with col2:
            st.markdown(f"<div style='font-size: 2em; text-align: center;'>{icon}</div>", unsafe_allow_html=True)

def update_progress(container, progress, text):
    """Clean progress update using Streamlit's native progress bar"""
    container.progress(progress / 100, text=text)

def feature_card(title, description, icon):
    """Simple feature card"""
    st.markdown(f"""
    <div style="
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 16px;
        margin: 8px 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    ">
        <div style="display: flex; align-items: center; margin-bottom: 8px;">
            <span style="font-size: 1.5em; margin-right: 12px;">{icon}</span>
            <h4 style="margin: 0; color: #333;">{title}</h4>
        </div>
        <p style="margin: 0; color: #666; font-size: 0.9em;">{description}</p>
    </div>
    """, unsafe_allow_html=True)

def risk_card(risk_data):
    """Clean risk card with proper styling and concise information"""
    severity = risk_data.get("severity", "low")
    
    # Color mapping
    severity_colors = {
        "high": {"bg": "#fee", "border": "#f44336", "text": "#d32f2f"},
        "medium": {"bg": "#fff3e0", "border": "#ff9800", "text": "#f57c00"},
        "low": {"bg": "#e8f5e9", "border": "#4caf50", "text": "#388e3c"}
    }
    
    colors = severity_colors.get(severity, severity_colors["low"])
    
    # Create a more concise risk description
    risk_title = risk_data.get('risk', 'Unspecified Risk')
    explanation = risk_data.get('explanation', 'No explanation provided')
    recommendation = risk_data.get('recommendation', 'No recommendation provided')
    
    # Limit the length of explanation and recommendation for concise display
    max_length = 100
    if len(explanation) > max_length:
        explanation = explanation[:max_length] + "..."
    if len(recommendation) > max_length:
        recommendation = recommendation[:max_length] + "..."
    
    with st.container():
        st.markdown(f"""
        <div style="
            background: {colors['bg']};
            border-left: 4px solid {colors['border']};
            border-radius: 4px;
            padding: 12px;
            margin: 8px 0;
        ">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                <h5 style="margin: 0; color: {colors['text']}; font-size: 1em;">{risk_title}</h5>
                <span style="
                    background: {colors['border']};
                    color: white;
                    padding: 2px 8px;
                    border-radius: 12px;
                    font-size: 0.7em;
                    font-weight: bold;
                ">{severity.upper()}</span>
            </div>
            <p style="margin: 4px 0 0 0; color: #555; font-size: 0.85em;">
                <strong>Explanation:</strong> {explanation}
            </p>
            <p style="margin: 4px 0 0 0; color: #555; font-size: 0.85em;">
                <strong>Recommendation:</strong> {recommendation}
            </p>
        </div>
        """, unsafe_allow_html=True)
