"""Tests for the Google Gemini response enhancer and graceful rule-based fallback."""
from __future__ import annotations

import httpx

from telehealth_assistant.dialogue.manager import TurnResult
from telehealth_assistant.services.llm_enhancer import GeminiEnhancer


def _sample_result(intent: str = "report_issue", reply: str = "Check camera permissions [TG-01].") -> TurnResult:
    return TurnResult(reply=reply, intent=intent, confidence=0.95, entities={}, actions=["retrieve_guide"])


def _sample_summary() -> dict:
    return {
        "visit": {"code": "TH-4821", "provider": "Dr. Asha Rao (synthetic)", "department": "General Medicine", "start": "2026-12-07 10:10"},
        "slots": {"visit_code": "TH-4821"},
        "device_label": "Desktop / laptop (Chrome)",
        "progress": {"done": 3, "total": 7},
        "steps": [
            {"id": "visit", "title": "Confirm visit code", "required": True, "done": True},
            {"id": "camera", "title": "Allow camera access", "required": True, "done": False},
        ],
        "outcome": None,
    }


def test_gemini_enhancer_success():
    class FakeResp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"candidates": [{"content": {"parts": [{"text": "Let's fix your camera—check Chrome's camera permission [TG-01]."}]}}]}

    called = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        called["url"] = url
        called["headers"] = headers
        called["payload"] = json
        return FakeResp()

    enhancer = GeminiEnhancer(api_key="test-key", model="gemini-2.5-flash", http_post=fake_post)
    out = enhancer.enhance("my camera is black", _sample_result(), _sample_summary(), [])
    assert out.engine == "llm"
    assert out.model == "gemini-2.5-flash"
    assert out.fallback_reason is None
    assert "[TG-01]" in out.reply
    assert called["headers"]["x-goog-api-key"] == "test-key"
    assert "gemini-2.5-flash:generateContent" in called["url"]


def test_gemini_enhancer_missing_key_falls_back(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    enhancer = GeminiEnhancer(api_key=None)
    res = _sample_result()
    out = enhancer.enhance("camera broken", res, _sample_summary(), [])
    assert out.engine == "rule_based"
    assert out.fallback_reason == "missing_api_key"
    assert out.reply == res.reply


def test_gemini_enhancer_bypasses_urgent_symptom():
    def should_not_call(*args, **kwargs):
        raise AssertionError("Gemini should not be called for urgent symptoms")

    enhancer = GeminiEnhancer(api_key="test-key", http_post=should_not_call)
    res = _sample_result(intent="urgent_symptom", reply="Please call emergency services immediately.")
    out = enhancer.enhance("I have chest pain", res, _sample_summary(), [])
    assert out.engine == "rule_based"
    assert out.fallback_reason == "safety_bypass"
    assert out.reply == res.reply


def test_gemini_enhancer_timeout_falls_back():
    def fake_post(*args, **kwargs):
        raise httpx.TimeoutException("timed out")

    enhancer = GeminiEnhancer(api_key="test-key", http_post=fake_post)
    res = _sample_result()
    out = enhancer.enhance("camera broken", res, _sample_summary(), [])
    assert out.engine == "rule_based"
    assert out.fallback_reason == "timeout"
    assert out.reply == res.reply
