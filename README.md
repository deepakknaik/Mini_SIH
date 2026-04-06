# 🔍 AI Hallucination Detector

A fully local, free **multimodal hallucination detection pipeline** with a **professional corporate UI**. Built with open-source models and Streamlit. Detects hallucinations in **text**, **images**, and **health information**.

## ✨ Features

### 🎨 Professional Corporate Interface
- **Clean White Design** - Microsoft/IBM-style professional dashboard
- **Blue Accent Colors** - Enterprise-grade color scheme
- **Card-Based Layout** - Organized, scannable interface
- **Welcome Modal** - Smooth onboarding experience
- **Collapsible Settings** - Advanced options hidden by default
- **Responsive Layout** - Beautiful on all screen sizes

### 📝 Text Hallucination Detection
1. **Generate & Analyze** — Generate text with DistilGPT-2 and check for hallucinations against Wikipedia
2. **Check AI Answers** — Verify answers from ChatGPT, Claude, Gemini, or any AI against ground truth

### 🖼️ Image Hallucination Detection
1. **Verify AI Descriptions** — Check if an AI's description of an image is accurate
2. **Check Prompt-Image Match** — Verify if a generated image matches its text prompt  
3. **Verify Object Claims** — Confirm if claimed objects actually exist in an image

### 🏥 Health Information Verification (NEW!)
1. **General Health Check** — Verify AI-generated health advice for accuracy and safety
2. **Drug Interaction Check** — Detect dangerous medication combinations
3. **Symptom-Diagnosis Verification** — Validate AI medical diagnoses
4. **Strict Safety Mode** — Flags potentially life-threatening misinformation
5. **5-Level Severity System** — From SAFE to EMERGENCY
6. **Medical Pattern Detection** — Catches dangerous advice, myths, controlled substances

⚠️ **Medical Disclaimer:** Health checker is for educational screening only. Always consult qualified healthcare professionals for medical advice.

## How it works

### Text Detection Pipeline
1. **Input** — You type a factual question or paste an AI's answer.
2. **Generate** — `distilgpt2` produces a response (and multiple stochastic samples for self-consistency).
3. **Retrieve** — Wikipedia is queried for real-world context on the topic.
4. **Score** — Each sentence is evaluated by two signals:
   - **NLI Score** — `typeform/distilbert-base-uncased-mnli` checks whether the sentence is *contradicted* by the Wikipedia context.
   - **Self-Consistency Score** — The sentence is cross-checked against the generated samples using the same NLI model.
   - **Combined**: `0.5 × NLI + 0.5 × Self-Consistency`
5. **Visualise** — Sentences are colour-coded and an interactive Plotly chart is rendered.

### Image Detection Pipeline
1. **Upload** — Upload an image and provide AI description/prompt/claims
2. **Analyze** — Models extract ground truth:
   - **BLIP** — Generates accurate image captions
   - **CLIP** — Computes text-image similarity
   - **YOLOv8** — Detects objects with bounding boxes
3. **Compare** — AI's claims are verified against detections
4. **Visualize** — Results show verified vs hallucinated elements

### Health Detection Pipeline (NEW!)
1. **Input** — Paste AI-generated health advice, drug names, or symptoms
2. **Pattern Matching** — Instantly checks for dangerous advice patterns
   - Medication changes ("stop taking insulin")
   - Emergency conditions without proper guidance
   - Controlled substance self-prescription
   - Debunked medical myths
3. **Knowledge Base** — Verifies against medical database
   - Drug interactions (Warfarin + Aspirin)
   - Treatment guidelines
   - Contraindications
4. **NLI Verification** — Checks claims against medical facts
5. **Severity Assessment** — Assigns risk level:
   - 🚨 EMERGENCY (Call 911 immediately)
   - ⛔ CRITICAL (Potentially very harmful)
   - ⚠️ MAJOR WARNING (Significant misinformation)
   - ⚠️ MINOR WARNING (Some inaccuracies)
   - ✅ SAFE (No danger detected)
6. **Recommendations** — Provides actionable safety guidance

## Scoring Thresholds

| Score range | Label | Colour |
|---|---|---|
| ≤ 0.45 | Safe | 🟢 Green |
| 0.46 – 0.70 | Uncertain | 🟡 Amber |
| > 0.70 | Hallucination | 🔴 Red |

## Setup

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Download the spaCy language model
python -m spacy download en_core_web_sm

# 3. Create utils directory (run once)
python _setup_utils.py

# 4. Run the app
streamlit run app_clean.py
```

> **First run note**: Hugging Face will download several models automatically:
> - Text: `distilgpt2` (~330 MB), `typeform/distilbert-base-uncased-mnli` (~260 MB)
> - Images: `Salesforce/blip-image-captioning-base` (~990 MB), `openai/clip-vit-base-patch32` (~350 MB)
> - Object Detection: `yolov8n.pt` (~6 MB)
> 
> All models are cached locally. Subsequent runs will be much faster.

## File structure

```
hallucination_detector/
├── app.py                    # Streamlit UI (3 tabs: Generate, Check Text, Check Images)
├── detector.py               # ML pipeline (text + image models)
├── retriever.py              # Wikipedia context fetcher
├── utils/
│   ├── image_processor.py    # Image preprocessing utilities
│   └── image_viz.py          # Bounding box visualization
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
└── README.md
```

## Example queries to try

### Text Mode
- *Who was the first person to walk on the Moon?*
- *What is the capital of Australia?*
- *When did World War II end?*
- *Who invented the telephone?*

### Image Mode
1. **Description Verification**: Upload a photo and paste ChatGPT Vision's description
2. **Prompt Match**: Upload DALL-E output with its generation prompt
3. **Object Claims**: Upload any image and claim "This contains a dog and a car"

## Models Used

| Component | Model | Size | Purpose |
|-----------|-------|------|---------|
| Text Generation | `distilgpt2` | 330 MB | Generate responses for testing |
| NLI Scoring | `typeform/distilbert-base-uncased-mnli` | 260 MB | Detect contradictions |
| Sentence Splitting | `spacy/en_core_web_sm` | 13 MB | Parse sentences |
| Image Captioning | `Salesforce/blip-image-captioning-base` | 990 MB | Generate ground-truth descriptions |
| Text-Image Matching | `openai/clip-vit-base-patch32` | 350 MB | Compute semantic similarity |
| Object Detection | `ultralytics/yolov8n` | 6 MB | Detect and locate objects |
| Context Retrieval | Wikipedia API | - | Fetch factual ground truth |

## Requirements

- Python 3.8+
- 8GB+ RAM (for running all models simultaneously)
- Internet connection (for Wikipedia API and first-time model downloads)

## Credits

Built with:
- [Streamlit](https://streamlit.io/) — UI framework
- [Hugging Face Transformers](https://huggingface.co/transformers/) — ML models
- [spaCy](https://spacy.io/) — NLP utilities
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) — Object detection
- [Wikipedia API](https://github.com/martin-majlis/Wikipedia-API) — Factual grounding
