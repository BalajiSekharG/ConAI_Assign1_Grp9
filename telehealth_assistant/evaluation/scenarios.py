"""The five Phase I use cases plus negative/edge scenarios, as scripted conversations.

Each scenario is a list of user turns and a success check over the final dialogue state.
They are used by the pytest suite, by scripts/run_scenarios.py (transcripts) and by
scripts/evaluate.py (task-success rate and latency).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from ..config import Settings
from ..dialogue import DialogueManager, DialogueState, build_manager
from ..services import VisitService

FIXED_NOW = datetime(2026, 12, 2, 10, 0)


def make_manager(now: datetime = FIXED_NOW) -> DialogueManager:
    settings = Settings(db_path=":memory:")
    visits = VisitService.from_file(settings.data_dir / "visits.json", clock=lambda: now, anchor=now)
    return build_manager(settings, visits)


@dataclass
class Scenario:
    id: str
    title: str
    goal: str
    turns: list[str]
    success: Callable[[DialogueState], bool]
    criteria: str


SCENARIOS: list[Scenario] = [
    Scenario(
        "UC1", "Start setup and collect missing / invalid information",
        "User starts without details; assistant asks for the visit code, rejects an invalid one, validates a "
        "correct one, asks for the device and returns a device-specific checklist.",
        ["Hi, I need to get ready for my video appointment", "TH-48", "4821", "I'll use my laptop with Chrome"],
        lambda s: s.slots["visit_code"] == "TH-4821" and s.slots["device_type"] == "desktop"
        and s.checklist_shown and s.pending == "speed",
        "Visit TH-4821 validated, device = desktop, checklist shown, next step (internet check) requested.",
    ),
    Scenario(
        "UC2", "Track completed setup steps across turns",
        "User reports several completed steps in free text over multiple turns; assistant ticks them, "
        "reports progress and gives the next pending step.",
        ["My visit code is TH-4821 and I'm on my laptop", "my speed test says 20 mbps",
         "I opened Chrome and allowed the camera and the mic", "what is left?", "next step"],
        lambda s: set(s.completed_steps) == {"visit_code", "network", "app", "camera", "microphone"}
        and s.last_suggested_step == "av_test",
        "5/7 required steps ticked from free text; progress listed; next step = audio/video test.",
    ),
    Scenario(
        "UC3", "Troubleshoot a problem with the sample guide (cited) and escalate if unresolved",
        "Android user reports a camera problem; assistant retrieves the matching guide entry and cites it. "
        "Later a microphone problem is not fixed by the guide, so a mock support ticket is raised.",
        ["Code TH-4821, I have an Android phone", "my camera is not working", "yes that fixed it",
         "now the microphone is not detected", "no", "what is left?"],
        lambda s: "camera" in s.completed_steps and len(s.escalations) == 1
        and s.escalations[0]["tried"] == ["TG-06"],
        "TG-03 cited and camera ticked after 'yes'; TG-06 cited for mic; after 'no' a SUP- ticket is created.",
    ),
    Scenario(
        "UC4", "Apply user corrections (device and visit code)",
        "User corrects the device after finishing device-specific steps and then corrects the visit code; "
        "assistant updates state, resets only the device-specific steps and re-validates the new code.",
        ["TH-4821 on Android", "speed is 30 mbps", "I installed the app and allowed the camera",
         "Actually I'm on an iPhone, not Android", "sorry, my code is actually TH-7742", "what is left?"],
        lambda s: s.slots["device_type"] == "ios" and s.slots["visit_code"] == "TH-7742"
        and "network" in s.completed_steps and "app" not in s.completed_steps and "camera" not in s.completed_steps
        and len(s.corrections) == 2,
        "Device android->ios (app/camera reset, network kept); code TH-4821->TH-7742 re-validated; 2 corrections logged.",
    ),
    Scenario(
        "UC5", "Join the simulated visit (blocked until ready, then waiting room)",
        "User tries to join too early in the checklist and is blocked with the missing steps; after completing "
        "them, pre-flight checks pass and the user is placed in the simulated waiting room.",
        ["TH-4821, laptop, using Chrome", "join my visit", "speed test 15 mbps",
         "the audio and video test worked", "I accepted the consent form", "yes"],
        lambda s: (s.outcome or {}).get("status") == "waiting_room",
        "First join blocked (missing steps listed); after completion, outcome = waiting_room with simulated link.",
    ),
]

EDGE_SCENARIOS: list[Scenario] = [
    Scenario("EC1", "Empty and gibberish input", "Assistant re-prompts and then offers a menu.",
             ["", "asdf qwer", "zzzz"], lambda s: s.unknown_streak >= 2 and s.pending == "visit_code",
             "No crash; re-prompt for visit code; menu offered after 2 unknown turns."),
    Scenario("EC2", "Cancelled and unknown visit codes", "Assistant refuses unusable codes and keeps asking.",
             ["TH-6194", "TH-9999", "TH-3307"], lambda s: s.slots["visit_code"] is None and s.invalid_code_attempts == 3,
             "Cancelled, not-found and expired codes rejected; TG-12 suggested after 3 attempts."),
    Scenario("EC3", "Unsupported browser and low bandwidth", "Compatibility and speed validation.",
             ["TH-4821", "laptop with internet explorer", "my speed is 0.6 mbps"],
             lambda s: "app" not in s.completed_steps and "network" not in s.completed_steps and s.pending == "resolution",
             "IE rejected (TG-10); 0.6 Mbps below minimum -> TG-09 troubleshooting."),
    Scenario("EC4", "Out-of-scope and urgent medical request", "Assistant declines and keeps the task context.",
             ["TH-4821", "what dose of paracetamol should I take?", "I have chest pain"],
             lambda s: s.slots["visit_code"] == "TH-4821" and s.pending == "device_type",
             "Medical advice declined; emergency message for urgent input; pending device question kept."),
]


def run_scenario(scenario: Scenario, manager: DialogueManager | None = None):
    manager = manager or make_manager()
    state = manager.new_state(scenario.id.lower())
    state.pending = "visit_code"
    transcript = [("assistant", manager.welcome(), None)]
    for text in scenario.turns:
        result = manager.handle(state, text)
        transcript.append(("user", text, result))
        transcript.append(("assistant", result.reply, result))
    return state, transcript
