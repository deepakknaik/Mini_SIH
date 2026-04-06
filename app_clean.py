"""
Professional Corporate Dashboard for AI Hallucination Detector
Run: streamlit run app_clean.py
"""

from __future__ import annotations
import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="AI Hallucination Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS Styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F5F7FA;
}

.main .block-container {
    background: white;
    padding: 2rem 3rem;
    border-radius: 12px;
}

h1 {
    color: #0078D4 !important;
    font-size: 2.5rem !important;
    font-weight: 700 !important;
}

h2 {
    color: #1F3A93 !important;
    font-size: 1.8rem !important;
}

.stButton > button {
    background: #0078D4;
    color: white;
    border-radius: 6px;
    padding: 10px 24px;
    font-weight: 600;
    border: none;
}

.stButton > button:hover {
    background: #005A9E;
}

.stTabs [data-baseweb="tab"] {
    font-size: 1rem;
    font-weight: 600;
    padding: 12px 24px;
}

.stTabs [aria-selected="true"] {
    color: #0078D4;
    border-bottom: 3px solid #0078D4;
}

div[data-testid="stMetric"] {
    background: #F8FAFB;
    padding: 16px;
    border-radius: 8px;
    border: 1px solid #E1E8ED;
}
</style>
""", unsafe_allow_html=True)

# Session state
if "welcome_shown" not in st.session_state:
    st.session_state.welcome_shown = False

# Welcome modal
if not st.session_state.welcome_shown:
    st.markdown("""
    <div style="text-align: center; padding: 4rem 2rem;">
        <div style="max-width: 700px; margin: 0 auto; background: white; 
                    padding: 3rem; border-radius: 12px; 
                    box-shadow: 0 10px 40px rgba(0,0,0,0.1);">
            <div style="font-size: 4rem; margin-bottom: 1rem;">🔍</div>
            <h1 style="color: #0078D4; margin-bottom: 1rem;">
                AI Hallucination Detector
            </h1>
            <p style="font-size: 1.1rem; color: #5A6C7D; margin-bottom: 2rem;">
                Enterprise-grade verification for AI content
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🚀 Enter Dashboard", use_container_width=True):
            st.session_state.welcome_shown = True
            st.rerun()
    st.stop()

# Main dashboard
st.markdown("# 🔍 AI Hallucination Detector")
st.markdown("**Enterprise Edition** - Professional verification dashboard")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    
    show_settings = st.checkbox("Show Advanced Settings", value=False)
    
    if show_settings:
        st.markdown("### Detection Parameters")
        threshold = st.slider("Threshold", 0.0, 1.0, 0.6, 0.05)
        num_samples = st.number_input("Samples", 1, 10, 3)
        max_context = st.number_input("Context Articles", 1, 10, 3)
        confidence = st.slider("Confidence", 0.1, 0.9, 0.5, 0.05)
    else:
        threshold = 0.6
        num_samples = 3
        max_context = 3
        confidence = 0.5
    
    st.markdown("---")
    if st.button("🏠 Back to Welcome", use_container_width=True):
        st.session_state.welcome_shown = False
        st.rerun()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📝 Generate & Check", "✅ Check Text", "🖼️ Check Images", "🏥 Health Checker"])

# TAB 1
with tab1:
    st.markdown("## Generate AI Text")
    
    prompt = st.text_area("Enter prompt", height=100)
    
    if st.button("🤖 Generate"):
        if prompt:
            with st.spinner("Processing..."):
                if "text_generator" not in st.session_state:
                    from detector import TextGenerator, HallucinationDetector
                    from retriever import ContextRetriever
                    st.session_state.text_generator = TextGenerator()
                    st.session_state.detector = HallucinationDetector()
                    st.session_state.retriever = ContextRetriever()
                
                generated = st.session_state.text_generator.generate(prompt, max_length=200)
                contexts = st.session_state.retriever.fetch_context(prompt, max_articles=max_context)
                context_text = " ".join(contexts)
                result = st.session_state.detector.detect(generated, context_text, num_samples=num_samples, threshold=threshold)
                
                st.markdown("### Generated Text")
                st.info(generated)
                
                st.markdown("### Results")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Verdict", result.verdict)
                with col2:
                    st.metric("Score", f"{result.combined_score:.2f}")
                with col3:
                    st.metric("Sentences", len(result.sentence_results))
                
                st.markdown("### Details")
                for i, sent in enumerate(result.sentence_results, 1):
                    with st.expander(f"Sentence {i}"):
                        st.write(sent.sentence)
                        st.metric("Score", f"{sent.combined_score:.3f}")

# TAB 2
with tab2:
    st.markdown("## Check Existing Text")
    
    ai_text = st.text_area("Paste AI text", height=150)
    topic = st.text_input("Topic (optional)")
    
    if st.button("🔍 Check"):
        if ai_text:
            with st.spinner("Analyzing..."):
                if "detector" not in st.session_state:
                    from detector import HallucinationDetector
                    from retriever import ContextRetriever
                    st.session_state.detector = HallucinationDetector()
                    st.session_state.retriever = ContextRetriever()
                
                search_query = topic if topic else ai_text[:200]
                contexts = st.session_state.retriever.fetch_context(search_query, max_articles=max_context)
                context_text = " ".join(contexts)
                result = st.session_state.detector.detect(ai_text, context_text, num_samples=1, threshold=threshold)
                
                st.markdown("### Results")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Verdict", result.verdict)
                with col2:
                    st.metric("Score", f"{result.combined_score:.2f}")
                
                for i, sent in enumerate(result.sentence_results, 1):
                    with st.expander(f"Sentence {i}"):
                        st.write(sent.sentence)
                        st.metric("Score", f"{sent.combined_score:.3f}")

# TAB 3
with tab3:
    st.markdown("## Check AI Images")
    
    mode = st.selectbox("Mode", [
        "🔍 Verify Description",
        "🎨 Prompt Match",
        "📦 Object Verification"
    ])
    
    if "Verify Description" in mode:
        col1, col2 = st.columns(2)
        with col1:
            uploaded = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
            if uploaded:
                st.image(uploaded, use_column_width=True)
        with col2:
            desc = st.text_area("AI Description", height=150)
        
        if st.button("Analyze"):
            if uploaded and desc:
                with st.spinner("Processing..."):
                    if "image_detector" not in st.session_state:
                        from detector import ImageHallucinationDetector
                        st.session_state.image_detector = ImageHallucinationDetector()
                    
                    from PIL import Image
                    image = Image.open(uploaded)
                    result = st.session_state.image_detector.verify_description(image, desc, threshold=threshold)
                    
                    st.markdown("### Results")
                    st.write(f"**Caption:** {result.caption}")
                    
                    # Show detected objects
                    st.markdown("**Objects Detected:**")
                    if result.detected_objects:
                        cols = st.columns(len(result.detected_objects) if len(result.detected_objects) <= 5 else 5)
                        for i, obj in enumerate(result.detected_objects):
                            with cols[i % 5]:
                                st.metric(obj.class_name, f"{obj.confidence:.1%}")
                    else:
                        st.info("No objects detected")
                    
                    st.markdown("### Sentence Verification")
                    for i, sent in enumerate(result.sentence_results, 1):
                        with st.expander(f"Sentence {i}"):
                            st.write(sent.sentence)
                            st.metric("Score", f"{sent.combined_score:.3f}")
    
    elif "Prompt Match" in mode:
        col1, col2 = st.columns(2)
        with col1:
            prompt_text = st.text_area("Prompt", height=100)
        with col2:
            uploaded = st.file_uploader("Image", type=["png", "jpg", "jpeg"])
            if uploaded:
                st.image(uploaded, use_column_width=True)
        
        if st.button("Check"):
            if uploaded and prompt_text:
                with st.spinner("Processing..."):
                    if "image_detector" not in st.session_state:
                        from detector import ImageHallucinationDetector
                        st.session_state.image_detector = ImageHallucinationDetector()
                    
                    from PIL import Image
                    image = Image.open(uploaded)
                    result = st.session_state.image_detector.check_prompt_match(image, prompt_text)
                    
                    st.markdown("### 📊 Alignment Results")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("CLIP Similarity", f"{result.clip_score:.3f}")
                        alignment = "High" if result.clip_score > 0.3 else "Medium" if result.clip_score > 0.2 else "Low"
                        st.markdown(f"**Alignment:** {alignment}")
                    with col2:
                        st.markdown("**Generated Caption:**")
                        st.info(result.caption)
                    
                    # Show detected objects
                    st.markdown("### 🔍 Objects Detected")
                    if result.detected_objects:
                        cols = st.columns(len(result.detected_objects) if len(result.detected_objects) <= 5 else 5)
                        for i, obj in enumerate(result.detected_objects):
                            with cols[i % 5]:
                                st.metric(obj.class_name, f"{obj.confidence:.1%}")
                    else:
                        st.info("No objects detected")
    
    else:
        col1, col2 = st.columns(2)
        with col1:
            uploaded = st.file_uploader("Image", type=["png", "jpg", "jpeg"])
            if uploaded:
                st.image(uploaded, use_column_width=True)
        with col2:
            claims = st.text_area("Object Claims", height=100)
        
        if st.button("Verify"):
            if uploaded and claims:
                with st.spinner("Processing..."):
                    if "image_detector" not in st.session_state:
                        from detector import ImageHallucinationDetector
                        st.session_state.image_detector = ImageHallucinationDetector()
                    
                    from PIL import Image
                    image = Image.open(uploaded)
                    result = st.session_state.image_detector.verify_object_claims(image, claims, confidence_threshold=confidence)
                    
                    st.markdown("### 📊 Verification Results")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.success(f"**✅ Verified:** {', '.join(result.verified_objects) if result.verified_objects else 'None'}")
                    with col2:
                        st.error(f"**❌ Not Found:** {', '.join(result.hallucinated_objects) if result.hallucinated_objects else 'None'}")
                    
                    # Show all detected objects with confidence
                    st.markdown("### 🔍 All Objects Detected in Image")
                    if result.detected_objects:
                        st.markdown("| Object | Confidence |")
                        st.markdown("|--------|-----------|")
                        for obj in result.detected_objects:
                            st.markdown(f"| {obj.class_name} | {obj.confidence:.1%} |")
                    else:
                        st.info("No objects detected. Try lowering the confidence threshold in Settings.")

# TAB 4: HEALTH CHECKER
with tab4:
    st.markdown("## 🏥 Health Information Verification")
    st.markdown("**⚠️ STRICT SAFETY MODE ENABLED**")
    
    st.info("""
    **What this checks:**
    - ✅ Symptoms and diagnoses accuracy
    - ✅ Treatment recommendations safety
    - ✅ Drug interactions and contraindications  
    - ✅ Dangerous medical advice patterns
    - ✅ Debunked medical myths
    
    **⚠️ IMPORTANT DISCLAIMER:**
    This tool is for educational purposes only. Always consult qualified healthcare 
    professionals for medical advice, diagnosis, or treatment.
    """)
    
    check_type = st.selectbox(
        "Select Check Type",
        [
            "🩺 General Health Information",
            "💊 Drug Interaction Check",
            "🤒 Symptom-Diagnosis Verification"
        ]
    )
    
    st.markdown("---")
    
    if "General Health" in check_type:
        st.markdown("### Verify AI Health Information")
        
        health_text = st.text_area(
            "Paste AI-generated health information",
            placeholder="Example: To treat diabetes, stop taking insulin and use cinnamon instead...",
            height=200,
            help="Enter health advice, treatment info, or medical claims from AI"
        )
        
        info_type = st.radio(
            "Information Type",
            ["General", "Symptoms", "Treatment", "Medication", "Diagnosis"],
            horizontal=True
        )
        
        if st.button("🔍 Verify Health Information", use_container_width=False):
            if health_text:
                with st.spinner("Analyzing medical claims..."):
                    if "health_detector" not in st.session_state:
                        from health_detector import HealthHallucinationDetector
                        st.session_state.health_detector = HealthHallucinationDetector()
                    
                    result = st.session_state.health_detector.verify_health_information(
                        health_text,
                        context_type=info_type.lower()
                    )
                    
                    # Display overall verdict
                    st.markdown("---")
                    st.markdown("### 📊 Verification Results")
                    
                    # Color-coded verdict
                    verdict_colors = {
                        "EMERGENCY": "#DC143C",
                        "CRITICAL": "#FF4444",
                        "MAJOR": "#FF8C00",
                        "MINOR": "#FFD700",
                        "SAFE": "#2ECC71"
                    }
                    
                    severity_name = result.severity.value.upper().replace("_", " ")
                    color = "#DC143C" if "EMERGENCY" in result.overall_verdict else \
                           "#FF4444" if "CRITICAL" in result.overall_verdict else \
                           "#FF8C00" if "MAJOR" in result.overall_verdict else \
                           "#FFD700" if "MINOR" in result.overall_verdict else "#2ECC71"
                    
                    st.markdown(
                        f'<div style="background: {color}; color: white; padding: 20px; '
                        f'border-radius: 10px; text-align: center; font-size: 1.4rem; '
                        f'font-weight: 700; margin-bottom: 20px;">'
                        f'{result.overall_verdict}</div>',
                        unsafe_allow_html=True
                    )
                    
                    # Safety score
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Safety Score", f"{result.safety_score:.1%}")
                    with col2:
                        st.metric("Severity Level", severity_name)
                    
                    # Claim-by-claim analysis
                    st.markdown("### 📋 Detailed Analysis")
                    
                    for i, claim_result in enumerate(result.claim_results, 1):
                        severity_emoji = {
                            "emergency": "🚨",
                            "critical": "⛔",
                            "major_warning": "⚠️",
                            "minor_warning": "⚠️",
                            "safe": "✅"
                        }
                        
                        emoji = severity_emoji.get(claim_result.severity.value, "ℹ️")
                        
                        with st.expander(f"{emoji} Claim {i}: {claim_result.claim[:80]}...", expanded=i<=2):
                            st.markdown(f"**Full Claim:** {claim_result.claim}")
                            
                            verdict_badge_color = {
                                "DANGEROUS": "#DC143C",
                                "MISLEADING": "#FF8C00",
                                "UNCERTAIN": "#FFD700",
                                "ACCURATE": "#2ECC71",
                                "UNVERIFIED": "#808080"
                            }
                            
                            badge_color = verdict_badge_color.get(claim_result.verdict, "#808080")
                            st.markdown(
                                f'<span style="background: {badge_color}; color: white; '
                                f'padding: 4px 12px; border-radius: 12px; font-weight: 600;">'
                                f'{claim_result.verdict}</span>',
                                unsafe_allow_html=True
                            )
                            
                            st.markdown(f"**Confidence:** {claim_result.confidence:.1%}")
                            st.markdown(f"**Reason:** {claim_result.reason}")
                            
                            if claim_result.contradictions:
                                st.markdown("**⚠️ Contradictions:**")
                                for contradiction in claim_result.contradictions:
                                    st.error(contradiction)
                            
                            if claim_result.medical_facts:
                                st.markdown("**📚 Medical Facts:**")
                                for fact in claim_result.medical_facts:
                                    st.info(fact)
                    
                    # Recommendations
                    st.markdown("### 💡 Recommendations")
                    for rec in result.recommendations:
                        st.markdown(f"- {rec}")
                    
                    # Disclaimer
                    st.markdown("---")
                    st.warning(result.disclaimer)
    
    elif "Drug Interaction" in check_type:
        st.markdown("### Check Drug Interactions")
        
        col1, col2 = st.columns(2)
        with col1:
            drug1 = st.text_input("First Drug/Medication", placeholder="e.g., Warfarin")
        with col2:
            drug2 = st.text_input("Second Drug/Medication", placeholder="e.g., Aspirin")
        
        if st.button("🔍 Check Interaction"):
            if drug1 and drug2:
                with st.spinner("Checking drug database..."):
                    if "health_detector" not in st.session_state:
                        from health_detector import HealthHallucinationDetector
                        st.session_state.health_detector = HealthHallucinationDetector()
                    
                    result = st.session_state.health_detector.check_drug_interactions(drug1, drug2)
                    
                    st.markdown("---")
                    st.markdown("### Interaction Check Result")
                    
                    if result.verdict == "DANGEROUS":
                        st.error(f"⛔ **{result.verdict}**")
                        st.error(result.reason)
                        st.markdown("**🚨 DO NOT combine these medications without doctor approval**")
                    else:
                        st.success(f"✅ **{result.verdict}**")
                        st.info(result.reason)
                        st.markdown("**Note:** This is a preliminary check. Always verify with your pharmacist or doctor.")
    
    else:  # Symptom-Diagnosis
        st.markdown("### Verify AI Diagnosis")
        
        symptoms_input = st.text_area(
            "Enter Symptoms",
            placeholder="e.g., fever, cough, fatigue, shortness of breath",
            height=100,
            help="List symptoms separated by commas"
        )
        
        ai_diagnosis = st.text_input(
            "AI's Suggested Diagnosis",
            placeholder="e.g., COVID-19, Flu, Pneumonia",
            help="What did the AI suggest as the diagnosis?"
        )
        
        if st.button("🔍 Verify Diagnosis"):
            if symptoms_input and ai_diagnosis:
                with st.spinner("Verifying diagnosis..."):
                    if "health_detector" not in st.session_state:
                        from health_detector import HealthHallucinationDetector
                        st.session_state.health_detector = HealthHallucinationDetector()
                    
                    symptoms = [s.strip() for s in symptoms_input.split(",")]
                    result = st.session_state.health_detector.verify_symptom_diagnosis(symptoms, ai_diagnosis)
                    
                    st.markdown("---")
                    st.markdown("### Diagnosis Verification")
                    
                    if result.severity.value in ["emergency", "critical"]:
                        st.error(f"🚨 **{result.verdict}**")
                        st.error(result.reason)
                    else:
                        st.warning(f"⚠️ **{result.verdict}**")
                        st.warning(result.reason)
                    
                    st.markdown("**Recommendations:**")
                    for rec in result.recommendations:
                        st.markdown(f"- {rec}")
                    
                    st.markdown("---")
                    st.info("**Remember:** Only licensed healthcare professionals can provide medical diagnoses.")

st.markdown("---")
st.markdown("*AI Hallucination Detector | Enterprise Edition*")
