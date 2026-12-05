"""Functional tests: the five Phase I use cases (Member 2 - dialogue manager)."""
import pytest

from telehealth_assistant.evaluation.scenarios import SCENARIOS, run_scenario


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s.id for s in SCENARIOS])
def test_use_case(scenario, manager):
    state, transcript = run_scenario(scenario, manager)
    assert scenario.success(state), scenario.criteria


def test_uc1_asks_for_missing_code_then_device(chat):
    r = chat("Hi, I need to get ready for my video appointment")
    assert "visit code" in r.reply
    r = chat("TH-48")
    assert "doesn't look like a visit code" in r.reply
    r = chat("4821")
    assert "Found your visit TH-4821" in r.reply and "Which device" in r.reply


def test_uc3_reply_cites_guide(chat):
    chat("TH-4821 iPhone")
    r = chat("my camera is not working")
    assert "[TG-02]" in r.reply and "Did that fix it?" in r.reply


def test_uc4_device_correction_keeps_generic_progress(chat):
    chat("TH-4821 on Android")
    chat("speed is 30 mbps")
    chat("I installed the app")
    r = chat("Actually I'm on an iPhone, not Android")
    assert "switched your device" in r.reply
    assert "network" in chat.state.completed_steps and "app" not in chat.state.completed_steps


def test_uc5_too_early_visit(chat):
    for t in ["TH-5530 laptop chrome", "20 mbps", "camera and mic allowed", "audio test passed",
              "consent accepted"]:
        chat(t)
    r = chat("join my visit")
    assert "opens at" in r.reply and chat.state.outcome["status"] == "ready_too_early"


def test_context_carried_for_issue_without_device(chat):
    chat("TH-4821")
    r = chat("my microphone is not working")
    assert "which device" in r.reply.lower()
    r = chat("an iPad")
    assert "[TG-05]" in r.reply
