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


@pytest.mark.parametrize("text", [
    "I am bleeding a lot",          # was classified as a correction
    "I can't breathe",              # was routed to device troubleshooting
    "this is an emergency",
    "I think I'm having a heart attack",
    "my dad fainted",
])
def test_urgent_phrase_overrides_classifier(chat, text):
    r = chat(text)
    assert r.intent == "urgent_symptom"
    assert "call your local emergency number" in r.reply
    assert "urgent" in r.actions


def test_urgent_turn_leaves_setup_state_untouched(chat):
    chat("TH-4821")
    before = (dict(chat.state.slots), list(chat.state.completed_steps), chat.state.pending)
    r = chat("I can't breathe and my camera is not working on my phone")
    assert r.intent == "urgent_symptom"
    assert (chat.state.slots, chat.state.completed_steps, chat.state.pending) == before
    # The pending question is asked again so the user can carry on afterwards.
    assert r.reply.startswith("If this is a medical emergency")
    assert "Which device will you use" in r.reply


def test_non_urgent_medical_question_is_still_declined(chat):
    r = chat("what dose of paracetamol should I take?")
    assert r.intent == "out_of_scope"
    assert "emergency number" not in r.reply


def test_restart_clears_state(chat):
    chat("TH-4821 laptop")
    chat("start over")
    assert chat.state.slots["visit_code"] is None and chat.state.completed_steps == []
