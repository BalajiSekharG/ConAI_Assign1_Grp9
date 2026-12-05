"""BM25 retrieval over the synthetic troubleshooting guide, with device-aware filtering.

Each guide entry is indexed on its title, symptom phrases and step text. Title/symptom
fields are weighted higher by repeating them in the indexed document (simple field boosting).
Results carry the entry id so the assistant can cite its source (e.g. "[TG-04]").
"""
from __future__ import annotations

import json
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from ..nlu.preprocess import canonical_tokens, normalize, tokenize


@dataclass(frozen=True)
class GuideEntry:
    id: str
    title: str
    devices: tuple[str, ...]
    symptoms: str
    steps: tuple[str, ...]
    related_step: str | None

    def applies_to(self, device: str | None) -> bool:
        return device is None or "all" in self.devices or device in self.devices


@dataclass
class RetrievalHit:
    entry: GuideEntry
    score: float


def _analyze(text: str) -> list[str]:
    return canonical_tokens(tokenize(normalize(text)))


class GuideRetriever:
    def __init__(self, entries: list[GuideEntry], k1: float = 1.5, b: float = 0.75, min_score: float = 1.0):
        self.entries = entries
        self.k1, self.b, self.min_score = k1, b, min_score
        self.docs = [_analyze(f"{e.title} {e.title} {e.symptoms} {e.symptoms} {' '.join(e.steps)}") for e in entries]
        self.doc_tf = [Counter(d) for d in self.docs]
        self.avgdl = sum(len(d) for d in self.docs) / max(len(self.docs), 1)
        n = len(self.docs)
        df = Counter(t for d in self.docs for t in set(d))
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.by_id = {e.id: e for e in entries}

    @classmethod
    def from_file(cls, path: str | Path, **kwargs) -> "GuideRetriever":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        entries = [GuideEntry(e["id"], e["title"], tuple(e["devices"]), e["symptoms"], tuple(e["steps"]),
                              e.get("related_step")) for e in data["entries"]]
        return cls(entries, **kwargs)

    def _bm25(self, query: list[str], idx: int) -> float:
        tf, dl = self.doc_tf[idx], len(self.docs[idx])
        score = 0.0
        for term in query:
            if term not in tf:
                continue
            f = tf[term]
            score += self.idf[term] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
        return score

    def search(self, query: str, device: str | None = None, top_k: int = 3,
               exclude: set[str] | None = None, prefer_steps: list[str] | None = None,
               step_boost: float = 2.0) -> list[RetrievalHit]:
        """Rank guide entries for a free-text problem description.

        prefer_steps: setup steps mentioned by the user (from entity extraction); entries
        linked to those steps get an additive boost so "camera" problems surface camera fixes.
        """
        q = _analyze(query)
        if not q:
            return []
        hits = []
        for i, entry in enumerate(self.entries):
            if not entry.applies_to(device) or (exclude and entry.id in exclude):
                continue
            score = self._bm25(q, i)
            if score > 0 and prefer_steps and entry.related_step in prefer_steps:
                score += step_boost
            if score >= self.min_score:
                hits.append(RetrievalHit(entry, round(score, 3)))
        hits.sort(key=lambda h: -h.score)
        return hits[:top_k]
