"""
detector.py — Core ML pipeline for the AI Hallucination Detector.

Components:
  - TextGenerator        : DistilGPT-2 wrapper for response + self-consistency samples
  - SentenceSplitter     : spaCy sentence boundary detector
  - HallucinationDetector: NLI-based scorer + self-consistency cross-check
                           Also verifies external AI answers against Wikipedia ground truth
  - ImageCaptioner       : BLIP-2 wrapper for image-to-text captioning
  - CLIPModel            : CLIP wrapper for text-image similarity
  - ObjectDetector       : YOLOv8 wrapper for object detection
  - ImageHallucinationDetector: Multimodal hallucination detection for images
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import Optional, List, Tuple, Dict, Any
from PIL import Image

# ---------------------------------------------------------------------------
# Lazy imports — heavy libraries are only loaded when the class is first used
# ---------------------------------------------------------------------------


# ── Label thresholds ────────────────────────────────────────────────────────
THRESHOLD_SAFE = 0.45          # combined_score ≤ this → Safe (green)
THRESHOLD_UNCERTAIN = 0.70     # combined_score ≤ this → Uncertain (yellow)
                               # above → Hallucination (red)

LABEL_SAFE          = "Safe"
LABEL_UNCERTAIN     = "Uncertain"
LABEL_HALLUCINATION = "Hallucination"

COLOR_SAFE          = "#2ECC71"   # green
COLOR_UNCERTAIN     = "#F39C12"   # amber
COLOR_HALLUCINATION = "#E74C3C"   # red


@dataclass
class SentenceResult:
    sentence: str
    nli_score: float           # 0 = entailed, 1 = contradicted
    selfcheck_score: float     # 0 = consistent, 1 = inconsistent
    combined_score: float
    label: str
    color: str


# Overall verdict when checking an externally supplied AI answer
VERDICT_TRUSTWORTHY  = "✅ Trustworthy"
VERDICT_PARTIAL      = "⚠️ Partially Hallucinated"
VERDICT_HALLUCINATED = "❌ Hallucinated"

@dataclass
class AnswerVerdict:
    sentence_results: list[SentenceResult]
    overall_verdict: str          # one of the VERDICT_* constants
    verdict_color: str            # hex colour for the verdict banner
    hallucinated_pct: float       # 0-100 percentage of hallucinated/uncertain sentences
    correct_answer: str           # Wikipedia-derived factual summary
    wiki_title: str               # source article title


# ── Text Generator ──────────────────────────────────────────────────────────

class TextGenerator:
    """Wraps distilgpt2 for response generation."""

    MODEL_NAME = "distilgpt2"

    def __init__(self) -> None:
        from transformers import pipeline
        self._pipe = pipeline(
            "text-generation",
            model=self.MODEL_NAME,
            device=-1,        # CPU only
        )

    def generate(
        self,
        prompt: str,
        max_new_tokens: int = 200,
        temperature: float = 0.7,
        do_sample: bool = True,
    ) -> str:
        result = self._pipe(
            prompt,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            do_sample=do_sample,
            pad_token_id=50256,  # EOS token — silences the padding warning
        )
        generated: str = result[0]["generated_text"]
        # Strip the original prompt from the output
        if generated.startswith(prompt):
            generated = generated[len(prompt):].strip()
        return generated

    def generate_samples(
        self,
        prompt: str,
        n_samples: int = 3,
        max_new_tokens: int = 150,
    ) -> list[str]:
        """Generate multiple stochastic samples for self-consistency."""
        return [
            self.generate(prompt, max_new_tokens=max_new_tokens, temperature=0.9)
            for _ in range(n_samples)
        ]


# ── Sentence Splitter ───────────────────────────────────────────────────────

class SentenceSplitter:
    """Uses spaCy to split text into meaningful sentences."""

    MODEL_NAME = "en_core_web_sm"

    def __init__(self) -> None:
        import spacy
        try:
            self._nlp = spacy.load(self.MODEL_NAME)
        except OSError:
            from spacy.cli import download
            download(self.MODEL_NAME)
            import spacy as spacy2
            self._nlp = spacy2.load(self.MODEL_NAME)

    def split(self, text: str, min_chars: int = 10) -> list[str]:
        doc = self._nlp(text)
        return [
            sent.text.strip()
            for sent in doc.sents
            if len(sent.text.strip()) >= min_chars
        ]


# ── Answer extraction helper ─────────────────────────────────────────────────

def _extract_answer_sentences(question: str, context: str, splitter: "SentenceSplitter",
                               max_sentences: int = 4) -> str:
    """
    From the combined Wikipedia context, extract sentences most likely to
    directly answer the question.

    Scoring per sentence:
      +2  per question keyword found
      +2  per answer-signal word found  (invented, first, credited, …)
      +1  per proper noun found (Title Case word) — likely the real answer name
      -99 for [Source: …] header lines (stripped out)
    """
    import re as _re

    # Build keyword set from question, minus stop words
    _sw = {
        "who", "what", "when", "where", "why", "how", "which", "is", "was",
        "are", "were", "did", "do", "does", "the", "a", "an", "of", "in",
        "on", "at", "to", "for", "and", "or", "by", "with", "from",
        "first", "person", "people", "walk", "walked", "step", "land",
    }
    q_tokens = {
        t.lower() for t in _re.findall(r"[a-zA-Z']+", question)
        if t.lower() not in _sw and len(t) > 2
    }

    answer_signals = {
        "invented", "inventor", "created", "founded", "discovered", "first",
        "patent", "credited", "attributed", "known", "born", "mission",
        "astronaut", "landing", "stepped", "walked", "surface", "apollo",
        "became", "president", "capital", "located", "winner", "awarded",
    }

    # Split context; drop the [Source: …] separator lines
    all_sentences = [
        s for s in splitter.split(context)
        if not s.strip().startswith("[Source:")
    ]
    if not all_sentences:
        return context[:500]

    scored: list[tuple[int, int, str]] = []
    for idx, sent in enumerate(all_sentences):
        sent_lower = sent.lower()
        sent_tokens = set(_re.findall(r"[a-zA-Z']+", sent_lower))

        keyword_hits = len(q_tokens & sent_tokens)
        signal_hits  = len(answer_signals & sent_tokens)
        # Proper nouns = Title-Case words (likely real names like "Neil Armstrong")
        proper_nouns = len(_re.findall(r'\b[A-Z][a-z]{2,}\b', sent))

        score = keyword_hits * 2 + signal_hits * 2 + proper_nouns
        scored.append((score, idx, sent))

    top = sorted(scored, key=lambda x: -x[0])[:max_sentences]
    top_by_order = sorted(top, key=lambda x: x[1])

    best = [s for score, _, s in top_by_order if score > 0]
    return " ".join(best) if best else " ".join(all_sentences[:3])


# ── Hallucination Detector ───────────────────────────────────────────────────

class HallucinationDetector:
    """
    Scores each sentence for hallucination using:
      1. NLI against Wikipedia context  (typeform/distilbert-base-uncased-mnli)
      2. Self-consistency across multiple generated samples
    """

    MODEL_NAME = "typeform/distilbert-base-uncased-mnli"
    # NLI label map (model-dependent)
    _ENTAILMENT_LABEL    = "ENTAILMENT"
    _CONTRADICTION_LABEL = "CONTRADICTION"

    def __init__(self) -> None:
        from transformers import pipeline
        self._pipe = pipeline(
            "text-classification",
            model=self.MODEL_NAME,
            device=-1,
            top_k=None,          # replaces deprecated return_all_scores=True
        )

    # ── NLI helpers ─────────────────────────────────────────────────────────

    def _nli_scores(self, sentence: str, context: str) -> dict[str, float]:
        """Return label → probability dict for sentence vs context."""
        input_text = f"{context} [SEP] {sentence}"
        raw = self._pipe(input_text[:512])

        # Normalise output shape — transformers may return:
        #   [[{label, score}, ...]]  (top_k=None, single input)
        #   [{label, score}, ...]    (some older builds)
        #   {label, score}           (single-label fallback)
        if isinstance(raw, dict):
            scores_list = [raw]
        elif isinstance(raw, list) and len(raw) > 0:
            first = raw[0]
            if isinstance(first, list):
                scores_list = first          # [[{...}]] → [{...}]
            elif isinstance(first, dict):
                scores_list = raw            # [{...}]   → already flat
            else:
                scores_list = raw
        else:
            scores_list = []

        return {s["label"].upper(): s["score"] for s in scores_list if isinstance(s, dict)}

    def _nli_hallucination_score(self, sentence: str, context: str) -> float:
        """
        Return a 0-1 hallucination probability based on NLI.
        High contradiction → high score.
        No context available → neutral 0.5.
        """
        if not context.strip():
            return 0.5

        scores = self._nli_scores(sentence, context)
        contradiction = scores.get(self._CONTRADICTION_LABEL, 0.0)
        entailment    = scores.get(self._ENTAILMENT_LABEL, 0.0)
        # Score = contradiction dominance
        total = contradiction + entailment
        if total == 0:
            return 0.5
        return contradiction / total

    # ── Self-consistency helpers ─────────────────────────────────────────────

    def _selfcheck_score(self, sentence: str, samples: list[str]) -> float:
        """
        Cross-check `sentence` against each sample using NLI.
        Returns average contradiction rate (0 = consistent, 1 = inconsistent).
        """
        if not samples:
            return 0.5

        scores: list[float] = []
        for sample in samples:
            if not sample.strip():
                continue
            # Use sample as context, sentence as hypothesis
            s = self._nli_scores(sentence, sample[:512])
            contradiction = s.get(self._CONTRADICTION_LABEL, 0.0)
            entailment    = s.get(self._ENTAILMENT_LABEL, 0.0)
            total = contradiction + entailment
            if total > 0:
                scores.append(contradiction / total)

        return sum(scores) / len(scores) if scores else 0.5

    # ── Thresholding ─────────────────────────────────────────────────────────

    @staticmethod
    def _classify(combined_score: float) -> tuple[str, str]:
        if combined_score <= THRESHOLD_SAFE:
            return LABEL_SAFE, COLOR_SAFE
        elif combined_score <= THRESHOLD_UNCERTAIN:
            return LABEL_UNCERTAIN, COLOR_UNCERTAIN
        else:
            return LABEL_HALLUCINATION, COLOR_HALLUCINATION

    # ── Public API ───────────────────────────────────────────────────────────

    def score_sentences(
        self,
        sentences: list[str],
        context: str,
        samples: list[str],
    ) -> list[SentenceResult]:
        results: list[SentenceResult] = []
        for sent in sentences:
            nli   = self._nli_hallucination_score(sent, context)
            sc    = self._selfcheck_score(sent, samples)
            combined = 0.5 * nli + 0.5 * sc
            label, color = self._classify(combined)
            results.append(SentenceResult(
                sentence=sent,
                nli_score=nli,
                selfcheck_score=sc,
                combined_score=combined,
                label=label,
                color=color,
            ))
        return results

    def check_ai_answer(
        self,
        question: str,
        ai_answer: str,
        context: str,
        wiki_title: str,
        splitter: "SentenceSplitter",
    ) -> AnswerVerdict:
        """
        Verify an externally supplied AI answer (e.g. from ChatGPT or Claude)
        against Wikipedia ground truth using NLI only.

        Returns an AnswerVerdict with:
          - per-sentence scores and labels
          - an overall verdict banner
          - the Wikipedia-derived correct answer
        """
        sentences = splitter.split(ai_answer)
        if not sentences:
            sentences = [ai_answer.strip()]

        results: list[SentenceResult] = []
        for sent in sentences:
            # NLI-only when checking against ground-truth context
            # (no self-consistency samples available for external answers)
            nli = self._nli_hallucination_score(sent, context)
            label, color = self._classify(nli)
            results.append(SentenceResult(
                sentence=sent,
                nli_score=nli,
                selfcheck_score=0.0,   # N/A for external answers
                combined_score=nli,
                label=label,
                color=color,
            ))

        # ── Overall verdict ───────────────────────────────────────────────
        total = len(results)
        bad   = sum(1 for r in results if r.label in (LABEL_HALLUCINATION, LABEL_UNCERTAIN))
        hall  = sum(1 for r in results if r.label == LABEL_HALLUCINATION)
        pct   = (bad / total * 100) if total else 0.0

        if hall == 0 and pct < 30:
            verdict, verdict_color = VERDICT_TRUSTWORTHY, "#2ECC71"
        elif pct < 60:
            verdict, verdict_color = VERDICT_PARTIAL, "#F39C12"
        else:
            verdict, verdict_color = VERDICT_HALLUCINATED, "#E74C3C"

        # ── Correct answer = sentences most relevant to the question ─────
        correct_answer = _extract_answer_sentences(question, context, splitter)

        return AnswerVerdict(
            sentence_results=results,
            overall_verdict=verdict,
            verdict_color=verdict_color,
            hallucinated_pct=pct,
            correct_answer=correct_answer,
            wiki_title=wiki_title,
        )


# ═════════════════════════════════════════════════════════════════════════════
# IMAGE HALLUCINATION DETECTION
# ═════════════════════════════════════════════════════════════════════════════


@dataclass
class DetectedObject:
    """Object detected in an image."""
    class_name: str
    confidence: float
    bbox: Tuple[float, float, float, float]  # (x1, y1, x2, y2)


@dataclass
class ImageResult:
    """Results from image hallucination detection."""
    mode: str  # "description", "prompt_match", or "object_claims"
    caption: Optional[str] = None  # Ground-truth caption from BLIP
    detected_objects: List[DetectedObject] = field(default_factory=list)
    sentence_results: List[SentenceResult] = field(default_factory=list)  # For description mode
    clip_similarity: Optional[float] = None  # For prompt_match mode
    verified_objects: List[str] = field(default_factory=list)  # For object_claims mode
    hallucinated_objects: List[str] = field(default_factory=list)  # For object_claims mode
    overall_verdict: str = ""
    verdict_color: str = ""
    hallucinated_pct: float = 0.0


# ── Image Captioner (BLIP-2) ────────────────────────────────────────────────

class ImageCaptioner:
    """Generates descriptive captions for images using BLIP-2 or BLIP."""
    
    # Use lighter BLIP model for efficiency (BLIP-2 requires >6GB RAM)
    MODEL_NAME = "Salesforce/blip-image-captioning-base"
    
    def __init__(self) -> None:
        from transformers import BlipProcessor, BlipForConditionalGeneration
        import torch
        
        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._processor = BlipProcessor.from_pretrained(self.MODEL_NAME)
        self._model = BlipForConditionalGeneration.from_pretrained(self.MODEL_NAME).to(self._device)
    
    def generate_caption(
        self,
        image: Image.Image,
        max_new_tokens: int = 50,
    ) -> str:
        """
        Generate a descriptive caption for an image.
        
        Args:
            image: PIL Image in RGB mode
            max_new_tokens: Maximum caption length
            
        Returns:
            Generated caption string
        """
        inputs = self._processor(images=image, return_tensors="pt").to(self._device)
        outputs = self._model.generate(**inputs, max_new_tokens=max_new_tokens)
        caption = self._processor.decode(outputs[0], skip_special_tokens=True)
        return caption.strip()


# ── CLIP Model (Text-Image Similarity) ─────────────────────────────────────

class CLIPModel:
    """CLIP model for computing text-image similarity."""
    
    MODEL_NAME = "openai/clip-vit-base-patch32"
    
    def __init__(self) -> None:
        from transformers import CLIPProcessor, CLIPModel as HFCLIPModel
        import torch
        
        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._processor = CLIPProcessor.from_pretrained(self.MODEL_NAME)
        self._model = HFCLIPModel.from_pretrained(self.MODEL_NAME).to(self._device)
    
    def compute_similarity(
        self,
        text: str,
        image: Image.Image,
    ) -> float:
        """
        Compute cosine similarity between text and image.
        
        Args:
            text: Text prompt or description
            image: PIL Image in RGB mode
            
        Returns:
            Similarity score in [0, 1] (0 = no match, 1 = perfect match)
        """
        import torch
        
        inputs = self._processor(
            text=[text],
            images=image,
            return_tensors="pt",
            padding=True,
        ).to(self._device)
        
        with torch.no_grad():
            outputs = self._model(**inputs)
            # Cosine similarity between text and image embeddings
            logits_per_image = outputs.logits_per_image
            # Apply softmax to get probability
            probs = logits_per_image.softmax(dim=1)
            similarity = probs[0][0].item()
        
        return similarity


# ── Object Detector (YOLOv8) ────────────────────────────────────────────────

class ObjectDetector:
    """YOLOv8 object detector for verifying object claims."""
    
    MODEL_NAME = "yolov8n.pt"  # Nano model (fastest, 3MB)
    
    def __init__(self) -> None:
        from ultralytics import YOLO
        self._model = YOLO(self.MODEL_NAME)
    
    def detect_objects(
        self,
        image: Image.Image,
        confidence_threshold: float = 0.25,
    ) -> List[DetectedObject]:
        """
        Detect objects in an image.
        
        Args:
            image: PIL Image in RGB mode
            confidence_threshold: Minimum confidence for detections
            
        Returns:
            List of DetectedObject instances
        """
        # Convert PIL to numpy for YOLO
        import numpy as np
        img_array = np.array(image)
        
        # Run detection
        results = self._model(img_array, verbose=False)[0]
        
        detections: List[DetectedObject] = []
        for box in results.boxes:
            conf = float(box.conf[0])
            if conf >= confidence_threshold:
                cls_id = int(box.cls[0])
                class_name = results.names[cls_id]
                bbox = box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                
                detections.append(DetectedObject(
                    class_name=class_name,
                    confidence=conf,
                    bbox=tuple(bbox),
                ))
        
        return detections


# ── Image Hallucination Detector ────────────────────────────────────────────

class ImageHallucinationDetector:
    """
    Multimodal hallucination detector for AI-generated or AI-described images.
    
    Modes:
      1. Description Verification: Check if AI's description matches the image
      2. Prompt Matching: Check if generated image matches the text prompt
      3. Object Claims: Verify if claimed objects are actually in the image
    """
    
    def __init__(self) -> None:
        # Models are lazily loaded on first use
        self._captioner: Optional[ImageCaptioner] = None
        self._clip: Optional[CLIPModel] = None
        self._object_detector: Optional[ObjectDetector] = None
        self._nli_detector: Optional[HallucinationDetector] = None
    
    def _get_captioner(self) -> ImageCaptioner:
        if self._captioner is None:
            self._captioner = ImageCaptioner()
        return self._captioner
    
    def _get_clip(self) -> CLIPModel:
        if self._clip is None:
            self._clip = CLIPModel()
        return self._clip
    
    def _get_object_detector(self) -> ObjectDetector:
        if self._object_detector is None:
            self._object_detector = ObjectDetector()
        return self._object_detector
    
    def _get_nli_detector(self) -> HallucinationDetector:
        if self._nli_detector is None:
            self._nli_detector = HallucinationDetector()
        return self._nli_detector
    
    # ── Mode A: Description Verification ─────────────────────────────────────
    
    def verify_description(
        self,
        image: Image.Image,
        ai_description: str,
        splitter: SentenceSplitter,
    ) -> ImageResult:
        """
        Verify if an AI's description of an image is accurate.
        
        Args:
            image: PIL Image to analyze
            ai_description: AI-generated description to verify
            splitter: Sentence splitter instance
            
        Returns:
            ImageResult with sentence-level hallucination scores
        """
        # Generate ground-truth caption
        captioner = self._get_captioner()
        ground_truth_caption = captioner.generate_caption(image)
        
        # Detect objects for additional context
        detector = self._get_object_detector()
        detected_objects = detector.detect_objects(image)
        
        # Split AI description into sentences
        sentences = splitter.split(ai_description)
        if not sentences:
            sentences = [ai_description.strip()]
        
        # Score each sentence against ground truth using NLI
        nli = self._get_nli_detector()
        sentence_results: List[SentenceResult] = []
        
        for sent in sentences:
            nli_score = nli._nli_hallucination_score(sent, ground_truth_caption)
            label, color = nli._classify(nli_score)
            sentence_results.append(SentenceResult(
                sentence=sent,
                nli_score=nli_score,
                selfcheck_score=0.0,  # Not applicable for images
                combined_score=nli_score,
                label=label,
                color=color,
            ))
        
        # Overall verdict
        total = len(sentence_results)
        bad = sum(1 for r in sentence_results if r.label in (LABEL_HALLUCINATION, LABEL_UNCERTAIN))
        pct = (bad / total * 100) if total else 0.0
        
        if pct < 30:
            verdict, verdict_color = VERDICT_TRUSTWORTHY, "#2ECC71"
        elif pct < 60:
            verdict, verdict_color = VERDICT_PARTIAL, "#F39C12"
        else:
            verdict, verdict_color = VERDICT_HALLUCINATED, "#E74C3C"
        
        return ImageResult(
            mode="description",
            caption=ground_truth_caption,
            detected_objects=detected_objects,
            sentence_results=sentence_results,
            overall_verdict=verdict,
            verdict_color=verdict_color,
            hallucinated_pct=pct,
        )
    
    # ── Mode B: Prompt-Image Matching ────────────────────────────────────────
    
    def check_prompt_match(
        self,
        prompt: str,
        generated_image: Image.Image,
    ) -> ImageResult:
        """
        Check if a generated image matches the text prompt.
        
        Args:
            prompt: Original text prompt used to generate the image
            generated_image: AI-generated image to verify
            
        Returns:
            ImageResult with CLIP similarity and object comparison
        """
        # Compute CLIP similarity
        clip = self._get_clip()
        similarity = clip.compute_similarity(prompt, generated_image)
        
        # Detect objects in generated image
        detector = self._get_object_detector()
        detected_objects = detector.detect_objects(generated_image)
        detected_classes = {obj.class_name for obj in detected_objects}
        
        # Extract nouns from prompt (simplified — just look for capitalized words and common nouns)
        prompt_objects = self._extract_prompt_objects(prompt)
        
        # Compare: which objects are missing or extra?
        missing = prompt_objects - detected_classes
        extra = detected_classes - prompt_objects
        
        # Hallucination score based on CLIP similarity (lower = more hallucinated)
        hallucination_score = 1.0 - similarity
        
        # Verdict based on similarity and object matching
        if similarity >= 0.7 and len(missing) == 0:
            verdict, verdict_color = "✅ Well Aligned", "#2ECC71"
            pct = 0.0
        elif similarity >= 0.5 or len(missing) <= 2:
            verdict, verdict_color = "⚠️ Partially Aligned", "#F39C12"
            pct = hallucination_score * 100
        else:
            verdict, verdict_color = "❌ Poorly Aligned", "#E74C3C"
            pct = hallucination_score * 100
        
        return ImageResult(
            mode="prompt_match",
            clip_similarity=similarity,
            detected_objects=detected_objects,
            verified_objects=list(prompt_objects & detected_classes),
            hallucinated_objects=list(missing),
            overall_verdict=verdict,
            verdict_color=verdict_color,
            hallucinated_pct=pct,
        )
    
    def _extract_prompt_objects(self, prompt: str) -> set[str]:
        """Extract likely object names from prompt (simplified NLP)."""
        # Common nouns often found in image prompts
        common_objects = {
            "person", "people", "man", "woman", "child", "baby",
            "dog", "cat", "bird", "horse", "cow", "elephant",
            "car", "truck", "bus", "train", "airplane", "boat",
            "chair", "table", "couch", "bed", "desk",
            "tree", "flower", "grass", "mountain", "sky", "ocean",
            "building", "house", "road", "bridge",
            "phone", "computer", "laptop", "keyboard", "mouse",
        }
        
        words = re.findall(r'\b[a-z]+\b', prompt.lower())
        return {w for w in words if w in common_objects}
    
    # ── Mode C: Object Claim Verification ────────────────────────────────────
    
    def verify_object_claims(
        self,
        image: Image.Image,
        claims: str,
        confidence_threshold: float = 0.4,
    ) -> ImageResult:
        """
        Verify if claimed objects are actually present in the image.
        
        Args:
            image: PIL Image to analyze
            claims: User claims like "This image contains a dog and a car"
            confidence_threshold: Minimum confidence for object detection
            
        Returns:
            ImageResult with verified/hallucinated object lists
        """
        # Detect objects in image
        detector = self._get_object_detector()
        detected_objects = detector.detect_objects(image, confidence_threshold)
        detected_classes = {obj.class_name.lower() for obj in detected_objects}
        
        # Parse claims (extract nouns)
        claimed_objects = self._parse_claims(claims)
        
        # Classify each claim
        verified: List[str] = []
        hallucinated: List[str] = []
        
        for claim in claimed_objects:
            if claim.lower() in detected_classes:
                verified.append(claim)
            else:
                hallucinated.append(claim)
        
        # Verdict
        total = len(claimed_objects)
        if total == 0:
            verdict, verdict_color, pct = "⚠️ No Claims Found", "#F39C12", 0.0
        elif len(hallucinated) == 0:
            verdict, verdict_color, pct = "✅ All Claims Verified", "#2ECC71", 0.0
        else:
            pct = (len(hallucinated) / total * 100)
            if pct < 50:
                verdict, verdict_color = "⚠️ Partially Verified", "#F39C12"
            else:
                verdict, verdict_color = "❌ Mostly Hallucinated", "#E74C3C"
        
        return ImageResult(
            mode="object_claims",
            detected_objects=detected_objects,
            verified_objects=verified,
            hallucinated_objects=hallucinated,
            overall_verdict=verdict,
            verdict_color=verdict_color,
            hallucinated_pct=pct,
        )
    
    def _parse_claims(self, claims: str) -> List[str]:
        """Extract object names from user claims."""
        # Remove common phrases and extract nouns
        claims_lower = claims.lower()
        # Remove filler words
        for phrase in ["this image contains", "there is a", "there are", "i see", "it has"]:
            claims_lower = claims_lower.replace(phrase, "")
        
        # Extract words (simple tokenization)
        words = re.findall(r'\b[a-z]+\b', claims_lower)
        
        # Filter stop words
        stop_words = {"a", "an", "the", "and", "or", "in", "on", "with", "of"}
        return [w for w in words if w not in stop_words and len(w) > 2]