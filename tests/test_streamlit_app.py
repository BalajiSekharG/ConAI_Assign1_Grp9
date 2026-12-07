from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")


def test_streamlit_chat_flow():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert at.sidebar.radio[0].value == "LLM-enhanced (Gemini)"
    assert "visit code" in at.chat_message[0].markdown[0].value.lower()
    at.chat_input[0].set_value("TH-4821, I'm on my laptop with Chrome").run()
    assert not at.exception
    assert "TH-4821" in " ".join(m.value for m in at.sidebar.markdown)
    at.sidebar.radio[0].set_value("Rule-based (offline)").run()
    assert not at.exception
    at.chat_input[0].set_value("my camera is not working").run()
    assert "TG-" in at.chat_message[-1].markdown[0].value
