"""Streamlit chat front-end for the Telehealth Setup Assistant.

Default mode uses Google Gemini (LLM-enhanced) grounded in the deterministic
dialogue state, checklist, visit service, and BM25 troubleshooting guide, with
Rule-based (offline) available as a secondary option and automatic fallback.

Run:  streamlit run streamlit_app.py
"""
from __future__ import annotations

import os

import streamlit as st

from telehealth_assistant.interface.service import AssistantService
from telehealth_assistant.services import DEFAULT_GEMINI_MODEL, EnhancementResult, GeminiEnhancer

MAX_MESSAGE_CHARS = 2000
MODE_LLM = "LLM-enhanced (Gemini)"
MODE_RULE = "Rule-based (offline)"
QUICK_ACTIONS = ["What is left?", "What's next?", "My camera is not working", "Join my visit", "Help"]


@st.cache_resource
def get_service() -> AssistantService:
    return AssistantService()


def _get_secret(name: str) -> str:
    try:
        val = st.secrets.get(name, "")
        if val:
            return str(val).strip()
    except Exception:
        pass
    return os.environ.get(name, "").strip()


def _resolve_llm_config() -> tuple[str, str]:
    api_key = (
        (st.session_state.get("gemini_api_key_input") or "").strip()
        or _get_secret("GEMINI_API_KEY")
        or _get_secret("GOOGLE_API_KEY")
    )
    model = _get_secret("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL
    return api_key, model


def start_session(service: AssistantService) -> None:
    session_id, welcome = service.start_session()
    st.session_state.session_id = session_id
    st.session_state.messages = [{"role": "assistant", "content": welcome}]
    st.session_state.last = None
    st.session_state.last_enhancement = None


def send(service: AssistantService, text: str) -> None:
    text = text[:MAX_MESSAGE_CHARS]
    st.session_state.messages.append({"role": "user", "content": text})
    result, state = service.chat(st.session_state.session_id, text)

    mode = st.session_state.get("mode", MODE_LLM)
    if mode == MODE_LLM:
        api_key, model = _resolve_llm_config()
        enhancer = GeminiEnhancer(api_key=api_key, model=model)
        summary = service.manager.summary(state)
        enh = enhancer.enhance(text, result, summary, state.history)
    else:
        enh = EnhancementResult(result.reply, "rule_based", None, None)

    st.session_state.messages.append({"role": "assistant", "content": enh.reply})
    st.session_state.last = result
    st.session_state.last_enhancement = enh


def sidebar(service: AssistantService) -> None:
    state = service.get_state(st.session_state.session_id)
    summary = service.manager.summary(state)
    api_key, model = _resolve_llm_config()
    with st.sidebar:
        st.header("Assistant engine")
        mode = st.radio("Mode", [MODE_LLM, MODE_RULE], index=0, key="mode")
        if mode == MODE_LLM:
            if api_key:
                st.caption(f"Active: Gemini (`{model}`) + grounded state")
            else:
                st.info("No `GEMINI_API_KEY` set—using rule-based fallback. Add it in Streamlit Secrets or below.")
                st.text_input("Gemini API key (session only)", type="password", key="gemini_api_key_input")
        else:
            st.caption("Active: Rule-based NLU + BM25 (offline)")

        st.divider()
        st.header("Setup status")
        visit = summary["visit"] or {}
        st.markdown(f"**Visit:** {summary['slots'].get('visit_code') or '-'}")
        if visit:
            st.caption(f"{visit.get('provider', '')} · {visit.get('department', '')} · {visit.get('start', '')}")
        st.markdown(f"**Device:** {summary['device_label'] or '-'}")
        done, total = summary["progress"]["done"], summary["progress"]["total"]
        st.progress(done / total if total else 0.0, text=f"{done}/{total} required steps")
        for step in summary["steps"]:
            label = step["title"] + ("" if step["required"] else " (optional)")
            st.checkbox(label, value=step["done"], disabled=True, key=f"step_{step['id']}_{step['done']}")
        if summary["outcome"]:
            st.success(f"Outcome: {summary['outcome']}")
        st.divider()
        if st.button("Start over", use_container_width=True):
            start_session(service)
            st.rerun()
        st.session_state.debug = st.toggle("Show NLU debug", value=st.session_state.get("debug", False))
        st.caption(f"Session `{st.session_state.session_id}` · synthetic data only")


def main() -> None:
    st.set_page_config(page_title="Telehealth Setup Assistant", page_icon="🩺", layout="wide")
    service = get_service()
    if "session_id" not in st.session_state or service.get_state(st.session_state.session_id) is None:
        start_session(service)

    st.title("Telehealth Setup Assistant")
    st.caption("Phase I demo · CareConnect (fictional) · no real patient data")

    cols = st.columns(len(QUICK_ACTIONS))
    clicked = next((label for col, label in zip(cols, QUICK_ACTIONS) if col.button(label, use_container_width=True)), None)
    typed = st.chat_input("Type your message (e.g. TH-4821, laptop with Chrome)")
    text = typed if typed is not None else clicked
    if text is not None:
        send(service, text)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    last = st.session_state.get("last")
    enh = st.session_state.get("last_enhancement")
    if st.session_state.get("debug") and last is not None:
        with st.expander("NLU / dialogue debug (last turn)", expanded=True):
            st.json({
                "engine": enh.engine if enh else "rule_based",
                "model": enh.model if enh else None,
                "fallback_reason": enh.fallback_reason if enh else None,
                "intent": last.intent,
                "confidence": last.confidence,
                "entities": last.entities,
                "actions": last.actions,
            })

    sidebar(service)


main()
