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


def test_bare_visit_code_is_relabelled_provide_info(chat):
    # The classifier has no intent for a bare code; the dialogue context supplies it.
    r = chat("TH-4821")
    assert r.intent == "provide_info"
    assert r.nlu_intent == "unknown" and r.confidence == 0.0
    assert r.relabelled
    assert "visit_validated" in r.actions


def test_low_confidence_turn_with_entities_still_acted_on(chat):
    # UC4 first turn: classifier confidence is below the 0.40 threshold,
    # but the code and device are still captured.
    r = chat("TH-4821 on Android")
    assert r.intent == "provide_info"
    assert chat.state.slots["visit_code"] == "TH-4821"
    assert chat.state.slots["device_type"] == "android"


def test_confident_turn_is_not_relabelled(chat):
    chat("TH-4821 laptop")
    r = chat("what is left?")
    assert r.intent == r.nlu_intent == "ask_progress"
    assert not r.relabelled


def test_escalates_after_one_attempt_when_guide_has_no_other_entry(chat):
    # UC3: the guide has one Android microphone entry (TG-06). After "no",
    # nothing else matches that component, so the ticket is raised before
    # MAX_TROUBLESHOOT_ATTEMPTS (2) is reached.
    chat("TH-4821 Android")
    r = chat("the microphone is not detected")
    assert "[TG-06]" in r.reply
    r = chat("no")
    assert "escalated" in r.actions
    esc = chat.state.escalations[-1]
    assert esc["tried"] == ["TG-06"]
    # The issue is closed and the assistant moves on to the next setup step.
    assert chat.state.issue is None
    assert chat.state.pending == "speed"


def test_speed_retest_is_not_logged_as_a_correction(chat):
    chat("TH-4821 iphone")
    chat("my speed is 0.6 mbps")
    r = chat("retested, now 25 mbps")
    assert chat.state.slots["speed_mbps"] == 25.0
    assert "network" in chat.state.completed_steps
    assert not any(c["slot"] == "speed_mbps" for c in chat.state.corrections)
    assert "correct_speed_mbps" not in r.actions


def test_speed_counts_as_correction_when_user_says_it_was_wrong(chat):
    chat("TH-4821 iphone")
    chat("my speed is 3 mbps")
    r = chat("sorry, I meant 30 mbps not 3")
    assert r.intent == "correction"
    assert {"slot": "speed_mbps", "old": 3.0, "new": 30.0}.items() <= chat.state.corrections[-1].items()


def test_device_switch_drops_the_old_os_version(chat):
    chat("TH-4821 iphone")
    r = chat("I have ios 12")
    assert "compatibility_failed" in r.actions
    chat("sorry, it is my android phone")
    assert chat.state.slots["device_type"] == "android"
    assert chat.state.slots["os_version"] is None   # iOS 12 must not be read as Android 12
    r = chat("it runs android 8")
    assert "compatibility_failed" in r.actions and "Android 8" in r.reply


def test_help_mid_setup_repeats_the_pending_question(chat):
    chat("TH-4821")
    assert chat.state.pending == "device_type"
    r = chat("what can you do")
    assert r.intent == "help"
    assert "Which device will you use" in r.reply
    assert chat.state.pending == "device_type"


def test_help_with_nothing_pending_shows_only_help(manager):
    state = manager.new_state("help-only")
    r = manager.handle(state, "what can you do")
    assert r.intent == "help"
    assert "Which device will you use" not in r.reply
