"""Streamlit chat front-end for the Telehealth Setup Assistant.

Run:  streamlit run streamlit_app.py
"""
from __future__ import annotations

import streamlit as st

from telehealth_assistant.interface.service import AssistantService

MAX_MESSAGE_CHARS = 2000
QUICK_ACTIONS = ["What is left?", "What's next?", "My camera is not working", "Join my visit", "Help"]


@st.cache_resource
def get_service() -> AssistantService:
    return AssistantService()


def start_session(service: AssistantService) -> None:
    session_id, welcome = service.start_session()
    st.session_state.session_id = session_id
    st.session_state.messages = [{"role": "assistant", "content": welcome}]
    st.session_state.last = None


def send(service: AssistantService, text: str) -> None:
    text = text[:MAX_MESSAGE_CHARS]
    st.session_state.messages.append({"role": "user", "content": text})
    result, _ = service.chat(st.session_state.session_id, text)
    st.session_state.messages.append({"role": "assistant", "content": result.reply})
    st.session_state.last = result


def sidebar(service: AssistantService) -> None:
    state = service.get_state(st.session_state.session_id)
    summary = service.manager.summary(state)
    with st.sidebar:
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
    if st.session_state.get("debug") and last is not None:
        with st.expander("NLU / dialogue debug (last turn)", expanded=True):
            st.json({"intent": last.intent, "confidence": last.confidence,
                     "entities": last.entities, "actions": last.actions})

    sidebar(service)


main()
