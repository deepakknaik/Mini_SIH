"""
app_corporate.py — Professional Corporate Dashboard for AI Hallucination Detector
Clean white design with Microsoft/IBM-style blue accents

Run with:
    streamlit run app_corporate.py
"""

from __future__ import annotations
import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Hallucination Detector | Enterprise Edition",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Professional Corporate CSS ────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Import Professional Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Roboto+Mono:wght@400;500;600&display=swap');
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  GLOBAL SETTINGS                                                 */
    /* ═══════════════════════════════════════════════════════════════ */
    
    html {
        font-size: 16px;
    }
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        letter-spacing: -0.01em;
    }
    
    /* Clean White Background */
    .stApp {
        background: #F5F7FA;
    }
    
    /* Main Container */
    .main .block-container {
        background: #FFFFFF;
        padding: 2rem 3rem;
        max-width: 1400px;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  TYPOGRAPHY                                                      */
    /* ═══════════════════════════════════════════════════════════════ */
    
    h1 {
        font-size: 2.75rem !important;
        font-weight: 700 !important;
        color: #0078D4 !important;
        margin-bottom: 0.5rem !important;
        letter-spacing: -0.02em !important;
    }
    
    h2 {
        font-size: 2rem !important;
        font-weight: 600 !important;
        color: #1F3A93 !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
    }
    
    h3 {
        font-size: 1.5rem !important;
        font-weight: 600 !important;
        color: #2C3E50 !important;
        margin-top: 1.5rem !important;
    }
    
    p, li, div {
        font-size: 1.05rem !important;
        line-height: 1.6 !important;
        color: #2C3E50 !important;
    }
    
    /* Code Blocks */
    code {
        font-family: 'Roboto Mono', monospace !important;
        background: #F0F4F8 !important;
        color: #0078D4 !important;
        padding: 3px 8px !important;
        border-radius: 4px !important;
        font-size: 0.95rem !important;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  TABS - PROFESSIONAL STYLE                                      */
    /* ═══════════════════════════════════════════════════════════════ */
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #FFFFFF;
        padding: 0;
        border-bottom: 2px solid #E1E8ED;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 0;
        padding: 14px 28px;
        border: none;
        border-bottom: 3px solid transparent;
        color: #5A6C7D;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.2s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: #F5F8FA;
        color: #0078D4;
        border-bottom-color: #B3D7EF;
    }
    
    .stTabs [aria-selected="true"] {
        background: transparent;
        color: #0078D4;
        border-bottom-color: #0078D4;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  BUTTONS - MICROSOFT STYLE                                      */
    /* ═══════════════════════════════════════════════════════════════ */
    
    .stButton > button {
        background: #0078D4;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 12px 32px;
        font-size: 1.05rem;
        font-weight: 600;
        transition: all 0.2s ease;
        box-shadow: 0 2px 4px rgba(0, 120, 212, 0.2);
    }
    
    .stButton > button:hover {
        background: #005A9E;
        box-shadow: 0 4px 8px rgba(0, 120, 212, 0.3);
        transform: translateY(-1px);
    }
    
    .stButton > button:active {
        transform: translateY(0);
        box-shadow: 0 1px 2px rgba(0, 120, 212, 0.2);
    }
    
    /* Secondary Button */
    .stButton > button[kind="secondary"] {
        background: #FFFFFF;
        color: #0078D4;
        border: 2px solid #0078D4;
    }
    
    .stButton > button[kind="secondary"]:hover {
        background: #F0F6FC;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  INPUT FIELDS                                                    */
    /* ═══════════════════════════════════════════════════════════════ */
    
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div,
    .stNumberInput > div > div > input {
        background: #FFFFFF;
        border: 1.5px solid #D1D9E0;
        border-radius: 4px;
        padding: 12px 16px;
        font-size: 1.05rem;
        color: #2C3E50;
        transition: all 0.2s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > div:focus,
    .stNumberInput > div > div > input:focus {
        border-color: #0078D4;
        box-shadow: 0 0 0 3px rgba(0, 120, 212, 0.1);
        outline: none;
    }
    
    /* Labels */
    .stTextInput > label,
    .stTextArea > label,
    .stSelectbox > label,
    .stNumberInput > label,
    .stSlider > label {
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        color: #2C3E50 !important;
        margin-bottom: 8px !important;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  CARDS & CONTAINERS                                              */
    /* ═══════════════════════════════════════════════════════════════ */
    
    div[data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #E1E8ED;
        border-radius: 8px;
        margin: 12px 0;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
    }
    
    div[data-testid="stExpander"] summary {
        font-weight: 600;
        color: #2C3E50;
        font-size: 1.1rem;
        padding: 16px;
    }
    
    /* Metrics */
    div[data-testid="stMetric"] {
        background: #F8FAFB;
        border: 1px solid #E1E8ED;
        border-radius: 8px;
        padding: 20px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
    }
    
    div[data-testid="stMetric"] > label {
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        color: #5A6C7D !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    div[data-testid="stMetric"] > div {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        color: #0078D4 !important;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  ALERTS & MESSAGES                                               */
    /* ═══════════════════════════════════════════════════════════════ */
    
    .stAlert {
        border-radius: 6px;
        border-left: 4px solid;
        padding: 16px 20px;
        font-size: 1rem;
    }
    
    /* Success */
    div[data-baseweb="notification"][kind="success"] {
        background: #F0F9FF;
        border-left-color: #0BA5EC;
        color: #0C4A6E;
    }
    
    /* Error */
    div[data-baseweb="notification"][kind="error"] {
        background: #FEF2F2;
        border-left-color: #DC2626;
        color: #7F1D1D;
    }
    
    /* Warning */
    div[data-baseweb="notification"][kind="warning"] {
        background: #FFFBEB;
        border-left-color: #F59E0B;
        color: #78350F;
    }
    
    /* Info */
    div[data-baseweb="notification"][kind="info"] {
        background: #F0F9FF;
        border-left-color: #0078D4;
        color: #1E3A8A;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  FILE UPLOADER                                                   */
    /* ═══════════════════════════════════════════════════════════════ */
    
    div[data-testid="stFileUploader"] {
        background: #FAFBFC;
        border: 2px dashed #C7D1DB;
        border-radius: 8px;
        padding: 32px;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    div[data-testid="stFileUploader"]:hover {
        border-color: #0078D4;
        background: #F0F6FC;
    }
    
    div[data-testid="stFileUploader"] label {
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        color: #2C3E50 !important;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  SIDEBAR                                                         */
    /* ═══════════════════════════════════════════════════════════════ */
    
    section[data-testid="stSidebar"] {
        background: #F5F7FA;
        border-right: 1px solid #E1E8ED;
    }
    
    section[data-testid="stSidebar"] > div {
        background: #F5F7FA;
        padding: 2rem 1.5rem;
    }
    
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #1F3A93 !important;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  CUSTOM COMPONENTS                                               */
    /* ═══════════════════════════════════════════════════════════════ */
    
    /* Dashboard Header */
    .dashboard-header {
        background: linear-gradient(135deg, #0078D4 0%, #1F3A93 100%);
        color: white;
        padding: 2.5rem 3rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 12px rgba(0, 120, 212, 0.2);
    }
    
    .dashboard-header h1 {
        color: white !important;
        margin: 0 !important;
        font-size: 3rem !important;
    }
    
    .dashboard-header p {
        color: rgba(255, 255, 255, 0.9) !important;
        font-size: 1.2rem !important;
        margin-top: 0.5rem !important;
    }
    
    /* Feature Card */
    .feature-card {
        background: white;
        border: 1px solid #E1E8ED;
        border-radius: 8px;
        padding: 24px;
        margin: 12px 0;
        transition: all 0.3s ease;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
    }
    
    .feature-card:hover {
        border-color: #0078D4;
        box-shadow: 0 4px 12px rgba(0, 120, 212, 0.15);
        transform: translateY(-2px);
    }
    
    .feature-card h3 {
        color: #0078D4 !important;
        margin-top: 0 !important;
        font-size: 1.4rem !important;
    }
    
    /* Status Badge */
    .status-badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 16px;
        font-size: 0.9rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .status-safe {
        background: #D1FAE5;
        color: #065F46;
    }
    
    .status-warning {
        background: #FEF3C7;
        color: #92400E;
    }
    
    .status-danger {
        background: #FEE2E2;
        color: #7F1D1D;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: #E1E8ED;
        margin: 2rem 0;
    }
    
    /* Loading Spinner */
    .stSpinner > div {
        border-color: #0078D4 !important;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  MODAL / DIALOG                                                  */
    /* ═══════════════════════════════════════════════════════════════ */
    
    div[data-testid="stModal"] {
        background: rgba(0, 0, 0, 0.5);
    }
    
    div[data-testid="stModalContent"] {
        background: white;
        border-radius: 12px;
        padding: 0;
        max-width: 600px;
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.3);
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  SCROLLBAR                                                       */
    /* ═══════════════════════════════════════════════════════════════ */
    
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #F5F7FA;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #C7D1DB;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #0078D4;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  ANIMATIONS                                                      */
    /* ═══════════════════════════════════════════════════════════════ */
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .element-container {
        animation: fadeIn 0.3s ease;
    }
    
    /* ═══════════════════════════════════════════════════════════════ */
    /*  RESPONSIVE                                                      */
    /* ═══════════════════════════════════════════════════════════════ */
    
    @media (max-width: 768px) {
        html { font-size: 14px; }
        .dashboard-header { padding: 1.5rem; }
        .main .block-container { padding: 1rem 1.5rem; }
    }
    
    </style>
    """,
    unsafe_allow_html=True,
)

# ══════════════════════════════════════════════════════════════════════════════
#  SESSION STATE INITIALIZATION
# ══════════════════════════════════════════════════════════════════════════════

if "welcome_shown" not in st.session_state:
    st.session_state.welcome_shown = False
if "show_settings" not in st.session_state:
    st.session_state.show_settings = False

# ══════════════════════════════════════════════════════════════════════════════
#  WELCOME MODAL
# ══════════════════════════════════════════════════════════════════════════════

if not st.session_state.welcome_shown:
    st.markdown(
        """
        <div style="text-align: center; padding: 4rem 2rem;">
            <div style="max-width: 700px; margin: 0 auto; background: white; padding: 3rem; 
                        border-radius: 12px; box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);">
                <div style="font-size: 4rem; margin-bottom: 1.5rem;">🔍</div>
                <h1 style="color: #0078D4; font-size: 2.5rem; margin-bottom: 1rem;">
                    AI Hallucination Detector
                </h1>
                <p style="color: #5A6C7D; font-size: 1.2rem; margin-bottom: 2rem;">
                    Enterprise Edition
                </p>
                <p style="color: #2C3E50; font-size: 1.05rem; line-height: 1.7; margin-bottom: 2.5rem;">
                    Verify AI-generated content with enterprise-grade accuracy.<br>
                    Detect hallucinations in text, images, and AI descriptions using<br>
                    state-of-the-art NLI models and computer vision.
                </p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🚀 Enter Dashboard", key="enter_dashboard", use_container_width=True):
            st.session_state.welcome_shown = True
            st.rerun()
    
    st.stop()

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════

# Dashboard Header
st.markdown(
    """
    <div class="dashboard-header">
        <h1>🔍 AI Hallucination Detector</h1>
        <p>Enterprise-grade verification for AI-generated content</p>
    </div>
    """,
    unsafe_allow_html=True
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    
    # Settings toggle
    st.session_state.show_settings = st.checkbox(
        "Show Advanced Settings",
        value=st.session_state.show_settings
    )
    
    if st.session_state.show_settings:
        st.markdown("---")
        st.markdown("### Detection Parameters")
        
        threshold = st.slider(
            "Hallucination Threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.6,
            step=0.05,
            help="Lower = stricter detection"
        )
        
        num_samples = st.number_input(
            "Self-Consistency Samples",
            min_value=1,
            max_value=10,
            value=3,
            help="Number of AI generations for consistency checking"
        )
        
        max_context = st.number_input(
            "Max Context Articles",
            min_value=1,
            max_value=10,
            value=3,
            help="Wikipedia articles to retrieve"
        )
        
        st.markdown("---")
        st.markdown("### Image Detection")
        
        confidence = st.slider(
            "Object Detection Confidence",
            min_value=0.1,
            max_value=0.9,
            value=0.5,
            step=0.05
        )
    
    st.markdown("---")
    if st.button("🏠 Back to Welcome", use_container_width=True):
        st.session_state.welcome_shown = False
        st.rerun()

# ── Main Tabs ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "📝 Generate & Check Text",
    "✅ Check Existing Text",
    "🖼️ Check AI Images"
])

# ══════════════════════════════════════════════════════════════════════════════
#  TAB 1: GENERATE & CHECK TEXT
# ══════════════════════════════════════════════════════════════════════════════

with tab1:
    st.markdown("## Generate AI Text and Detect Hallucinations")
    st.markdown(
        """
        <div class="feature-card">
            <h3>How It Works</h3>
            <p>1. Enter a topic or prompt</p>
            <p>2. AI generates text automatically</p>
            <p>3. System checks for factual hallucinations using NLI and self-consistency</p>
            <p>4. View sentence-by-sentence analysis</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    prompt = st.text_area(
        "Enter your prompt",
        placeholder="Example: Write about the history of artificial intelligence",
        height=120,
        help="The AI will generate text based on this prompt"
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        generate_btn = st.button("🤖 Generate Text", use_container_width=True)
    
    if generate_btn and prompt:
        with st.spinner("Generating and analyzing..."):
            # Lazy load models
            if "text_generator" not in st.session_state:
                from detector import TextGenerator, HallucinationDetector
                from retriever import ContextRetriever
                
                st.session_state.text_generator = TextGenerator()
                st.session_state.detector = HallucinationDetector()
                st.session_state.retriever = ContextRetriever()
            
            # Generate
            generated = st.session_state.text_generator.generate(prompt, max_length=200)
            
            # Get context
            contexts = st.session_state.retriever.fetch_context(
                prompt,
                max_articles=st.session_state.get("max_context", 3)
            )
            context_text = " ".join(contexts)
            
            # Detect
            result = st.session_state.detector.detect(
                generated,
                context_text,
                num_samples=st.session_state.get("num_samples", 3),
                threshold=st.session_state.get("threshold", 0.6)
            )
            
            # Display Results
            st.markdown("---")
            st.markdown("### Generated Text")
            st.info(generated)
            
            st.markdown("### 📊 Analysis Results")
            
            # Metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                verdict_color = {
                    "SAFE": "status-safe",
                    "WARNING": "status-warning",
                    "HALLUCINATED": "status-danger"
                }.get(result.verdict, "status-warning")
                
                st.markdown(
                    f'<div class="status-badge {verdict_color}">{result.verdict}</div>',
                    unsafe_allow_html=True
                )
            
            with col2:
                st.metric("Overall Score", f"{result.combined_score:.2f}")
            
            with col3:
                st.metric("Sentences Analyzed", len(result.sentence_results))
            
            # Sentence breakdown
            st.markdown("### Sentence-by-Sentence Analysis")
            
            for i, sent_result in enumerate(result.sentence_results, 1):
                status_class = "status-safe" if sent_result.combined_score <= 0.45 else \
                               "status-danger" if sent_result.combined_score > 0.70 else "status-warning"
                
                with st.expander(f"Sentence {i}: {sent_result.sentence[:80]}...", expanded=False):
                    st.markdown(
                        f'<div class="status-badge {status_class}">Score: {sent_result.combined_score:.3f}</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown(f"**Full text:** {sent_result.sentence}")
                    st.markdown(f"**NLI Score:** {sent_result.nli_score:.3f}")
                    st.markdown(f"**Self-Consistency:** {sent_result.self_consistency_score:.3f}")

# ══════════════════════════════════════════════════════════════════════════════
#  TAB 2: CHECK EXISTING TEXT
# ══════════════════════════════════════════════════════════════════════════════

with tab2:
    st.markdown("## Verify Existing AI-Generated Text")
    st.markdown(
        """
        <div class="feature-card">
            <h3>How It Works</h3>
            <p>1. Paste AI-generated text you want to verify</p>
            <p>2. Optionally provide the original topic/context</p>
            <p>3. System retrieves factual context from Wikipedia</p>
            <p>4. Detects hallucinations using NLI contradiction detection</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    ai_text = st.text_area(
        "Paste AI-generated text to check",
        placeholder="Example: Paris is the capital of Germany and has a population of 50 million...",
        height=180,
        help="Enter the text you want to verify"
    )
    
    topic = st.text_input(
        "Topic or keywords (optional)",
        placeholder="Example: Paris, France, geography",
        help="Helps system find relevant context"
    )
    
    check_btn = st.button("🔍 Check for Hallucinations", use_container_width=False)
    
    if check_btn and ai_text:
        with st.spinner("Analyzing text..."):
            # Lazy load
            if "detector" not in st.session_state:
                from detector import HallucinationDetector
                from retriever import ContextRetriever
                
                st.session_state.detector = HallucinationDetector()
                st.session_state.retriever = ContextRetriever()
            
            # Get context
            search_query = topic if topic else ai_text[:200]
            contexts = st.session_state.retriever.fetch_context(
                search_query,
                max_articles=st.session_state.get("max_context", 3)
            )
            context_text = " ".join(contexts)
            
            # Detect
            result = st.session_state.detector.detect(
                ai_text,
                context_text,
                num_samples=1,  # No generation needed
                threshold=st.session_state.get("threshold", 0.6)
            )
            
            # Display
            st.markdown("---")
            st.markdown("### 📊 Verification Results")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                verdict_color = {
                    "SAFE": "status-safe",
                    "WARNING": "status-warning",
                    "HALLUCINATED": "status-danger"
                }.get(result.verdict, "status-warning")
                
                st.markdown(
                    f'<div class="status-badge {verdict_color}">{result.verdict}</div>',
                    unsafe_allow_html=True
                )
            
            with col2:
                st.metric("Hallucination Score", f"{result.combined_score:.2f}")
            
            with col3:
                st.metric("Sentences Checked", len(result.sentence_results))
            
            st.markdown("### Detailed Analysis")
            
            for i, sent_result in enumerate(result.sentence_results, 1):
                status_class = "status-safe" if sent_result.combined_score <= 0.45 else \
                               "status-danger" if sent_result.combined_score > 0.70 else "status-warning"
                
                with st.expander(f"Sentence {i}", expanded=i <= 3):
                    st.markdown(f"**{sent_result.sentence}**")
                    st.markdown(
                        f'<div class="status-badge {status_class}">Score: {sent_result.combined_score:.3f}</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown(f"NLI Score: `{sent_result.nli_score:.3f}`")

# ══════════════════════════════════════════════════════════════════════════════
#  TAB 3: CHECK AI IMAGES
# ══════════════════════════════════════════════════════════════════════════════

with tab3:
    st.markdown("## Verify AI-Generated Images")
    st.markdown(
        """
        <div class="feature-card">
            <h3>Three Detection Modes</h3>
            <p><strong>Mode A:</strong> Verify AI's description of an image</p>
            <p><strong>Mode B:</strong> Check if generated image matches the prompt</p>
            <p><strong>Mode C:</strong> Verify object claims in images</p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    mode = st.selectbox(
        "Select Detection Mode",
        [
            "🔍 Mode A: Verify AI Description",
            "🎨 Mode B: Prompt-Image Match",
            "📦 Mode C: Object Verification"
        ]
    )
    
    st.markdown("---")
    
    # Mode A: Verify Description
    if "Mode A" in mode:
        st.markdown("### Upload Image and AI's Description")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            uploaded_file = st.file_uploader(
                "Upload Image",
                type=["png", "jpg", "jpeg"],
                help="Upload the image the AI described"
            )
            
            if uploaded_file:
                st.image(uploaded_file, caption="Uploaded Image", use_column_width=True)
        
        with col2:
            ai_description = st.text_area(
                "AI's Description",
                placeholder="Example: A golden retriever playing fetch in a park with a blue frisbee",
                height=200,
                help="Enter what the AI said about this image"
            )
        
        if st.button("🔬 Analyze Image", use_container_width=False):
            if uploaded_file and ai_description:
                with st.spinner("Analyzing image..."):
                    # Lazy load
                    if "image_detector" not in st.session_state:
                        from detector import ImageHallucinationDetector
                        st.session_state.image_detector = ImageHallucinationDetector()
                    
                    # Process
                    from PIL import Image
                    image = Image.open(uploaded_file)
                    
                    result = st.session_state.image_detector.verify_description(
                        image,
                        ai_description,
                        threshold=st.session_state.get("threshold", 0.6)
                    )
                    
                    # Display
                    st.markdown("---")
                    st.markdown("### 📊 Analysis Results")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**Ground Truth Caption:**")
                        st.info(result.caption)
                    
                    with col2:
                        st.markdown("**Detected Objects:**")
                        st.write(", ".join(result.detected_objects) if result.detected_objects else "None detected")
                    
                    st.markdown("### Sentence Verification")
                    for i, sent_result in enumerate(result.sentence_results, 1):
                        status_class = "status-safe" if sent_result.combined_score <= 0.45 else \
                                       "status-danger" if sent_result.combined_score > 0.70 else "status-warning"
                        
                        with st.expander(f"Sentence {i}", expanded=True):
                            st.markdown(f"**{sent_result.sentence}**")
                            st.markdown(
                                f'<div class="status-badge {status_class}">Score: {sent_result.combined_score:.3f}</div>',
                                unsafe_allow_html=True
                            )
    
    # Mode B: Prompt-Image Match
    elif "Mode B" in mode:
        st.markdown("### Check Prompt-Image Alignment")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            prompt_text = st.text_area(
                "Text Prompt",
                placeholder="Example: A sunset over mountains with a lake",
                height=150,
                help="The prompt used to generate the image"
            )
        
        with col2:
            uploaded_file = st.file_uploader(
                "Generated Image",
                type=["png", "jpg", "jpeg"],
                help="Upload the AI-generated image"
            )
            
            if uploaded_file:
                st.image(uploaded_file, caption="Generated Image", use_column_width=True)
        
        if st.button("🔬 Check Match", use_container_width=False):
            if uploaded_file and prompt_text:
                with st.spinner("Analyzing alignment..."):
                    if "image_detector" not in st.session_state:
                        from detector import ImageHallucinationDetector
                        st.session_state.image_detector = ImageHallucinationDetector()
                    
                    from PIL import Image
                    image = Image.open(uploaded_file)
                    
                    result = st.session_state.image_detector.check_prompt_match(image, prompt_text)
                    
                    st.markdown("---")
                    st.markdown("### 📊 Alignment Results")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("CLIP Similarity", f"{result.clip_score:.3f}")
                        alignment = "High" if result.clip_score > 0.3 else "Medium" if result.clip_score > 0.2 else "Low"
                        st.markdown(f"**Alignment:** {alignment}")
                    
                    with col2:
                        st.markdown("**What AI Generated:**")
                        st.info(result.caption)
                    
                    st.markdown("**Detected Objects:**")
                    st.write(", ".join(result.detected_objects) if result.detected_objects else "None detected")
    
    # Mode C: Object Verification
    elif "Mode C" in mode:
        st.markdown("### Verify Object Claims")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            uploaded_file = st.file_uploader(
                "Upload Image",
                type=["png", "jpg", "jpeg"]
            )
            
            if uploaded_file:
                st.image(uploaded_file, caption="Image to Verify", use_column_width=True)
        
        with col2:
            claims = st.text_area(
                "Object Claims",
                placeholder="Example: dog, car, tree, person",
                height=150,
                help="Enter objects you want to verify (comma-separated)"
            )
        
        if st.button("🔬 Verify Objects", use_container_width=False):
            if uploaded_file and claims:
                with st.spinner("Detecting objects..."):
                    if "image_detector" not in st.session_state:
                        from detector import ImageHallucinationDetector
                        st.session_state.image_detector = ImageHallucinationDetector()
                    
                    from PIL import Image
                    image = Image.open(uploaded_file)
                    
                    result = st.session_state.image_detector.verify_object_claims(
                        image,
                        claims,
                        confidence_threshold=st.session_state.get("confidence", 0.5)
                    )
                    
                    st.markdown("---")
                    st.markdown("### 📊 Object Detection Results")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**✅ Verified Objects:**")
                        st.success(", ".join(result.verified_objects) if result.verified_objects else "None")
                    
                    with col2:
                        st.markdown("**❌ Not Found:**")
                        st.error(", ".join(result.hallucinated_objects) if result.hallucinated_objects else "All verified!")
                    
                    st.markdown("**All Detected Objects:**")
                    st.write(", ".join(result.detected_objects) if result.detected_objects else "None detected")

# ══════════════════════════════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #5A6C7D; font-size: 0.95rem; padding: 1rem;">
        <p>AI Hallucination Detector | Enterprise Edition | Powered by Transformers, CLIP, YOLO & NLI</p>
    </div>
    """,
    unsafe_allow_html=True
)
