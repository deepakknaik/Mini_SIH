# Design and Build AI Hallucination Detector

This project will build a local, completely free, AI Hallucination Detector leveraging open-source ML models. The system will take a user query, generate responses using `distilgpt2`, retrieve real-world context using Wikipedia, and run cross-checks using `distilbert-base-uncased-mnli` to assign hallucination scores to each sentence. The UI will be built with Streamlit.

## User Review Required

> [!WARNING]  
> **Model Downloads**: The application will download `distilgpt2` (approx. ~330MB), `typeform/distilbert-base-uncased-mnli` (approx. ~260MB), and the `spacy` `en_core_web_sm` model on first run. Please ensure you have sufficient bandwidth and at least ~1GB of available disk space.

> [!IMPORTANT]
> **Performance**: To keep the system entirely local and fast, `distilgpt2` is used as the generator. While it satisfies the lightweight requirement, its generated text might be less coherent than massive APIs like OpenAI/Claude. However, for demonstrating the hallucination detection pipeline, it works perfectly.

## Proposed Changes

We will split the application into focused service files to keep the code modular and production-ready. All code will be located in the workspace directory.

### Data and Setup

#### [NEW] `requirements.txt`
Will include all required libraries:
- `streamlit`
- `transformers`
- `spacy`
- `wikipedia-api`
- `pandas`
- `plotly`
- `torch`

#### [NEW] `setup.py` (or instructions in `app.py`)
To ensure `spacy` models are correctly downloaded automatically on startup if not present.

---

### Core Services

#### [NEW] `retriever.py`
This module will handle context extraction from Wikipedia.
- Implements `get_wikipedia_context(query: str, max_chars: int = 2000)`
- Fetches summary of the query topic. If no direct match is found, it will fallback to checking the most prominent keyword in the query.

#### [NEW] `detector.py`
This core module encapsulates the Hugging Face Transformers and spaCy logic.
- `TextGenerator`: Wrapper for `pipeline("text-generation", model="distilgpt2", device=-1)`. Will generate the main response and sub-samples for self-consistency.
- `SentenceSplitter`: Initializer for `spacy` English core model. Extracts meaningful sentences > 10 characters.
- `HallucinationDetector`: Wrapper for `pipeline("text-classification", model="typeform/distilbert-base-uncased-mnli", device=-1)`. Will score sentences against context (NLI) and samples (Self-consistency). Calculates the final equation: `combined_score = 0.5 * nli_score + 0.5 * selfcheck_score`. Includes thresholding (Safe, Uncertain, Hallucination).

---

### User Interface

#### [NEW] `app.py`
The Streamlit application that marries the UI with the backend logic.
- Takes user query, shows loading spinners while the pipeline is crunching metrics.
- Presents output responses with real-time Streamlit markdown highlighting (Green vs Yellow vs Red).
- Renders an interactive Plotly bar chart visualizing sentence-level confidence.
- Provides toggleable views for the context source (Wikipedia), raw data tables, and an option to export results to CSV.

## Open Questions

- No open questions. The requirements are extremely clear!

## Verification Plan

### Automated Tests
N/A (Focusing on E2E application functionality)

### Manual Verification
1. I will run `pip install -r requirements.txt` and `python -m spacy download en_core_web_sm`.
2. I will run `streamlit run app.py` locally and verify that the models load into memory.
3. I will test queries requiring factual data (e.g., "Who was the first person walking on the moon?") and verify that the Wikipedia context fetches correctly.
4. I will verify that sentences are successfully highlighted green, yellow, or red according to the calculated scores.
5. I will verify the visual output of the Plotly charts.
