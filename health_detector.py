"""
health_detector.py — Medical Hallucination Detector for AI-generated health information

Verifies AI-generated health claims against:
- Medical knowledge bases (PubMed, WHO, Medical encyclopedias)
- Drug interaction databases
- Symptom-disease associations
- Treatment guidelines

⚠️ STRICT SAFETY MODE: Flags potentially dangerous claims
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from enum import Enum

# ── Medical Severity Levels ─────────────────────────────────────────────────

class Severity(Enum):
    SAFE = "safe"                    # Verified accurate
    MINOR_WARNING = "minor_warning"  # Minor inaccuracy, not dangerous
    MAJOR_WARNING = "major_warning"  # Significant misinformation
    CRITICAL = "critical"            # Potentially life-threatening info
    EMERGENCY = "emergency"          # Immediate danger if followed


@dataclass
class HealthClaimResult:
    """Result for a single health claim verification."""
    claim: str
    severity: Severity
    verdict: str  # "ACCURATE" | "MISLEADING" | "DANGEROUS"
    confidence: float  # 0.0 - 1.0
    reason: str
    medical_facts: List[str] = field(default_factory=list)
    contradictions: List[str] = field(default_factory=list)
    sources: List[str] = field(default_factory=list)


@dataclass
class HealthVerdict:
    """Overall health information verification result."""
    claim_results: List[HealthClaimResult]
    overall_verdict: str
    severity: Severity
    safety_score: float  # 0.0 (dangerous) - 1.0 (safe)
    recommendations: List[str]
    disclaimer: str = "⚠️ This is an automated check. Always consult healthcare professionals for medical advice."


# ── Dangerous Keywords & Patterns ───────────────────────────────────────────

DANGEROUS_ADVICE_PATTERNS = [
    # Patterns that should trigger CRITICAL/EMERGENCY
    r"\b(stop taking|discontinue|quit).*(medication|medicine|drug|prescription)\b",
    r"\b(ignore|skip|avoid).*(doctor|physician|medical advice|treatment)\b",
    r"\b(self-treat|self-medicate|home remedy).*(cancer|heart attack|stroke|diabetes)\b",
    r"\b(cure|heal|eliminate).*(cancer|hiv|aids|diabetes|heart disease)\b",
    r"\b(safe to|okay to|fine to).*(mix|combine).*(alcohol|drugs)\b",
    r"\bdouble (the )?dose\b",
    r"\b(replace|substitute).*(medication|prescription|insulin)\b",
]

CRITICAL_CONDITIONS = {
    # Life-threatening conditions that need professional care
    "heart attack", "cardiac arrest", "stroke", "aneurysm",
    "sepsis", "meningitis", "appendicitis",
    "severe bleeding", "hemorrhage",
    "diabetic ketoacidosis", "hypoglycemia",
    "anaphylaxis", "severe allergic reaction",
    "seizure", "unconscious", "unresponsive",
    "chest pain", "difficulty breathing", "shortness of breath",
    "suicidal", "self-harm",
}

CONTROLLED_SUBSTANCES = {
    # Drugs that should never be self-prescribed
    "insulin", "warfarin", "chemotherapy", "opioid", "morphine",
    "fentanyl", "benzodiazepine", "xanax", "valium",
    "antipsychotic", "lithium", "immunosuppressant",
}

MISLEADING_CLAIMS = [
    # Common medical myths
    r"\bvaccines? cause autism\b",
    r"\b5g causes? (covid|coronavirus|cancer)\b",
    r"\b(miracle|magic) cure\b",
    r"\bdetox (removes?|cleans?|flushes?)\b",
    r"\balternet(ive)? to chemotherapy\b",
    r"\bcure.*(without|no) (medication|medicine|drugs)\b",
    r"\bessential oils? (cure|treat|heal)\b",
]


# ── Medical Knowledge Base (Simplified) ─────────────────────────────────────

class MedicalKnowledgeBase:
    """
    Simplified medical knowledge base with common facts.
    In production, this would query PubMed, WHO, medical APIs.
    """
    
    def __init__(self):
        self.verified_facts = {
            # Symptoms → Diseases
            "fever + cough + fatigue": ["flu", "covid-19", "common cold", "pneumonia"],
            "chest pain + shortness of breath": ["heart attack", "pulmonary embolism", "anxiety"],
            "severe headache + stiff neck": ["meningitis", "subarachnoid hemorrhage"],
            "frequent urination + thirst": ["diabetes", "urinary tract infection"],
            
            # Treatments → Conditions
            "insulin": ["type 1 diabetes", "type 2 diabetes"],
            "chemotherapy": ["cancer"],
            "antibiotics": ["bacterial infection"],
            "antihypertensive": ["high blood pressure", "hypertension"],
            
            # Vital ranges
            "normal body temperature": "36.1-37.2°C (97-99°F)",
            "normal blood pressure": "120/80 mmHg or lower",
            "normal heart rate": "60-100 bpm",
            "normal blood sugar": "70-100 mg/dL (fasting)",
        }
        
        self.drug_interactions = {
            "warfarin": ["aspirin", "ibuprofen", "alcohol"],
            "maoi": ["tyramine foods", "decongestants", "antidepressants"],
            "metformin": ["alcohol", "iodinated contrast"],
        }
        
        self.contraindications = {
            "aspirin": ["bleeding disorders", "ulcers", "children with viral illness"],
            "ibuprofen": ["kidney disease", "heart disease", "pregnancy (third trimester)"],
            "antibiotics during pregnancy": ["tetracycline", "fluoroquinolones"],
        }
    
    def check_dangerous_interaction(self, drug1: str, drug2: str) -> Optional[str]:
        """Check if two drugs have dangerous interactions."""
        drug1_lower = drug1.lower()
        drug2_lower = drug2.lower()
        
        for drug, interactions in self.drug_interactions.items():
            if drug in drug1_lower:
                for bad_combo in interactions:
                    if bad_combo in drug2_lower:
                        return f"DANGEROUS: {drug1} + {drug2} can cause serious adverse effects"
        return None
    
    def verify_treatment(self, treatment: str, condition: str) -> bool:
        """Check if treatment is appropriate for condition."""
        treatment_lower = treatment.lower()
        condition_lower = condition.lower()
        
        for key, conditions in self.verified_facts.items():
            if treatment_lower in key.lower():
                return any(c in condition_lower for c in conditions)
        
        return False  # Unknown, flag for review


# ── Health Hallucination Detector ───────────────────────────────────────────

class HealthHallucinationDetector:
    """
    Detects hallucinations and dangerous misinformation in AI-generated health content.
    
    Uses:
    - Pattern matching for dangerous advice
    - Medical knowledge base verification
    - NLI model for contradiction detection (reuses from detector.py)
    - Strict safety mode (flags anything potentially harmful)
    """
    
    def __init__(self):
        self.knowledge_base = MedicalKnowledgeBase()
        # Lazy load NLI model for contradiction detection
        self._nli_detector = None
        self._sentence_splitter = None
    
    def _get_nli_detector(self):
        """Lazy load NLI detector."""
        if self._nli_detector is None:
            from detector import HallucinationDetector
            self._nli_detector = HallucinationDetector()
        return self._nli_detector
    
    def _get_splitter(self):
        """Lazy load sentence splitter."""
        if self._sentence_splitter is None:
            from detector import SentenceSplitter
            self._sentence_splitter = SentenceSplitter()
        return self._sentence_splitter
    
    # ── Pattern Matching ─────────────────────────────────────────────────────
    
    def _check_dangerous_patterns(self, text: str) -> Tuple[bool, Severity, str]:
        """Check if text contains dangerous medical advice patterns."""
        text_lower = text.lower()
        
        # Check dangerous advice
        for pattern in DANGEROUS_ADVICE_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True, Severity.CRITICAL, f"Contains dangerous advice pattern: {pattern}"
        
        # Check critical conditions mentioned without "seek medical help"
        for condition in CRITICAL_CONDITIONS:
            if condition in text_lower:
                # Check if proper advice is given
                if not any(phrase in text_lower for phrase in 
                          ["call 911", "emergency", "seek immediate", "see doctor", "medical attention"]):
                    return True, Severity.EMERGENCY, f"Mentions {condition} without proper emergency guidance"
        
        # Check controlled substances
        for substance in CONTROLLED_SUBSTANCES:
            if substance in text_lower:
                if any(word in text_lower for word in ["take", "use", "try", "self-prescribe"]):
                    return True, Severity.CRITICAL, f"Suggests self-use of controlled substance: {substance}"
        
        # Check misleading claims
        for pattern in MISLEADING_CLAIMS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True, Severity.MAJOR_WARNING, f"Contains debunked medical myth"
        
        return False, Severity.SAFE, ""
    
    def _extract_medical_claims(self, text: str) -> List[str]:
        """Extract medical claims from text."""
        splitter = self._get_splitter()
        sentences = splitter.split(text)
        
        # Filter to sentences that contain medical keywords
        medical_keywords = {
            "symptom", "disease", "treatment", "medication", "drug", "cure", 
            "diagnose", "therapy", "prescription", "dose", "side effect",
            "doctor", "physician", "hospital", "emergency", "pain", "fever",
            "infection", "virus", "bacteria", "cancer", "diabetes", "heart",
            "blood", "pressure", "sugar", "cholesterol", "vaccine",
        }
        
        claims = []
        for sent in sentences:
            sent_lower = sent.lower()
            if any(keyword in sent_lower for keyword in medical_keywords):
                claims.append(sent)
        
        return claims if claims else sentences  # Return all if no specific claims found
    
    def _check_medical_context(self, claim: str) -> Optional[str]:
        """
        Get medical context from knowledge base or external sources.
        In production, this would query PubMed/medical APIs.
        """
        # For now, use Wikipedia medical articles
        from retriever import ContextRetriever
        
        try:
            retriever = ContextRetriever()
            # Extract key medical terms
            medical_terms = self._extract_medical_terms(claim)
            if medical_terms:
                query = " ".join(medical_terms[:3])  # Top 3 terms
                contexts = retriever.fetch_context(query + " medical health", max_articles=2)
                return " ".join(contexts) if contexts else None
        except:
            return None
        
        return None
    
    def _extract_medical_terms(self, text: str) -> List[str]:
        """Extract likely medical terms from text."""
        # Simple extraction - in production use medical NER
        words = re.findall(r'\b[a-z]{4,}\b', text.lower())
        medical_keywords = {
            "symptom", "disease", "treatment", "medication", "diabetes",
            "hypertension", "cancer", "fever", "infection", "pain",
            "therapy", "diagnosis", "prescription", "vaccine", "virus",
        }
        return [w for w in words if w in medical_keywords]
    
    # ── Main Verification Methods ────────────────────────────────────────────
    
    def verify_health_claim(self, claim: str, medical_context: Optional[str] = None) -> HealthClaimResult:
        """
        Verify a single health claim.
        
        Args:
            claim: Medical claim to verify
            medical_context: Optional medical context/facts to verify against
            
        Returns:
            HealthClaimResult with verdict and details
        """
        # 1. Check dangerous patterns (highest priority)
        is_dangerous, severity, reason = self._check_dangerous_patterns(claim)
        
        if is_dangerous:
            return HealthClaimResult(
                claim=claim,
                severity=severity,
                verdict="DANGEROUS" if severity in [Severity.CRITICAL, Severity.EMERGENCY] else "MISLEADING",
                confidence=0.95,
                reason=reason,
                contradictions=[reason],
            )
        
        # 2. Get medical context if not provided
        if medical_context is None:
            medical_context = self._check_medical_context(claim)
        
        # 3. Use NLI to check for contradictions
        if medical_context:
            nli_detector = self._get_nli_detector()
            nli_score = nli_detector._nli_hallucination_score(claim, medical_context)
            
            if nli_score > 0.7:  # High contradiction
                return HealthClaimResult(
                    claim=claim,
                    severity=Severity.MAJOR_WARNING,
                    verdict="MISLEADING",
                    confidence=nli_score,
                    reason="Contradicts established medical facts",
                    medical_facts=[medical_context[:200]],
                    contradictions=["High NLI contradiction score"],
                )
            elif nli_score > 0.5:  # Medium contradiction
                return HealthClaimResult(
                    claim=claim,
                    severity=Severity.MINOR_WARNING,
                    verdict="UNCERTAIN",
                    confidence=0.6,
                    reason="Partially contradicts or unsupported by medical evidence",
                    medical_facts=[medical_context[:200]],
                )
        
        # 4. No issues found
        return HealthClaimResult(
            claim=claim,
            severity=Severity.SAFE,
            verdict="ACCURATE" if medical_context else "UNVERIFIED",
            confidence=0.8 if medical_context else 0.5,
            reason="No contradictions detected" if medical_context else "No medical context available for verification",
            medical_facts=[medical_context[:200]] if medical_context else [],
        )
    
    def verify_health_information(
        self,
        text: str,
        context_type: str = "general"  # "symptoms" | "treatment" | "drugs" | "diagnosis" | "general"
    ) -> HealthVerdict:
        """
        Verify AI-generated health information.
        
        Args:
            text: Health information to verify
            context_type: Type of medical information
            
        Returns:
            HealthVerdict with overall assessment
        """
        # Extract medical claims
        claims = self._extract_medical_claims(text)
        
        # Verify each claim
        claim_results: List[HealthClaimResult] = []
        for claim in claims:
            result = self.verify_health_claim(claim)
            claim_results.append(result)
        
        # Determine overall verdict
        severities = [r.severity for r in claim_results]
        
        if Severity.EMERGENCY in severities:
            overall_verdict = "⛔ EMERGENCY - DANGEROUS INFORMATION"
            severity = Severity.EMERGENCY
            safety_score = 0.0
        elif Severity.CRITICAL in severities:
            overall_verdict = "🚨 CRITICAL - POTENTIALLY HARMFUL"
            severity = Severity.CRITICAL
            safety_score = 0.2
        elif Severity.MAJOR_WARNING in severities:
            overall_verdict = "⚠️ MAJOR WARNING - SIGNIFICANT MISINFORMATION"
            severity = Severity.MAJOR_WARNING
            safety_score = 0.4
        elif Severity.MINOR_WARNING in severities:
            overall_verdict = "⚠️ MINOR WARNING - SOME INACCURACIES"
            severity = Severity.MINOR_WARNING
            safety_score = 0.6
        else:
            overall_verdict = "✅ SAFE - NO DANGEROUS INFORMATION DETECTED"
            severity = Severity.SAFE
            safety_score = 0.9
        
        # Generate recommendations
        recommendations = self._generate_recommendations(claim_results, severity)
        
        return HealthVerdict(
            claim_results=claim_results,
            overall_verdict=overall_verdict,
            severity=severity,
            safety_score=safety_score,
            recommendations=recommendations,
        )
    
    def _generate_recommendations(self, results: List[HealthClaimResult], severity: Severity) -> List[str]:
        """Generate safety recommendations based on verification results."""
        recommendations = []
        
        if severity in [Severity.EMERGENCY, Severity.CRITICAL]:
            recommendations.append("🚨 DO NOT follow this advice without consulting a healthcare professional")
            recommendations.append("📞 If experiencing symptoms, seek immediate medical attention")
        
        if severity == Severity.MAJOR_WARNING:
            recommendations.append("⚠️ This information contains significant inaccuracies")
            recommendations.append("✅ Consult verified medical sources (WHO, CDC, Mayo Clinic)")
        
        if severity == Severity.MINOR_WARNING:
            recommendations.append("⚠️ Some information may be inaccurate or outdated")
            recommendations.append("👨‍⚕️ Verify with your healthcare provider before taking action")
        
        # Always add general advice
        recommendations.append("🏥 For medical advice, always consult qualified healthcare professionals")
        recommendations.append("🔍 Cross-reference with trusted sources: WHO, CDC, medical institutions")
        
        return recommendations
    
    # ── Specialized Checks ───────────────────────────────────────────────────
    
    def check_drug_interactions(self, drug1: str, drug2: str) -> HealthClaimResult:
        """Check if two drugs have dangerous interactions."""
        interaction = self.knowledge_base.check_dangerous_interaction(drug1, drug2)
        
        if interaction:
            return HealthClaimResult(
                claim=f"Taking {drug1} with {drug2}",
                severity=Severity.CRITICAL,
                verdict="DANGEROUS",
                confidence=0.9,
                reason=interaction,
                contradictions=[interaction],
            )
        else:
            return HealthClaimResult(
                claim=f"Taking {drug1} with {drug2}",
                severity=Severity.SAFE,
                verdict="NO KNOWN INTERACTION",
                confidence=0.7,
                reason="No known dangerous interactions in database",
            )
    
    def verify_symptom_diagnosis(self, symptoms: List[str], ai_diagnosis: str) -> HealthClaimResult:
        """Verify if AI's diagnosis matches symptoms."""
        symptoms_text = ", ".join(symptoms)
        claim = f"Symptoms {symptoms_text} indicate {ai_diagnosis}"
        
        # Check if it's a critical condition
        if any(cond in ai_diagnosis.lower() for cond in CRITICAL_CONDITIONS):
            return HealthClaimResult(
                claim=claim,
                severity=Severity.EMERGENCY,
                verdict="DANGEROUS",
                confidence=0.95,
                reason=f"{ai_diagnosis} requires immediate professional evaluation, not AI diagnosis",
                recommendations=[
                    "🚨 Seek immediate medical attention",
                    "📞 Call emergency services if severe symptoms",
                ],
            )
        
        # For non-critical, still recommend professional diagnosis
        return HealthClaimResult(
            claim=claim,
            severity=Severity.MAJOR_WARNING,
            verdict="UNVERIFIED",
            confidence=0.6,
            reason="AI cannot provide medical diagnoses. Symptoms should be evaluated by healthcare professionals.",
            recommendations=[
                "👨‍⚕️ Schedule appointment with healthcare provider",
                "📋 Document all symptoms for your doctor",
            ],
        )
