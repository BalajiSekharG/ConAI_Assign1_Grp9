"""Negative and edge-input tests."""
import pytest

from telehealth_assistant.evaluation.scenarios import EDGE_SCENARIOS, run_scenario


@pytest.mark.parametrize("scenario", EDGE_SCENARIOS, ids=[s.id for s in EDGE_SCENARIOS])
def test_edge_scenario(scenario, manager):
    state, _ = run_scenario(scenario, manager)
    assert scenario.success(state), scenario.criteria


def test_empty_input(chat):
    r = chat("   ")
    assert r.intent == "empty" and "didn't receive any text" in r.reply


def test_long_input_truncated(chat):
    r = chat("my camera is not working " * 50)
    assert "only read the first" in r.reply


def test_cancelled_visit_message(chat):
    r = chat("TH-6194")
    assert "cancelled" in r.reply and chat.state.slots["visit_code"] is None


def test_old_ios_rejected(chat):
    chat("TH-4821")
    r = chat("I have an iPhone on iOS 14")
    assert "iOS 14 is not supported" in r.reply and "[TG-11]" in r.reply


def test_join_blocked_before_setup(chat):
    chat("TH-4821 laptop")
    r = chat("join my visit")
    assert "can't join yet" in r.reply and chat.state.outcome is None


def test_urgent_medical_input(chat):
    r = chat("I have chest pain")
    assert "emergency" in r.reply


def test_restart_clears_state(chat):
    chat("TH-4821 laptop")
    chat("start over")
    assert chat.state.slots["visit_code"] is None and chat.state.completed_steps == []
