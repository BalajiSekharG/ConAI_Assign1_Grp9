"""Input preprocessing: normalisation, contraction expansion, tokenisation and light stemming."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

CONTRACTIONS = {
    "can't": "cannot", "won't": "will not", "n't": " not", "i'm": "i am", "it's": "it is",
    "i've": "i have", "i'd": "i would", "i'll": "i will", "that's": "that is", "what's": "what is",
    "there's": "there is", "let's": "let us", "you're": "you are", "doesn't": "does not",
}

STOPWORDS = {
    "a", "an", "the", "is", "am", "are", "was", "were", "be", "been", "to", "of", "and", "or", "in",
    "on", "at", "for", "with", "my", "me", "i", "it", "this", "that", "so", "do", "does", "did",
    "please", "just", "can", "could", "would", "you", "your", "now", "have", "has", "had", "its",
}
NEGATIONS = {"not", "no", "never", "cannot", "nothing", "nobody", "without"}

SYNONYMS = {
    "mic": "microphone", "mike": "microphone", "cam": "camera", "webcam": "camera",
    "wifi": "internet", "wi-fi": "internet", "network": "internet", "connection": "internet",
    "audio": "sound", "speaker": "sound", "volume": "sound", "doctor": "provider", "doc": "provider",
    "physician": "provider", "laptop": "computer", "pc": "computer", "desktop": "computer",
    "crashing": "crash", "crashed": "crash", "frozen": "freeze", "freezing": "freeze", "froze": "freeze",
    "laggy": "lag", "lagging": "lag",
}

TOKEN_RE = re.compile(r"[a-z0-9]+(?:[.\-][a-z0-9]+)*")


@dataclass
class Preprocessed:
    raw: str
    normalized: str
    tokens: list[str] = field(default_factory=list)
    content_tokens: list[str] = field(default_factory=list)
    truncated: bool = False

    @property
    def is_empty(self) -> bool:
        return not self.tokens


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    text = text.lower().strip()
    for short, full in CONTRACTIONS.items():
        text = text.replace(short, full)
    return re.sub(r"\s+", " ", text)


def stem(token: str) -> str:
    """Very small suffix-stripping stemmer (good enough for a closed domain vocabulary)."""
    if len(token) <= 4 or token.isdigit():
        return token
    for suffix in ("ing", "edly", "ed", "ies", "es", "s"):
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            base = token[: -len(suffix)]
            if suffix == "ies":
                base += "y"
            return base
    return token


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text)


def canonical_tokens(tokens: list[str], keep_stopwords: bool = False) -> list[str]:
    out = []
    for tok in tokens:
        tok = SYNONYMS.get(tok, tok)
        if not keep_stopwords and tok in STOPWORDS:
            continue
        out.append(stem(tok))
    return out


def preprocess(text: str, max_chars: int = 500) -> Preprocessed:
    raw = text if isinstance(text, str) else ""
    truncated = len(raw) > max_chars
    normalized = normalize(raw[:max_chars])
    tokens = tokenize(normalized)
    return Preprocessed(raw=raw, normalized=normalized, tokens=tokens,
                        content_tokens=canonical_tokens(tokens), truncated=truncated)
