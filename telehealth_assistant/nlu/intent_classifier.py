"""Hybrid intent classifier: high-precision rules + a multinomial Naive Bayes model.

The Naive Bayes model is implemented from scratch (no ML library) and trained on the
synthetic utterances in data/intents.json. Rules handle short, unambiguous inputs and
domain cues (e.g. "actually ... not ..." for corrections) where a bag-of-words model is weak.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from .preprocess import canonical_tokens, normalize, tokenize

UNKNOWN = "unknown"


def featurize(text: str) -> list[str]:
    tokens = canonical_tokens(tokenize(normalize(text)), keep_stopwords=True)
    feats = list(tokens)
    feats += [f"{a}_{b}" for a, b in zip(tokens, tokens[1:])]
    if any(t in {"not", "no", "cannot", "never", "nothing"} for t in tokens):
        feats.append("__NEG__")
    return feats


@dataclass
class IntentPrediction:
    intent: str
    confidence: float
    source: str  # "rule" | "model" | "fallback"
    scores: dict[str, float] | None = None


class NaiveBayesIntentClassifier:
    def __init__(self, alpha: float = 0.5):
        self.alpha = alpha
        self.class_counts: Counter = Counter()
        self.feature_counts: dict[str, Counter] = defaultdict(Counter)
        self.vocab: set[str] = set()
        self.total_features: dict[str, int] = {}

    def fit(self, examples: list[tuple[str, str]]) -> "NaiveBayesIntentClassifier":
        for text, label in examples:
            self.class_counts[label] += 1
            feats = featurize(text)
            self.feature_counts[label].update(feats)
            self.vocab.update(feats)
        self.total_features = {c: sum(fc.values()) for c, fc in self.feature_counts.items()}
        return self

    def predict_proba(self, text: str) -> dict[str, float]:
        feats = [f for f in featurize(text) if f in self.vocab]
        if not feats:
            return {}
        n_docs = sum(self.class_counts.values())
        v = len(self.vocab)
        log_scores = {}
        for label, count in self.class_counts.items():
            score = math.log(count / n_docs)
            denom = self.total_features[label] + self.alpha * v
            for f in feats:
                score += math.log((self.feature_counts[label][f] + self.alpha) / denom)
            log_scores[label] = score
        top = max(log_scores.values())
        exp = {k: math.exp(s - top) for k, s in log_scores.items()}
        z = sum(exp.values())
        return {k: e / z for k, e in sorted(exp.items(), key=lambda kv: -kv[1])}


RULES: list[tuple[str, re.Pattern]] = [
    ("restart", re.compile(r"^(start over|restart|reset|begin again|new session)\b")),
    ("correction", re.compile(r"\b(actually|i meant|correction|i made a mistake|wrong code|change my (device|code|browser)|instead of)\b")),
    ("correction", re.compile(r"^(no|sorry)[, ]+(it is|i am|i use|i have|i'm|my)\b")),
    ("affirm", re.compile(r"^(yes|yeah|yep|yup|sure|ok|okay|correct|fixed|it worked|that worked|that fixed it)[.!? ]*$")),
    ("deny", re.compile(r"^(no|nope|not yet|negative|no luck|still not working|still the same)[.! ]*$")),
    ("thanks", re.compile(r"^(thanks|thank you|cheers)\b[\w ]{0,20}$")),
    ("goodbye", re.compile(r"^(bye|goodbye|quit|exit)\b")),
    ("greet", re.compile(r"^(hi|hello|hey|good (morning|afternoon|evening))( there)?[.!? ]*$")),
    ("out_of_scope", re.compile(r"\b(dose|dosage|diagnos\w*|symptom\w*|chest pain|prescri\w*|medication|refill|cost|price|bill|weather|joke)\b")),
]


class HybridIntentClassifier:
    def __init__(self, model: NaiveBayesIntentClassifier, threshold: float = 0.40):
        self.model = model
        self.threshold = threshold

    @classmethod
    def from_file(cls, path: str | Path, threshold: float = 0.40) -> "HybridIntentClassifier":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        examples = [(u, intent) for intent, utts in data["intents"].items() for u in utts]
        return cls(NaiveBayesIntentClassifier().fit(examples), threshold)

    def predict(self, text: str) -> IntentPrediction:
        norm = normalize(text)
        if not norm:
            return IntentPrediction(UNKNOWN, 0.0, "fallback")
        for intent, pattern in RULES:
            if pattern.search(norm):
                return IntentPrediction(intent, 1.0, "rule")
        proba = self.model.predict_proba(norm)
        if not proba:
            return IntentPrediction(UNKNOWN, 0.0, "fallback", {})
        intent, conf = next(iter(proba.items()))
        if conf < self.threshold:
            return IntentPrediction(UNKNOWN, conf, "fallback", proba)
        return IntentPrediction(intent, conf, "model", proba)
