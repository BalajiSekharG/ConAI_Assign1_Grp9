"""Optional Google Gemini response enhancer grounded in the deterministic dialogue engine."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import httpx

if TYPE_CHECKING:
    from ..dialogue.manager import TurnResult

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

SYSTEM_INSTRUCTION = """You are the CareConnect Telehealth Setup Assistant (fictional demo, synthetic data only).
Rewrite or enhance the backend's grounded response so it sounds natural, warm, and concise.

Strict rules:
1. Keep every factual detail from the backend context accurate: visit code, provider, department, start time, remaining setup steps, [TG-XX] troubleshooting IDs, support ticket IDs (SUP-XXXXXX), and waiting-room URLs.
2. Never invent visit codes, appointment times, troubleshooting IDs, or links.
3. Never give medical advice, diagnoses, or medication guidance.
4. If the backend intent is "unknown", answer the user's telehealth-setup question helpfully using the current device and remaining setup steps, then guide them to the next step.
5. Keep replies concise (typically 2-5 short sentences or a brief bullet list)."""


@dataclass
class EnhancementResult:
    reply: str
    engine: str  # "llm" | "rule_based"
    model: str | None = None
    fallback_reason: str | None = None


def resolve_gemini_key(explicit_key: str | None = None) -> str:
    if explicit_key and explicit_key.strip():
        return explicit_key.strip()
    return (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()


class GeminiEnhancer:
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float = 12.0,
        http_post: Any = None,
    ):
        self.api_key = resolve_gemini_key(api_key)
        self.model = (model or os.environ.get("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL).strip()
        self.timeout = timeout
        self._post = http_post or httpx.post

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def enhance(
        self,
        user_message: str,
        result: TurnResult,
        summary: dict[str, Any],
        history: list[dict[str, str]] | None = None,
    ) -> EnhancementResult:
        if result.intent == "urgent_symptom":
            return EnhancementResult(result.reply, "rule_based", None, "safety_bypass")
        if not self.configured:
            return EnhancementResult(result.reply, "rule_based", None, "missing_api_key")

        recent = (history or [])[-6:]
        remaining = [s["title"] for s in summary.get("steps", []) if s.get("required") and not s.get("done")]
        context = {
            "visit": summary.get("visit"),
            "visit_code": summary.get("slots", {}).get("visit_code"),
            "device": summary.get("device_label"),
            "progress": summary.get("progress"),
            "remaining_required_steps": remaining,
            "outcome": summary.get("outcome"),
            "detected_intent": result.intent,
            "actions": result.actions,
            "backend_grounded_reply": result.reply,
            "recent_history": recent,
            "latest_user_message": user_message,
        }
        payload = {
            "system_instruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
            "contents": [{"role": "user", "parts": [{"text": json.dumps(context, ensure_ascii=False)}]}],
            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 400},
        }
        url = GEMINI_ENDPOINT.format(model=self.model)
        try:
            resp = self._post(
                url,
                headers={"x-goog-api-key": self.api_key, "Content-Type": "application/json"},
                json=payload,
                timeout=self.timeout,
            )
            resp.raise_for_status()
            data = resp.json()
            text = _extract_text(data)
            if not text:
                return EnhancementResult(result.reply, "rule_based", self.model, "empty_llm_response")
            return EnhancementResult(text, "llm", self.model, None)
        except httpx.TimeoutException:
            return EnhancementResult(result.reply, "rule_based", self.model, "timeout")
        except httpx.HTTPStatusError as exc:
            return EnhancementResult(result.reply, "rule_based", self.model, f"http_{exc.response.status_code}")
        except Exception:
            return EnhancementResult(result.reply, "rule_based", self.model, "request_error")


def _extract_text(data: dict[str, Any]) -> str:
    candidates = data.get("candidates") or []
    if not candidates:
        return ""
    parts = (candidates[0].get("content") or {}).get("parts") or []
    texts = [p.get("text", "") for p in parts if isinstance(p, dict) and p.get("text")]
    return "\n".join(texts).strip()
