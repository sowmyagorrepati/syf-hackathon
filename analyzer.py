import re
import numpy as np
from typing import List, Dict, Any, Tuple

try:
    import torch
except ImportError:
    torch = None

try:
    from transformers import pipeline
except ImportError:
    pipeline = None

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

INTENT_CATEGORIES = [
    "Account Closure",
    "Payment Issue",
    "Complaint",
    "Fraud Concern",
    "Loan Query",
    "Product Inquiry",
    "Other"
]
CALL_TYPES = [
    "customer_bank",
    "credit_solutions",
    "customer_service",
    "allegro",
    "client_services",
    "collections_call",
    "commercial",
    "complaint_operations",
    "customer_solutions",
    "fraud",
    "installment"
]

INTENT_KEYWORDS = {
    "Account Closure": [
        "close", "closure", "cancel", "terminate", "annual fee", "don't use",
        "not use", "no longer", "switch", "other card", "cashback"
    ],
    "Payment Issue": [
        "payment", "failed", "declined", "pending", "delay", "transaction",
        "charge", "billing", "paid"
    ],
    "Complaint": [
        "complaint", "issue", "problem", "unhappy", "unsatisfied", "manager",
        "poor service", "bad service"
    ],
    "Fraud Concern": [
        "fraud", "unauthorized", "suspicious", "scam", "stolen", "hacked"
    ],
    "Loan Query": [
        "loan", "interest", "approval", "emi", "mortgage", "credit"
    ],
    "Product Inquiry": [
        "product", "card", "offer", "cashback", "reward", "feature", "limit"
    ],
}

class CallAnalyzer:

    def __init__(self, load_models: bool = False):

        self.device = 0 if torch and torch.cuda.is_available() else -1
        self.load_models = load_models
        self.intent_classifier = None
        self.sentiment_pipeline = None
        self.embedding_model = None

        if not load_models:
            return

        print("[INIT] Loading Zero-Shot Classifier...")

        self.intent_classifier = pipeline(
            "zero-shot-classification",
            model="MoritzLaurer/ModernBERT-large-zeroshot-v2.0",
            device=self.device
        )

        print("[INIT] Loading Sentiment Model...")

        self.sentiment_pipeline = pipeline(
            "text-classification",
            model="ProsusAI/finbert",
            device=self.device
        )

        print("[INIT] Loading Embedding Model...")

        self.embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("[INIT] Models Loaded Successfully")

    def _ensure_intent_classifier(self):
        if pipeline is None:
            raise RuntimeError("transformers is not installed")
        if self.intent_classifier is None:
            self.intent_classifier = pipeline(
                "zero-shot-classification",
                model="MoritzLaurer/ModernBERT-large-zeroshot-v2.0",
                device=self.device
            )

    def _ensure_sentiment_pipeline(self):
        if pipeline is None:
            raise RuntimeError("transformers is not installed")
        if self.sentiment_pipeline is None:
            self.sentiment_pipeline = pipeline(
                "text-classification",
                model="ProsusAI/finbert",
                device=self.device
            )

    def _ensure_embedding_model(self):
        if SentenceTransformer is None:
            raise RuntimeError("sentence-transformers is not installed")
        if self.embedding_model is None:
            self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    # ---------------------------------------------------
# Intent Classification
# ---------------------------------------------------

    def classify_intent(self, transcript: str):

        try:
            if not self.load_models:
                return self.classify_intent_fast(transcript)

            self._ensure_intent_classifier()

            result = self.intent_classifier(
                transcript[:1000],
                INTENT_CATEGORIES
            )

            return (
                result["labels"][0],
                float(result["scores"][0])
            )

        except Exception as e:

            print(f"Intent Error: {e}")

            return "Other", 0.50

    def classify_intent_fast(self, transcript: str):
        text = transcript.lower()
        scores = {}

        for category, keywords in INTENT_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score:
                scores[category] = score

        if not scores:
            return "Other", 0.60

        category, hits = max(scores.items(), key=lambda item: item[1])
        confidence = min(0.95, 0.68 + (hits * 0.08))
        return category, confidence
    
    # ---------------------------------------------------
    # call type Classification
    # ---------------------------------------------------

    def classify_call_type(self, transcript):

        text = transcript.lower()

        if "fraud" in text:
            return "fraud", 0.95

        elif "installment" in text:
            return "installment", 0.95

        elif "collection" in text:
            return "collections_call", 0.95

        elif "complaint" in text:
            return "complaint_operations", 0.95

        elif "loan" in text:
            return "credit_solutions", 0.90

        return "customer_service", 0.80

    # ---------------------------------------------------
    # Sentiment Analysis
    # ---------------------------------------------------

    def analyze_sentiment(self, transcript: str):

        try:
            if not self.load_models:
                return self.analyze_sentiment_fast(transcript)

            self._ensure_sentiment_pipeline()

            result = self.sentiment_pipeline(
                transcript[:512]
            )[0]

            label = result["label"].lower()

            mapping = {
                "positive": "Positive",
                "negative": "Negative",
                "neutral": "Neutral"
            }

            return (
                mapping.get(label, "Neutral"),
                float(result["score"])
            )

        except Exception as e:

            print(f"Sentiment Error: {e}")

            return "Neutral", 0.50

    def analyze_sentiment_fast(self, transcript: str):
        text = transcript.lower()

        negative_words = [
            "angry", "bad", "cancel", "complaint", "declined", "delay",
            "failed", "fraud", "issue", "problem", "stolen", "unhappy",
            "unauthorized", "wrong"
        ]
        positive_words = [
            "appreciate", "great", "good", "helpful", "resolved", "thanks",
            "thank", "excellent", "satisfied"
        ]

        negative_score = sum(1 for word in negative_words if word in text)
        positive_score = sum(1 for word in positive_words if word in text)

        if negative_score > positive_score:
            return "Negative", min(0.95, 0.70 + negative_score * 0.05)
        if positive_score > negative_score:
            return "Positive", min(0.95, 0.70 + positive_score * 0.05)
        return "Neutral", 0.72

    # ---------------------------------------------------
    # Fast Summary
    # ---------------------------------------------------

    def generate_summary(self, transcript: str, intent: str = "General"):

     try:

        sentences = re.split(r"[.!?]", transcript)

        sentences = [
            s.strip()
            for s in sentences
            if len(s.split()) > 5
        ]

        if not sentences:
            return transcript[:250]

        summary = (
            f"Customer contacted support regarding {intent.lower()}. "
            + ". ".join(sentences[:2])
        )

        return summary[:400]

     except Exception:
        return transcript[:250]

    # ---------------------------------------------------
    # Fast Keywords
    # ---------------------------------------------------

    def extract_keywords(
        self,
        transcript: str,
        top_n: int = 5
    ):

        words = re.findall(
            r"\b[a-zA-Z]{4,}\b",
            transcript.lower()
        )

        stop_words = {
            "this","that","with","have","from",
            "your","their","about","there",
            "would","could","should","been",
            "were","they","them","because",
            "customer","account","payment"
        }

        words = [
            w for w in words
            if w not in stop_words
        ]

        from collections import Counter

        counts = Counter(words)

        return [
            w
            for w, _ in counts.most_common(top_n)
        ]

    # ---------------------------------------------------
    # Root Cause
    # ---------------------------------------------------

    def identify_root_cause(
        self,
        transcript: str,
        intent: str
    ):

        text = transcript.lower()

        patterns = {

            "Fraud Concern": {
                "fraud": "Potential Fraud Activity",
                "unauthorized": "Unauthorized Transaction",
                "suspicious": "Suspicious Account Activity",
                "scam": "Scam Related Concern"
            },

            "Payment Issue": {
                "failed": "Failed Payment Transaction",
                "declined": "Payment Declined",
                "pending": "Pending Transaction",
                "delay": "Payment Processing Delay"
            },

            "Complaint": {
                "issue": "Customer Service Issue",
                "problem": "Customer Reported Problem",
                "complaint": "Formal Customer Complaint",
                "service": "Service Quality Concern"
            },

            "Loan Query": {
                "loan": "Loan Information Request",
                "interest": "Interest Rate Query",
                "approval": "Loan Approval Status"
            },

            "Account Closure": {

    "annual fee":
        "High Annual Fee",

    "fee":
        "High Annual Fee",

    "cashback":
        "Better Competitor Offer",

    "other card":
        "Switched To Another Provider",

    "switch":
        "Switched To Another Provider",

    "close":
        "Account Closure Request",

    "closure":
        "Account Closure Request",

    "don't use":
        "Card Not Being Used",

    "not use":
        "Card Not Being Used",

    "no longer":
        "Card Not Needed"
}
        }

        if intent in patterns:

            for keyword, reason in patterns[intent].items():

                if keyword in text:
                    return reason

        return f"{intent} Related Query"

    # ---------------------------------------------------
    # Confidence
    # ---------------------------------------------------

    def calculate_confidence(
        self,
        intent_score,
        sentiment_score
    ):

        return round(
            ((intent_score * 0.6) +
             (sentiment_score * 0.4)) * 100,
            1
        )

    # ---------------------------------------------------
    # Main Analysis
    # ---------------------------------------------------

    def analyze_transcript(
        self,
        transcript: str
    ) -> Dict[str, Any]:

        intent, intent_conf = self.classify_intent(transcript)

        call_type, call_type_conf = self.classify_call_type(
            transcript
        )

        sentiment, sentiment_conf = self.analyze_sentiment(
            transcript
        )

        summary = self.generate_summary(
            transcript,
            intent
        )

        keywords = self.extract_keywords(transcript)

        root_cause = self.identify_root_cause(
            transcript,
            intent
        )

        confidence = self.calculate_confidence(
            intent_conf,
            sentiment_conf
        )

        return {
    "category": intent,
    "call_type": call_type,

    "root_cause": root_cause,

    "sentiment": sentiment,

    "summary": summary,

    "keywords": keywords,

    "confidence_score": confidence,

    "review_required": confidence < 80,

    "intent_confidence":
        round(intent_conf * 100, 1),

    "call_type_confidence":
        round(call_type_conf * 100, 1),

    "sentiment_confidence":
        round(sentiment_conf * 100, 1)
}
    # ---------------------------------------------------
    # Embeddings
    # ---------------------------------------------------

    def get_embedding(self, text):

        self._ensure_embedding_model()
        return self.embedding_model.encode(text)

    def get_embeddings_batch(self, texts):

        self._ensure_embedding_model()
        return self.embedding_model.encode(
            texts,
            batch_size=64,
            show_progress_bar=False
        )
