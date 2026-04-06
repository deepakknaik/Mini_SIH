"""
app.py — Streamlit UI for the AI Hallucination Detector.

Run with:
    streamlit run app.py
"""

from __future__ import annotations
import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Hallucination Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",  # Hide sidebar by default
)

# ── Advanced 3D Custom CSS - BRIGHT THEME ────────────────────────────────────
st.markdown(
    """
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');
    
    /* Global Styling */
    * {
        font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Bright Animated Gradient Background */
    .stApp {
        background: linear-gradient(-45deg, #ffecd2, #fcb69f, #ffeaa7, #a29bfe, #74b9ff);
        background-size: 400% 400%;
        animation: gradientShift 20s ease infinite;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Glassmorphism Container - Bright */
    .main .block-container {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(30px);
        border-radius: 40px;
        border: 2px solid rgba(255, 255, 255, 0.6);
        padding: 3rem 3rem;
        box-shadow: 
            0 20px 60px 0 rgba(0, 0, 0, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.9);
    }
    
    /* 3D Card Styling */
    .element-container {
        transform-style: preserve-3d;
        transition: transform 0.3s ease;
    }
    
    /* Tabs with 3D Effect - Bright */
    .stTabs [data-baseweb="tab-list"] {
        gap: 16px;
        background: rgba(255, 255, 255, 0.6);
        padding: 16px;
        border-radius: 25px;
        backdrop-filter: blur(20px);
        border: 2px solid rgba(255, 255, 255, 0.8);
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, rgba(116, 185, 255, 0.3), rgba(162, 155, 254, 0.3));
        border-radius: 18px;
        padding: 16px 36px;
        border: 2px solid rgba(255, 255, 255, 0.5);
        color: #2d3436;
        font-weight: 700;
        font-size: 1.15rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 
            0 6px 20px rgba(116, 185, 255, 0.25),
            inset 0 1px 0 rgba(255, 255, 255, 0.8);
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: linear-gradient(135deg, rgba(116, 185, 255, 0.5), rgba(162, 155, 254, 0.5));
        transform: translateY(-3px);
        box-shadow: 
            0 12px 35px rgba(116, 185, 255, 0.4),
            inset 0 1px 0 rgba(255, 255, 255, 0.9);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #74b9ff, #a29bfe);
        color: white;
        box-shadow: 
            0 15px 45px rgba(116, 185, 255, 0.6),
            inset 0 1px 0 rgba(255, 255, 255, 0.4);
        transform: scale(1.08);
    }
    
    /* Title Styling with Bright Gradient */
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 900;
        font-size: 4.5rem !important;
        text-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
        margin-bottom: 1.5rem;
        letter-spacing: -0.03em;
    }
    
    h2 {
        color: #2d3436;
        font-weight: 800;
        font-size: 2.5rem !important;
        margin-top: 2.5rem;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    h3 {
        color: #636e72;
        font-weight: 700;
        font-size: 1.8rem !important;
        margin-top: 2rem;
    }
    
    /* Sentence Block with 3D Effect - Bright */
    .sentence-block {
        display: block;
        padding: 18px 24px;
        border-radius: 16px;
        font-size: 1.2rem;
        line-height: 2;
        margin: 12px 0;
        transition: all 0.3s ease;
        border: 2px solid rgba(255, 255, 255, 0.6);
        backdrop-filter: blur(10px);
        transform: translateZ(0);
        box-shadow: 
            0 8px 25px rgba(0, 0, 0, 0.08),
            inset 0 1px 0 rgba(255, 255, 255, 0.8);
        color: #2d3436;
        font-weight: 500;
    }
    
    .sentence-block:hover {
        transform: translateY(-4px) scale(1.015);
        box-shadow: 
            0 15px 40px rgba(0, 0, 0, 0.12),
            inset 0 1px 0 rgba(255, 255, 255, 0.9);
    }
    
    /* Verdict Banner - 3D Elevated Bright */
    .verdict-banner {
        padding: 32px 48px;
        border-radius: 28px;
        font-size: 2rem;
        font-weight: 900;
        text-align: center;
        color: white;
        margin-bottom: 32px;
        position: relative;
        transform: translateZ(50px);
        box-shadow: 
            0 15px 60px rgba(0, 0, 0, 0.2),
            0 25px 80px rgba(0, 0, 0, 0.1),
            inset 0 2px 0 rgba(255, 255, 255, 0.4);
        border: 3px solid rgba(255, 255, 255, 0.4);
        animation: floatBanner 4s ease-in-out infinite;
        text-shadow: 0 3px 15px rgba(0, 0, 0, 0.3);
    }
    
    @keyframes floatBanner {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-8px); }
    }
    
    /* Correct Answer Box - Bright Glassmorphism */
    .correct-answer-box {
        background: linear-gradient(135deg, rgba(85, 239, 196, 0.3), rgba(129, 236, 236, 0.3));
        border-left: 6px solid #00b894;
        border-radius: 20px;
        padding: 28px 32px;
        font-size: 1.25rem;
        line-height: 2;
        backdrop-filter: blur(15px);
        border: 2px solid rgba(0, 184, 148, 0.4);
        box-shadow: 
            0 12px 45px rgba(0, 184, 148, 0.2),
            inset 0 1px 0 rgba(255, 255, 255, 0.6);
        color: #2d3436;
        font-weight: 500;
    }
    
    /* Legend Dot with Bright Glow */
    .legend-dot {
        display: inline-block;
        width: 18px;
        height: 18px;
        border-radius: 50%;
        margin-right: 10px;
        box-shadow: 0 0 15px currentColor;
        animation: pulse 2.5s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.15); opacity: 0.8; }
    }
    
    /* Input Fields - Modern 3D Bright */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select {
        background: rgba(255, 255, 255, 0.7) !important;
        backdrop-filter: blur(15px);
        border: 2px solid rgba(116, 185, 255, 0.3) !important;
        border-radius: 16px !important;
        color: #2d3436 !important;
        padding: 16px 20px !important;
        font-size: 1.15rem !important;
        font-weight: 500 !important;
        transition: all 0.3s ease;
        box-shadow: 
            inset 0 2px 8px rgba(0, 0, 0, 0.05),
            0 4px 15px rgba(116, 185, 255, 0.1);
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border: 2px solid rgba(116, 185, 255, 0.8) !important;
        background: rgba(255, 255, 255, 0.9) !important;
        box-shadow: 
            0 0 30px rgba(116, 185, 255, 0.4),
            inset 0 2px 8px rgba(0, 0, 0, 0.05) !important;
        transform: translateY(-2px);
    }
    
    /* Buttons - 3D Elevated Bright */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 16px !important;
        padding: 18px 40px !important;
        font-weight: 800 !important;
        font-size: 1.25rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 
            0 10px 30px rgba(102, 126, 234, 0.4),
            inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
        position: relative;
        overflow: hidden;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .stButton > button:hover {
        transform: translateY(-4px) scale(1.03) !important;
        box-shadow: 
            0 15px 45px rgba(102, 126, 234, 0.6),
            inset 0 1px 0 rgba(255, 255, 255, 0.5) !important;
    }
    
    .stButton > button:active {
        transform: translateY(-1px) scale(1) !important;
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4), transparent);
        transition: left 0.5s;
    }
    
    .stButton > button:hover::before {
        left: 100%;
    }
    
    /* Metrics - 3D Cards Bright */
    [data-testid="stMetricValue"] {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.8), rgba(255, 255, 255, 0.6));
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 24px;
        border: 2px solid rgba(255, 255, 255, 0.8);
        box-shadow: 
            0 12px 45px rgba(0, 0, 0, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 1);
        font-size: 2.8rem !important;
        font-weight: 900 !important;
        color: #667eea !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #636e72 !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    
    /* Sidebar - Bright Glassmorphism */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.9), rgba(252, 182, 159, 0.3));
        backdrop-filter: blur(30px);
        border-right: 2px solid rgba(255, 255, 255, 0.6);
        box-shadow: 4px 0 40px rgba(0, 0, 0, 0.1);
    }
    
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #2d3436;
        font-size: 1.05rem;
    }
    
    /* Sliders - Modern 3D Bright */
    .stSlider > div > div > div > div {
        background: linear-gradient(90deg, #667eea, #764ba2, #f093fb) !important;
    }
    
    .stSlider > div > div > div {
        background: rgba(255, 255, 255, 0.5);
        border-radius: 12px;
    }
    
    /* File Uploader - Elegant Bright */
    .stFileUploader > div {
        background: rgba(255, 255, 255, 0.6);
        backdrop-filter: blur(15px);
        border: 3px dashed rgba(116, 185, 255, 0.6);
        border-radius: 20px;
        padding: 32px;
        transition: all 0.3s ease;
    }
    
    .stFileUploader > div:hover {
        border-color: rgba(116, 185, 255, 1);
        background: rgba(255, 255, 255, 0.8);
        box-shadow: 0 12px 45px rgba(116, 185, 255, 0.3);
    }
    
    /* Expander - 3D Accordion Bright */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.6);
        backdrop-filter: blur(15px);
        border-radius: 16px;
        border: 2px solid rgba(255, 255, 255, 0.8);
        color: #2d3436 !important;
        font-weight: 700;
        font-size: 1.15rem;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(255, 255, 255, 0.8);
        box-shadow: 0 8px 30px rgba(116, 185, 255, 0.2);
        transform: translateX(8px);
    }
    
    /* Radio Buttons - Modern Bright Style */
    .stRadio > div {
        background: rgba(255, 255, 255, 0.5);
        padding: 20px;
        border-radius: 16px;
        backdrop-filter: blur(10px);
        border: 2px solid rgba(255, 255, 255, 0.7);
    }
    
    .stRadio label {
        color: #2d3436 !important;
        font-weight: 600;
        font-size: 1.1rem;
    }
    
    /* DataFrame - Glass Effect Bright */
    .stDataFrame {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(15px);
        border-radius: 16px;
        border: 2px solid rgba(255, 255, 255, 0.8);
        overflow: hidden;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
    }
    
    /* Plotly Charts - 3D Container Bright */
    .js-plotly-plot {
        background: rgba(255, 255, 255, 0.6);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 20px;
        border: 2px solid rgba(255, 255, 255, 0.8);
        box-shadow: 0 12px 45px rgba(0, 0, 0, 0.08);
    }
    
    /* Info/Warning/Success Boxes Bright */
    .stAlert {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(15px);
        border-radius: 16px;
        border-left: 6px solid;
        padding: 20px 28px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
        font-size: 1.1rem;
    }
    
    /* Scrollbar Styling Bright */
    ::-webkit-scrollbar {
        width: 12px;
        height: 12px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.4);
        border-radius: 12px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #667eea, #764ba2);
        border-radius: 12px;
        border: 2px solid rgba(255, 255, 255, 0.5);
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #764ba2, #f093fb);
    }
    
    /* Spinner - Custom Animation */
    .stSpinner > div {
        border-color: #667eea transparent #764ba2 transparent !important;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(116, 185, 255, 0.5), transparent);
        margin: 3rem 0;
    }
    
    /* Text Colors Bright */
    p, span, div {
        color: #2d3436;
        font-size: 1.1rem;
    }
    
    /* Link Styling Bright */
    a {
        color: #667eea;
        text-decoration: none;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    a:hover {
        color: #764ba2;
        text-shadow: 0 0 15px rgba(102, 126, 234, 0.5);
    }
    
    /* Download Button Bright */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #00b894 0%, #55efc4 100%) !important;
        color: white !important;
        border-radius: 14px !important;
        padding: 14px 32px !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        box-shadow: 0 8px 25px rgba(0, 184, 148, 0.4) !important;
    }
    
    .stDownloadButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 12px 35px rgba(0, 184, 148, 0.6) !important;
    }
    
    /* Landing Page Styles */
    .landing-container {
        text-align: center;
        padding: 6rem 2rem;
        animation: fadeIn 1s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .welcome-title {
        font-size: 5.5rem;
        font-weight: 900;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
        animation: slideDown 1s ease-out;
    }
    
    @keyframes slideDown {
        from { opacity: 0; transform: translateY(-50px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .welcome-subtitle {
        font-size: 1.8rem;
        color: #636e72;
        font-weight: 500;
        margin-bottom: 4rem;
        line-height: 1.8;
    }
    
    .enter-button {
        font-size: 1.5rem;
        padding: 24px 60px;
        background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
        color: white;
        border: none;
        border-radius: 20px;
        font-weight: 800;
        cursor: pointer;
        box-shadow: 0 15px 50px rgba(102, 126, 234, 0.5);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    
    .enter-button:hover {
        transform: translateY(-6px) scale(1.05);
        box-shadow: 0 20px 70px rgba(102, 126, 234, 0.7);
    }
    
    .feature-card {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(20px);
        border-radius: 24px;
        padding: 3rem;
        margin: 2rem 0;
        border: 2px solid rgba(255, 255, 255, 0.8);
        box-shadow: 0 15px 50px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 20px 70px rgba(0, 0, 0, 0.12);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Sidebar with Settings Toggle ─────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding: 1rem 0;">
            <h2 style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-size: 2.2rem;
                margin-bottom: 0.5rem;
            ">⚙️ Settings</h2>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown("---")
    
    # Settings toggle
    if "show_settings" not in st.session_state:
        st.session_state.show_settings = False
    
    show_settings = st.checkbox("🔧 Show Advanced Settings", value=st.session_state.show_settings, key="settings_toggle")
    st.session_state.show_settings = show_settings
    
    if st.session_state.show_settings:
        st.markdown("### 🤖 Generation Parameters")
        max_new_tokens = st.slider(
            "Max generated tokens",
            min_value=80,
            max_value=300,
            value=180,
            step=20,
            help="Maximum number of tokens to generate"
        )
        n_samples = st.slider(
            "Self-consistency samples",
            min_value=1,
            max_value=5,
            value=3,
            help="Number of alternative generations for consistency checking"
        )
        max_wiki_chars = st.slider(
            "Wikipedia context length",
            min_value=500,
            max_value=4000,
            value=2000,
            step=100,
            help="Maximum characters to fetch from Wikipedia"
        )
    else:
        # Default values when settings are hidden
        max_new_tokens = 180
        n_samples = 3
        max_wiki_chars = 2000
        
        st.info("💡 Enable settings above to customize parameters")

    st.markdown("---")
    st.markdown("### 📊 Threshold Legend")
    st.markdown(
        """
        <div style="padding: 1.2rem; background: rgba(255,255,255,0.6); border-radius: 16px; 
                    backdrop-filter: blur(15px); border: 2px solid rgba(255,255,255,0.8);">
            <div style="margin: 0.8rem 0; font-size: 1.1rem;">
                <span class="legend-dot" style="background:#00b894"></span>
                <span style="color: #00b894; font-weight: 700;">Safe</span> ≤ 0.45
            </div>
            <div style="margin: 0.8rem 0; font-size: 1.1rem;">
                <span class="legend-dot" style="background:#fdcb6e"></span>
                <span style="color: #e17055; font-weight: 700;">Uncertain</span> ≤ 0.70
            </div>
            <div style="margin: 0.8rem 0; font-size: 1.1rem;">
                <span class="legend-dot" style="background:#d63031"></span>
                <span style="color: #d63031; font-weight: 700;">Hallucination</span> > 0.70
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("### 🧠 AI Models")
    st.markdown(
        """
        <div style="
            padding: 1.2rem;
            background: rgba(255,255,255,0.5);
            border-radius: 16px;
            backdrop-filter: blur(15px);
            border: 2px solid rgba(255,255,255,0.7);
            font-size: 1.05rem;
        ">
            <strong style="color: #667eea; font-size: 1.1rem;">Text Models:</strong><br>
            • Generator: <code>distilgpt2</code><br>
            • NLI Scorer: <code>distilbert-mnli</code><br>
            • Splitter: <code>spaCy sm</code><br>
            <br>
            <strong style="color: #764ba2; font-size: 1.1rem;">Vision Models:</strong><br>
            • Captioner: <code>BLIP-base</code><br>
            • Similarity: <code>CLIP ViT-B/32</code><br>
            • Detector: <code>YOLOv8n</code><br>
            <br>
            <strong style="color: #00b894; font-size: 1.1rem;">Context:</strong><br>
            • Wikipedia API
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown("---")
    
    # Back to landing page button
    if st.button("🏠 Back to Home", use_container_width=True):
        st.session_state.entered = False
        st.rerun()
    st.markdown(
        """
        <div style="text-align: center; padding: 1rem 0;">
            <h2 style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-size: 2rem;
                margin-bottom: 0.5rem;
            ">⚙️ Settings</h2>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown("---")
    
    st.markdown("### 🤖 Generation Parameters")
    max_new_tokens = st.slider(
        "Max generated tokens",
        min_value=80,
        max_value=300,
        value=180,
        step=20,
        help="Maximum number of tokens to generate"
    )
    n_samples = st.slider(
        "Self-consistency samples",
        min_value=1,
        max_value=5,
        value=3,
        help="Number of alternative generations for consistency checking"
    )
    max_wiki_chars = st.slider(
        "Wikipedia context length",
        min_value=500,
        max_value=4000,
        value=2000,
        step=100,
        help="Maximum characters to fetch from Wikipedia"
    )

    st.markdown("---")
    st.markdown("### 📊 Threshold Legend")
    st.markdown(
        """
        <div style="padding: 1rem; background: rgba(255,255,255,0.05); border-radius: 12px; backdrop-filter: blur(10px);">
            <div style="margin: 0.5rem 0;">
                <span class="legend-dot" style="background:#2ECC71"></span>
                <span style="color: #2ECC71; font-weight: 600;">Safe</span> ≤ 0.45
            </div>
            <div style="margin: 0.5rem 0;">
                <span class="legend-dot" style="background:#F39C12"></span>
                <span style="color: #F39C12; font-weight: 600;">Uncertain</span> ≤ 0.70
            </div>
            <div style="margin: 0.5rem 0;">
                <span class="legend-dot" style="background:#E74C3C"></span>
                <span style="color: #E74C3C; font-weight: 600;">Hallucination</span> > 0.70
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("### 🧠 AI Models")
    st.markdown(
        """
        <div style="
            padding: 1rem;
            background: rgba(255,255,255,0.03);
            border-radius: 12px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
            font-size: 0.9rem;
        ">
            <strong style="color: #667eea;">Text Models:</strong><br>
            • Generator: <code>distilgpt2</code><br>
            • NLI Scorer: <code>distilbert-mnli</code><br>
            • Splitter: <code>spaCy en_core_web_sm</code><br>
            <br>
            <strong style="color: #764ba2;">Vision Models:</strong><br>
            • Captioner: <code>BLIP-base</code><br>
            • Similarity: <code>CLIP ViT-B/32</code><br>
            • Detector: <code>YOLOv8n</code><br>
            <br>
            <strong style="color: #11998e;">Context:</strong><br>
            • Wikipedia API
        </div>
        """,
        unsafe_allow_html=True
    )

# ── Model loading (cached) ────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_models():
    from detector import TextGenerator, SentenceSplitter, HallucinationDetector
    gen      = TextGenerator()
    splitter = SentenceSplitter()
    detector = HallucinationDetector()
    return gen, splitter, detector


# ── Session State Initialization ─────────────────────────────────────────────
if 'entered' not in st.session_state:
    st.session_state.entered = False
if 'show_settings' not in st.session_state:
    st.session_state.show_settings = False


# ══════════════════════════════════════════════════════════════════════════════
# LANDING PAGE (FRONT DESK)
# ══════════════════════════════════════════════════════════════════════════════

if not st.session_state.entered:
    st.markdown(
        """
        <div class="landing-container">
            <h1 class="welcome-title">🔍</h1>
            <h1 class="welcome-title">AI Hallucination Detector</h1>
            <p class="welcome-subtitle">
                Detect hallucinations in AI-generated <strong>text</strong> and <strong>images</strong><br>
                using cutting-edge NLI, Self-Consistency, and Computer Vision<br>
                <span style="color: #667eea; font-weight: 700;">100% Local • Open Source • Privacy-First</span>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Feature cards
    col1, col2, col3 = st.columns(3, gap="large")
    
    with col1:
        st.markdown(
            """
            <div class="feature-card">
                <h2 style="font-size: 3rem; margin: 0;">🤖</h2>
                <h3 style="color: #667eea; margin: 1rem 0;">Text Detection</h3>
                <p style="font-size: 1.15rem; color: #636e72; line-height: 1.8;">
                    Analyze AI-generated text against Wikipedia ground truth.
                    Sentence-level scoring with NLI models.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col2:
        st.markdown(
            """
            <div class="feature-card">
                <h2 style="font-size: 3rem; margin: 0;">🖼️</h2>
                <h3 style="color: #764ba2; margin: 1rem 0;">Image Verification</h3>
                <p style="font-size: 1.15rem; color: #636e72; line-height: 1.8;">
                    Verify AI descriptions and generated images using BLIP, CLIP, and YOLO models.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col3:
        st.markdown(
            """
            <div class="feature-card">
                <h2 style="font-size: 3rem; margin: 0;">✨</h2>
                <h3 style="color: #f093fb; margin: 1rem 0;">Real-Time Analysis</h3>
                <p style="font-size: 1.15rem; color: #636e72; line-height: 1.8;">
                    Instant detection with confidence scores, visual breakdowns, and export options.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Enter button
    col_left, col_center, col_right = st.columns([1, 1, 1])
    with col_center:
        if st.button("🚀 ENTER APPLICATION", key="enter_btn", use_container_width=True):
            st.session_state.entered = True
            st.rerun()
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Info section
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem; background: rgba(255,255,255,0.6); 
                    backdrop-filter: blur(15px); border-radius: 20px; margin-top: 3rem;">
            <p style="font-size: 1.15rem; color: #636e72; margin: 0;">
                <strong>Powered by:</strong> DistilGPT-2 • DistilBERT-MNLI • BLIP • CLIP • YOLOv8 • Wikipedia API
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN APPLICATION (After Entry)
# ══════════════════════════════════════════════════════════════════════════════


# ── Shared rendering helpers ──────────────────────────────────────────────────
def render_chart(results, show_selfcheck: bool = True):
    labels   = [f"S{i+1}" for i in range(len(results))]
    nli_vals = [r.nli_score      for r in results]
    cb_vals  = [r.combined_score for r in results]
    colors   = [r.color          for r in results]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="NLI Score", x=labels, y=nli_vals,
        marker_color="steelblue", opacity=0.75,
    ))
    if show_selfcheck:
        sc_vals = [r.selfcheck_score for r in results]
        fig.add_trace(go.Bar(
            name="Self-Consistency Score", x=labels, y=sc_vals,
            marker_color="orchid", opacity=0.75,
        ))
    fig.add_trace(go.Scatter(
        name="Combined Score", x=labels, y=cb_vals,
        mode="lines+markers",
        line=dict(color="crimson", width=2),
        marker=dict(size=9, color=colors, line=dict(width=1, color="white")),
    ))
    fig.add_hline(y=0.45, line_dash="dot", line_color="#2ECC71",
                  annotation_text="Safe threshold", annotation_position="right")
    fig.add_hline(y=0.70, line_dash="dot", line_color="#E74C3C",
                  annotation_text="Hallucination threshold", annotation_position="right")
    fig.update_layout(
        barmode="group",
        xaxis_title="Sentence",
        yaxis_title="Score (0 = safe, 1 = hallucination)",
        yaxis=dict(range=[0, 1]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=40, r=40, t=40, b=40),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_highlighted(results):
    html = ""
    for r in results:
        html += (
            f'<span class="sentence-block" '
            f'style="background-color:{r.color}33; border-left:4px solid {r.color};">'
            f'{r.sentence}</span>'
        )
    st.markdown(html, unsafe_allow_html=True)


def render_raw_table(results, show_selfcheck: bool = True):
    rows = []
    for r in results:
        row = {
            "Sentence":       r.sentence,
            "NLI Score":      round(r.nli_score, 4),
            "Combined Score": round(r.combined_score, 4),
            "Label":          r.label,
        }
        if show_selfcheck:
            row["Self-Consistency"] = round(r.selfcheck_score, 4)
        rows.append(row)
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True)
    csv_buf = io.StringIO()
    df.to_csv(csv_buf, index=False)
    st.download_button(
        "⬇️ Export to CSV", csv_buf.getvalue(),
        file_name="hallucination_results.csv", mime="text/csv",
    )


# ════════════════════════════════════════════════════════════════════════════
# MAIN LAYOUT
# ════════════════════════════════════════════════════════════════════════════


st.markdown(
    """
    <div style="text-align: center; padding: 2rem 0 3rem 0;">
        <h1 style="margin-bottom: 1rem; font-size: 4.5rem;">🔍 AI Hallucination Detector</h1>
        <p style="font-size: 1.4rem; color: #636e72; font-weight: 500; margin-top: 0; line-height: 1.8;">
            Detect hallucinations in AI-generated <strong style="color: #667eea;">text</strong> and <strong style="color: #764ba2;">images</strong> using 
            <span style="color: #667eea; font-weight: 700;">NLI + Self-Consistency + Computer Vision</span>,
            grounded against real-world <span style="color: #00b894; font-weight: 700;">Wikipedia</span> context.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["🤖 Generate & Analyse", "🧪 Check AI Answer", "🖼️ Check AI Images"])


# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — Generate & Analyse
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown(
        "Enter a factual question. **DistilGPT-2** generates a response and every "
        "sentence is scored for hallucination against Wikipedia."
    )
    query   = st.text_input("Your question",
                            placeholder='e.g. "Who was the first person to walk on the Moon?"',
                            key="t1q")
    run_btn = st.button("🚀 Analyse", type="primary", disabled=not query.strip(), key="t1r")

    if run_btn and query.strip():
        with st.spinner("Loading models…"):
            gen, splitter, detector = load_models()

        with st.spinner("📚 Fetching Wikipedia context…"):
            from retriever import get_wikipedia_context
            context, wiki_title = get_wikipedia_context(query, max_chars=max_wiki_chars)

        with st.spinner("✍️ Generating response with DistilGPT-2…"):
            response = gen.generate(query, max_new_tokens=max_new_tokens)

        with st.spinner(f"🔁 Generating {n_samples} self-consistency sample(s)…"):
            samples = gen.generate_samples(query, n_samples=n_samples)

        sentences = splitter.split(response)
        if not sentences:
            st.warning("No sentences extracted. Try a different query.")
            st.stop()

        with st.spinner("🧠 Scoring sentences…"):
            results = detector.score_sentences(sentences, context, samples)

        st.markdown("## 📊 Results")
        c1, c2, c3 = st.columns(3)
        c1.metric("✅ Safe",         sum(1 for r in results if r.label == "Safe"))
        c2.metric("⚠️ Uncertain",    sum(1 for r in results if r.label == "Uncertain"))
        c3.metric("❌ Hallucinated", sum(1 for r in results if r.label == "Hallucination"))
        st.markdown("---")

        st.markdown("### 📝 Highlighted Response")
        render_highlighted(results)
        st.markdown("---")

        st.markdown("### 📈 Sentence-Level Scores")
        render_chart(results, show_selfcheck=True)
        st.markdown("---")

        with st.expander("📖 Wikipedia Context Source"):
            st.markdown(f"**Source**: {wiki_title}")
            st.markdown(context if context else "_No Wikipedia context found._")

        with st.expander("🔁 Self-Consistency Samples"):
            for i, s in enumerate(samples, 1):
                st.markdown(f"**Sample {i}:** {s}")

        with st.expander("📋 Raw Data Table"):
            render_raw_table(results, show_selfcheck=True)

    elif not run_btn:
        st.info("💡 Enter a question above and press **Analyse** to get started.")


# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — Check AI Answer  ✨ NEW FEATURE
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown(
        "Paste any answer from **ChatGPT, Claude, Gemini, Copilot, or any AI** below. "
        "The app will check every sentence against Wikipedia ground truth and tell you "
        "exactly what's hallucinated — plus show the **correct answer**."
    )

    col_a, col_b = st.columns([2, 1], gap="large")
    with col_a:
        ai_question = st.text_input(
            "What question did you ask the AI?",
            placeholder='e.g. "Who invented the telephone?"',
            key="t2q",
        )
    with col_b:
        ai_source = st.selectbox(
            "AI source",
            ["ChatGPT", "Claude", "Gemini", "Copilot", "Grok", "Other"],
            key="t2src",
        )

    ai_answer = st.text_area(
        f"Paste the AI's answer",
        height=200,
        placeholder="Paste the full response from the AI model here…",
        key="t2ans",
    )

    check_btn = st.button(
        "🔬 Check for Hallucinations",
        type="primary",
        disabled=not (ai_question.strip() and ai_answer.strip()),
        key="t2chk",
    )

    if check_btn and ai_question.strip() and ai_answer.strip():

        with st.spinner("Loading models…"):
            gen, splitter, detector = load_models()

        with st.spinner("📚 Fetching Wikipedia ground truth…"):
            from retriever import get_wikipedia_context
            context, wiki_title = get_wikipedia_context(ai_question, max_chars=max_wiki_chars)

        if not context:
            st.warning(
                "⚠️ No Wikipedia article found for this question. "
                "Hallucination detection requires a factual ground-truth source. "
                "Try rephrasing the question with a clearer topic keyword."
            )
            st.stop()

        with st.spinner("🧠 Analysing answer against Wikipedia ground truth…"):
            verdict = detector.check_ai_answer(
                question=ai_question,
                ai_answer=ai_answer,
                context=context,
                wiki_title=wiki_title,
                splitter=splitter,
            )

        results = verdict.sentence_results

        # ── Overall verdict banner ─────────────────────────────────────────
        st.markdown("## 🏁 Overall Verdict")
        st.markdown(
            f'<div class="verdict-banner" style="background:{verdict.verdict_color};">'
            f'{verdict.overall_verdict} &nbsp;·&nbsp; '
            f'{verdict.hallucinated_pct:.0f}% of sentences flagged'
            f'</div>',
            unsafe_allow_html=True,
        )

        # ── Sentence stats ─────────────────────────────────────────────────
        c1, c2, c3 = st.columns(3)
        c1.metric("✅ Safe",         sum(1 for r in results if r.label == "Safe"))
        c2.metric("⚠️ Uncertain",    sum(1 for r in results if r.label == "Uncertain"))
        c3.metric("❌ Hallucinated", sum(1 for r in results if r.label == "Hallucination"))
        st.markdown("---")

        # ── Highlighted AI answer ──────────────────────────────────────────
        st.markdown(f"### 📝 {ai_source}'s Answer — Sentence-by-Sentence Breakdown")
        render_highlighted(results)
        st.markdown("---")

        # ── Correct answer from Wikipedia ──────────────────────────────────
        st.markdown("### ✅ Correct Answer (from Wikipedia)")
        st.markdown(
            f'<div class="correct-answer-box">'
            f'<strong>📖 Source: {verdict.wiki_title}</strong><br><br>'
            f'{verdict.correct_answer}'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.markdown("---")

        # ── NLI chart ─────────────────────────────────────────────────────
        st.markdown("### 📈 Sentence-Level NLI Scores")
        render_chart(results, show_selfcheck=False)
        st.markdown("---")

        with st.expander("📖 Full Wikipedia Context Used"):
            st.markdown(f"**Article**: {wiki_title}")
            st.markdown(context)

        with st.expander("📋 Raw Data Table"):
            render_raw_table(results, show_selfcheck=False)

    elif not check_btn:
        st.info(
            "💡 Fill in the question, select the AI source, paste its answer, "
            "then press **Check for Hallucinations**."
        )


# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — Check AI Images  ✨ NEW FEATURE
# ════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown(
        "Upload an image and check for hallucinations using **3 detection modes**: "
        "verify AI descriptions, check prompt-image alignment, or verify object claims."
    )
    
    # Mode selector
    detection_mode = st.radio(
        "🎯 Choose Detection Mode",
        [
            "🔍 Verify AI Description",
            "🎨 Check Prompt-Image Match", 
            "✅ Verify Object Claims"
        ],
        horizontal=False,
        key="img_mode",
    )
    
    st.markdown("---")
    
    # ── Mode A: Verify AI Description ────────────────────────────────────────
    if detection_mode == "🔍 Verify AI Description":
        st.markdown(
            "**How it works:** Upload an image and paste an AI's description of it "
            "(e.g., from ChatGPT Vision, Claude, Gemini). The app will generate a "
            "ground-truth caption and check if the AI's description is accurate."
        )
        
        col_img, col_desc = st.columns([1, 1], gap="large")
        
        with col_img:
            uploaded_file = st.file_uploader(
                "Upload Image",
                type=["jpg", "jpeg", "png", "webp"],
                key="img_desc_upload",
            )
            if uploaded_file:
                from PIL import Image
                import io
                image = Image.open(io.BytesIO(uploaded_file.read()))
                st.image(image, caption="Uploaded Image", use_container_width=True)
        
        with col_desc:
            ai_description_img = st.text_area(
                "AI's Description of This Image",
                height=200,
                placeholder="Paste the AI's description here...\n\nExample: 'A golden retriever playing fetch in a park with a blue frisbee'",
                key="img_desc_text",
            )
        
        analyze_desc_btn = st.button(
            "🔬 Analyze Description",
            type="primary",
            disabled=not (uploaded_file and ai_description_img.strip()),
            key="img_desc_btn",
        )
        
        if analyze_desc_btn and uploaded_file and ai_description_img.strip():
            with st.spinner("Loading models…"):
                gen, splitter, detector = load_models()
            
            with st.spinner("Loading image analysis models…"):
                from detector import ImageHallucinationDetector
                img_detector = ImageHallucinationDetector()
            
            with st.spinner("🧠 Analyzing image and verifying description…"):
                from PIL import Image
                import io
                image = Image.open(io.BytesIO(uploaded_file.getvalue()))
                
                result = img_detector.verify_description(
                    image=image,
                    ai_description=ai_description_img,
                    splitter=splitter,
                )
            
            # Display results
            st.markdown("## 📊 Analysis Results")
            
            # Verdict banner
            st.markdown(
                f'<div class="verdict-banner" style="background:{result.verdict_color};">'
                f'{result.overall_verdict} &nbsp;·&nbsp; '
                f'{result.hallucinated_pct:.0f}% of description is inaccurate'
                f'</div>',
                unsafe_allow_html=True,
            )
            
            # Stats
            c1, c2, c3 = st.columns(3)
            results = result.sentence_results
            c1.metric("✅ Accurate", sum(1 for r in results if r.label == "Safe"))
            c2.metric("⚠️ Uncertain", sum(1 for r in results if r.label == "Uncertain"))
            c3.metric("❌ Hallucinated", sum(1 for r in results if r.label == "Hallucination"))
            st.markdown("---")
            
            # Sentence breakdown
            st.markdown("### 📝 Sentence-by-Sentence Analysis")
            render_highlighted(results)
            st.markdown("---")
            
            # Ground truth caption
            st.markdown("### ✅ Ground Truth Caption (from BLIP)")
            st.markdown(
                f'<div class="correct-answer-box">'
                f'<strong>🤖 AI-Generated Caption:</strong><br><br>'
                f'{result.caption}'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.markdown("---")
            
            # Detected objects
            if result.detected_objects:
                st.markdown("### 🔍 Detected Objects (from YOLO)")
                obj_data = [
                    {"Object": obj.class_name, "Confidence": f"{obj.confidence:.2%}"}
                    for obj in result.detected_objects
                ]
                st.dataframe(pd.DataFrame(obj_data), use_container_width=True)
            
            with st.expander("📋 Raw Data Table"):
                render_raw_table(results, show_selfcheck=False)
    
    # ── Mode B: Check Prompt-Image Match ─────────────────────────────────────
    elif detection_mode == "🎨 Check Prompt-Image Match":
        st.markdown(
            "**How it works:** Provide a text prompt and the AI-generated image "
            "(e.g., from DALL-E, Midjourney, Stable Diffusion). The app uses CLIP "
            "to measure how well the image matches the prompt and detects missing objects."
        )
        
        col_prompt, col_img = st.columns([1, 1], gap="large")
        
        with col_prompt:
            text_prompt = st.text_area(
                "Text Prompt Used to Generate Image",
                height=150,
                placeholder="Enter the prompt you used...\n\nExample: 'A futuristic city at sunset with flying cars'",
                key="img_prompt_text",
            )
        
        with col_img:
            uploaded_file_prompt = st.file_uploader(
                "Upload Generated Image",
                type=["jpg", "jpeg", "png", "webp"],
                key="img_prompt_upload",
            )
            if uploaded_file_prompt:
                from PIL import Image
                import io
                image = Image.open(io.BytesIO(uploaded_file_prompt.read()))
                st.image(image, caption="Generated Image", use_container_width=True)
        
        analyze_prompt_btn = st.button(
            "🔬 Check Alignment",
            type="primary",
            disabled=not (uploaded_file_prompt and text_prompt.strip()),
            key="img_prompt_btn",
        )
        
        if analyze_prompt_btn and uploaded_file_prompt and text_prompt.strip():
            with st.spinner("Loading image analysis models…"):
                from detector import ImageHallucinationDetector
                img_detector = ImageHallucinationDetector()
            
            with st.spinner("🧠 Computing prompt-image similarity…"):
                from PIL import Image
                import io
                image = Image.open(io.BytesIO(uploaded_file_prompt.getvalue()))
                
                result = img_detector.check_prompt_match(
                    prompt=text_prompt,
                    generated_image=image,
                )
            
            # Display results
            st.markdown("## 📊 Alignment Results")
            
            # Verdict banner
            st.markdown(
                f'<div class="verdict-banner" style="background:{result.verdict_color};">'
                f'{result.overall_verdict} &nbsp;·&nbsp; '
                f'CLIP Similarity: {result.clip_similarity:.1%}'
                f'</div>',
                unsafe_allow_html=True,
            )
            
            # Similarity score
            col1, col2, col3 = st.columns(3)
            col1.metric("🎯 Alignment Score", f"{result.clip_similarity:.1%}")
            col2.metric("✅ Verified Objects", len(result.verified_objects))
            col3.metric("❌ Missing Objects", len(result.hallucinated_objects))
            st.markdown("---")
            
            # Object comparison
            if result.verified_objects or result.hallucinated_objects:
                st.markdown("### 🔍 Object Analysis")
                
                col_v, col_h = st.columns(2)
                with col_v:
                    st.markdown("**✅ Found in Image:**")
                    if result.verified_objects:
                        for obj in result.verified_objects:
                            st.markdown(f"- {obj}")
                    else:
                        st.markdown("_None_")
                
                with col_h:
                    st.markdown("**❌ Missing from Image:**")
                    if result.hallucinated_objects:
                        for obj in result.hallucinated_objects:
                            st.markdown(f"- {obj}")
                    else:
                        st.markdown("_None_")
            
            st.markdown("---")
            
            # All detected objects
            if result.detected_objects:
                st.markdown("### 🤖 All Detected Objects (YOLO)")
                obj_data = [
                    {"Object": obj.class_name, "Confidence": f"{obj.confidence:.2%}"}
                    for obj in result.detected_objects
                ]
                st.dataframe(pd.DataFrame(obj_data), use_container_width=True)
    
    # ── Mode C: Verify Object Claims ─────────────────────────────────────────
    elif detection_mode == "✅ Verify Object Claims":
        st.markdown(
            "**How it works:** Upload an image and list objects you claim are in it. "
            "The app uses YOLO object detection to verify each claim."
        )
        
        col_img_claims, col_claims = st.columns([1, 1], gap="large")
        
        with col_img_claims:
            uploaded_file_claims = st.file_uploader(
                "Upload Image",
                type=["jpg", "jpeg", "png", "webp"],
                key="img_claims_upload",
            )
            if uploaded_file_claims:
                from PIL import Image
                import io
                image = Image.open(io.BytesIO(uploaded_file_claims.read()))
                st.image(image, caption="Uploaded Image", use_container_width=True)
        
        with col_claims:
            object_claims = st.text_area(
                "Object Claims",
                height=200,
                placeholder="List objects you claim are in the image...\n\nExample: 'This image contains a dog, a car, and a tree'",
                key="img_claims_text",
            )
            
            confidence_thresh = st.slider(
                "Detection Confidence Threshold",
                min_value=0.1,
                max_value=0.9,
                value=0.4,
                step=0.05,
                help="Lower = more objects detected (but less accurate)",
                key="img_conf_slider",
            )
        
        analyze_claims_btn = st.button(
            "🔬 Verify Claims",
            type="primary",
            disabled=not (uploaded_file_claims and object_claims.strip()),
            key="img_claims_btn",
        )
        
        if analyze_claims_btn and uploaded_file_claims and object_claims.strip():
            with st.spinner("Loading object detection model…"):
                from detector import ImageHallucinationDetector
                img_detector = ImageHallucinationDetector()
            
            with st.spinner("🧠 Detecting objects and verifying claims…"):
                from PIL import Image
                import io
                image = Image.open(io.BytesIO(uploaded_file_claims.getvalue()))
                
                result = img_detector.verify_object_claims(
                    image=image,
                    claims=object_claims,
                    confidence_threshold=confidence_thresh,
                )
            
            # Display results
            st.markdown("## 📊 Verification Results")
            
            # Verdict banner
            st.markdown(
                f'<div class="verdict-banner" style="background:{result.verdict_color};">'
                f'{result.overall_verdict} &nbsp;·&nbsp; '
                f'{result.hallucinated_pct:.0f}% of claims are false'
                f'</div>',
                unsafe_allow_html=True,
            )
            
            # Stats
            total_claims = len(result.verified_objects) + len(result.hallucinated_objects)
            col1, col2, col3 = st.columns(3)
            col1.metric("✅ Verified", len(result.verified_objects))
            col2.metric("❌ Hallucinated", len(result.hallucinated_objects))
            col3.metric("📊 Total Claims", total_claims)
            st.markdown("---")
            
            # Claims breakdown
            st.markdown("### 🔍 Claim-by-Claim Analysis")
            
            col_v, col_h = st.columns(2)
            with col_v:
                st.markdown("**✅ VERIFIED (Found in Image):**")
                if result.verified_objects:
                    for obj in result.verified_objects:
                        st.markdown(f"<span style='color: #2ECC71; font-size: 1.1rem;'>✓ {obj}</span>", unsafe_allow_html=True)
                else:
                    st.markdown("_No claims were verified_")
            
            with col_h:
                st.markdown("**❌ HALLUCINATED (Not Found):**")
                if result.hallucinated_objects:
                    for obj in result.hallucinated_objects:
                        st.markdown(f"<span style='color: #E74C3C; font-size: 1.1rem;'>✗ {obj}</span>", unsafe_allow_html=True)
                else:
                    st.markdown("_No hallucinations detected_")
            
            st.markdown("---")
            
            # All detected objects
            if result.detected_objects:
                st.markdown("### 🤖 All Objects Detected in Image")
                obj_data = [
                    {
                        "Object": obj.class_name,
                        "Confidence": f"{obj.confidence:.2%}",
                        "Status": "✓ Claimed" if obj.class_name in result.verified_objects else "Extra"
                    }
                    for obj in result.detected_objects
                ]
                st.dataframe(pd.DataFrame(obj_data), use_container_width=True)
                
                st.info(
                    f"💡 **Tip:** {len(result.detected_objects)} objects were detected with "
                    f"confidence ≥ {confidence_thresh:.0%}. Adjust the threshold slider to see more or fewer objects."
                )
    
    else:
        st.info("💡 Select a detection mode above to get started.")
