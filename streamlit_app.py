"""Streamlit chat front-end for the Telehealth Setup Assistant.

Default mode uses Google Gemini (LLM-enhanced) grounded in the deterministic
dialogue state, checklist, visit service, and BM25 troubleshooting guide, with
Rule-based (offline) available as a secondary option and automatic fallback.

Run:  streamlit run streamlit_app.py
"""
from __future__ import annotations

import html
import os
import tempfile
from pathlib import Path

import streamlit as st

from telehealth_assistant.interface.service import AssistantService
from telehealth_assistant.services import DEFAULT_GEMINI_MODEL, EnhancementResult, GeminiEnhancer
from telehealth_assistant.storage import SessionStore

MAX_MESSAGE_CHARS = 2000
MODE_LLM = "LLM-enhanced (Gemini)"
MODE_RULE = "Rule-based (offline)"
QUICK_ACTIONS = ["What is left?", "What's next?", "My camera is not working", "Join my visit", "Help"]
AVATARS = {"assistant": "🩺", "user": "🙂"}

CSS = """
<style>
/* ---- page ---- */
.block-container {padding-top: 3rem; padding-bottom: 6rem; max-width: 1100px;}
/* ---- hero ---- */
.th-hero {
  background: linear-gradient(120deg, #0F766E 0%, #0E7490 55%, #1D4ED8 100%);
  border-radius: 18px; padding: 1.6rem 1.9rem; color: #fff; margin-bottom: 1.1rem;
  box-shadow: 0 10px 30px rgba(15, 118, 110, .25); position: relative; overflow: hidden;
}
.th-hero:after {
  content: ""; position: absolute; right: -60px; top: -60px; width: 220px; height: 220px;
  border-radius: 50%; background: rgba(255,255,255,.08);
}
.th-hero h1 {color: #fff; font-size: 1.9rem; margin: 0 0 .25rem 0; padding: 0; font-weight: 700;}
.th-hero p {color: rgba(255,255,255,.88); margin: 0; font-size: .98rem;}
.th-badges {margin-top: .9rem; display: flex; gap: .45rem; flex-wrap: wrap;}
.th-badge {
  background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.28);
  color: #fff; border-radius: 999px; padding: .18rem .7rem; font-size: .78rem; font-weight: 600;
}
/* ---- stat cards ---- */
.th-stats {display: grid; grid-template-columns: repeat(3, 1fr); gap: .8rem; margin-bottom: 1rem;}
.th-stat {
  background: #fff; border: 1px solid #E3EAF0; border-radius: 14px; padding: .85rem 1rem;
  box-shadow: 0 2px 8px rgba(20, 33, 61, .04);
}
.th-stat .k {font-size: .72rem; text-transform: uppercase; letter-spacing: .06em; color: #5B6B82; font-weight: 700;}
.th-stat .v {font-size: 1.12rem; font-weight: 700; color: #14213D; margin-top: .15rem;}
.th-stat .s {font-size: .8rem; color: #5B6B82; margin-top: .1rem;}
.th-bar {height: 7px; background: #E6EEF2; border-radius: 99px; margin-top: .45rem; overflow: hidden;}
.th-bar > div {height: 100%; background: linear-gradient(90deg, #14B8A6, #0F766E); border-radius: 99px;}
/* ---- quick actions ---- */
div[data-testid="stHorizontalBlock"] .stButton > button {
  border-radius: 999px; border: 1px solid #C9DCE3; background: #fff; color: #0F766E;
  font-weight: 600; font-size: .85rem; transition: all .15s ease;
}
div[data-testid="stHorizontalBlock"] .stButton > button:hover {
  background: #0F766E; color: #fff; border-color: #0F766E; transform: translateY(-1px);
}
/* ---- chat ---- */
[data-testid="stChatMessage"] {
  background: #fff; border: 1px solid #E3EAF0; border-radius: 16px;
  padding: .8rem 1rem; margin-bottom: .55rem; box-shadow: 0 2px 6px rgba(20, 33, 61, .03);
}
/* ---- sidebar ---- */
section[data-testid="stSidebar"] {background: #0B3B3C;}
section[data-testid="stSidebar"] * {color: #E6F4F1;}
section[data-testid="stSidebar"] input {color: #14213D !important;}
section[data-testid="stSidebar"] .stButton > button {
  background: #14B8A6; border: none; color: #04201F !important; font-weight: 700; border-radius: 10px;
}
section[data-testid="stSidebar"] .stButton > button * {color: #04201F !important;}
.th-card {
  background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.12);
  border-radius: 14px; padding: .8rem .9rem; margin-bottom: .7rem;
}
.th-card .k {font-size: .7rem; text-transform: uppercase; letter-spacing: .07em; opacity: .7; font-weight: 700;}
.th-card .v {font-size: 1.05rem; font-weight: 700; margin-top: .1rem;}
.th-card .s {font-size: .8rem; opacity: .8; margin-top: .15rem;}
.th-steps {list-style: none; padding: 0; margin: .2rem 0 0 0;}
.th-steps li {display: flex; align-items: center; gap: .55rem; padding: .32rem 0; font-size: .88rem;}
.th-dot {
  width: 20px; height: 20px; border-radius: 50%; flex: 0 0 20px; display: inline-flex;
  align-items: center; justify-content: center; font-size: .72rem; font-weight: 800;
}
.th-dot.done {background: #14B8A6; color: #04201F !important;}
.th-dot.todo {border: 2px solid rgba(255,255,255,.35);}
.th-steps li.done span.t {opacity: .75; text-decoration: line-through;}
.th-opt {font-size: .7rem; opacity: .65; margin-left: .2rem;}
.th-outcome {
  background: #DCFCE7; color: #14532D !important; border-radius: 12px; padding: .6rem .8rem;
  font-weight: 600; font-size: .85rem; margin-bottom: .7rem;
}
.th-outcome * {color: #14532D !important;}
@media (max-width: 760px) {.th-stats {grid-template-columns: 1fr;}}
</style>
"""


def _pretty(text: str) -> str:
    """Show checklist ticks as icons and keep single line breaks, which Markdown would merge."""
    lines = []
    for line in text.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith("[x] "):
            line = "✅ " + stripped[4:]
        elif stripped.startswith("[ ] "):
            line = "⬜ " + stripped[4:]
        lines.append(line)
    return "  \n".join(lines)


def _e(value) -> str:
    """Escape server data before it goes into custom HTML."""
    return html.escape(str(value)) if value not in (None, "") else "&ndash;"


@st.cache_resource
def get_service() -> AssistantService:
    # Keep Streamlit sessions out of the repo: runtime/sessions.db is tracked in git, and on
    # Streamlit Cloud a redeploy restores that file under the open connection, after which
    # every write fails. TELEHEALTH_DB_PATH still overrides this.
    db_path = os.environ.get("TELEHEALTH_DB_PATH") or str(Path(tempfile.gettempdir()) / "telehealth_streamlit.db")
    return AssistantService(store=SessionStore(db_path))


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
        st.markdown("### 🩺 CareConnect")
        st.caption("Telehealth setup companion")

        visit = summary["visit"] or {}
        visit_sub = " · ".join(_e(visit[k]) for k in ("provider", "department", "start") if visit.get(k))
        st.markdown(
            f'<div class="th-card"><div class="k">Visit</div>'
            f'<div class="v">{_e(summary["slots"].get("visit_code"))}</div>'
            + (f'<div class="s">{visit_sub}</div>' if visit_sub else "")
            + f'</div><div class="th-card"><div class="k">Device</div>'
            f'<div class="v">{_e(summary["device_label"])}</div></div>',
            unsafe_allow_html=True,
        )

        done, total = summary["progress"]["done"], summary["progress"]["total"]
        st.markdown("**Setup checklist**")
        st.progress(done / total if total else 0.0, text=f"{done}/{total} required steps")
        items = "".join(
            f'<li class="{"done" if step["done"] else "todo"}">'
            f'<span class="th-dot {"done" if step["done"] else "todo"}">{"✓" if step["done"] else ""}</span>'
            f'<span class="t">{_e(step["title"])}</span>'
            + ("" if step["required"] else '<span class="th-opt">optional</span>')
            + "</li>"
            for step in summary["steps"]
        )
        st.markdown(f'<ul class="th-steps">{items}</ul>', unsafe_allow_html=True)
        if summary["outcome"]:
            status = summary["outcome"].get("status", "")
            st.markdown(f'<div class="th-outcome">✅ Outcome: {_e(status)}</div>', unsafe_allow_html=True)

        st.divider()
        st.markdown("**Assistant engine**")
        mode = st.radio("Mode", [MODE_LLM, MODE_RULE], index=0, key="mode", label_visibility="collapsed")
        if mode == MODE_LLM:
            if api_key:
                st.caption(f"Active: Gemini (`{model}`) + grounded state")
            else:
                st.info("No `GEMINI_API_KEY` set—using rule-based fallback. Add it in Streamlit Secrets or below.")
                st.text_input("Gemini API key (session only)", type="password", key="gemini_api_key_input")
        else:
            st.caption("Active: Rule-based NLU + BM25 (offline)")

        st.divider()
        if st.button("↺  Start over", use_container_width=True):
            start_session(service)
            st.rerun()
        st.session_state.debug = st.toggle("Show NLU debug", value=st.session_state.get("debug", False))
        st.caption(f"Session `{st.session_state.session_id}` · synthetic data only")


def header(service: AssistantService) -> None:
    summary = service.manager.summary(service.get_state(st.session_state.session_id))
    engine = "Gemini + grounded state" if st.session_state.get("mode", MODE_LLM) == MODE_LLM else "Rule-based · offline"
    st.markdown(
        '<div class="th-hero"><h1>Telehealth Setup Assistant</h1>'
        "<p>Get your device, connection and visit ready before the doctor joins.</p>"
        '<div class="th-badges"><span class="th-badge">Phase I demo</span>'
        '<span class="th-badge">CareConnect (fictional)</span>'
        '<span class="th-badge">No real patient data</span>'
        f'<span class="th-badge">{_e(engine)}</span></div></div>',
        unsafe_allow_html=True,
    )
    done, total = summary["progress"]["done"], summary["progress"]["total"]
    pct = round(100 * done / total) if total else 0
    visit = summary["visit"] or {}
    st.markdown(
        '<div class="th-stats">'
        f'<div class="th-stat"><div class="k">Visit</div><div class="v">{_e(summary["slots"].get("visit_code"))}</div>'
        f'<div class="s">{_e(visit.get("department")) if visit else "Send your visit code"}</div></div>'
        f'<div class="th-stat"><div class="k">Device</div><div class="v">{_e(summary["device_label"])}</div>'
        f'<div class="s">{"Instructions tailored" if summary["device_label"] else "Laptop, iPhone or Android"}</div></div>'
        f'<div class="th-stat"><div class="k">Progress</div><div class="v">{done}/{total} steps</div>'
        f'<div class="th-bar"><div style="width:{pct}%"></div></div></div>'
        "</div>",
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="Telehealth Setup Assistant", page_icon="🩺", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    service = get_service()
    if "session_id" not in st.session_state or service.get_state(st.session_state.session_id) is None:
        start_session(service)

    top = st.container()
    cols = st.columns(len(QUICK_ACTIONS))
    clicked = next((label for col, label in zip(cols, QUICK_ACTIONS) if col.button(label, use_container_width=True)), None)
    typed = st.chat_input("Type your message (e.g. TH-4821, laptop with Chrome)")
    text = typed if typed is not None else clicked
    if text is not None:
        send(service, text)

    # The header reads the state after this turn, so it is drawn into a slot placed above the buttons.
    with top:
        header(service)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"], avatar=AVATARS.get(msg["role"])):
            st.markdown(_pretty(msg["content"]) if msg["role"] == "assistant" else msg["content"])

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
