"""Dialogue manager: combines NLU output with the dialogue state and decides the next action.

Pipeline per turn:
  preprocess -> intent + entities -> contextual re-interpretation (pending question)
  -> slot filling / validation / corrections -> intent policy -> template response
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

from ..config import Settings, get_settings
from ..knowledge import GuideRetriever, SetupChecklist
from ..nlu import EntityExtractor, Entities, HybridIntentClassifier, preprocess
from ..services import VisitService, run_preflight
from ..services.device_check import browser_problem, os_problem
from . import responses as R
from .state import DialogueState

# Checked on every turn, before the classifier's intent is used. Text is already
# normalised, so "can't" arrives as "cannot".
URGENT_RE = re.compile(
    r"\b(chest pains?|emergency|bleeding|cannot breathe|can not breathe|(trouble|difficulty) breathing|"
    r"short of breath|heart attack|stroke|seizure|overdos\w*|unconscious|passed out|fainted|"
    r"suicid\w*|kill myself|self harm)\b")


@dataclass
class TurnResult:
    """Outcome of one turn.

    ``intent`` is the intent the policy acted on, after ``_contextualize``.
    ``confidence`` and ``nlu_intent`` are what the classifier itself returned.
    The two can differ: a bare visit code such as ``TH-4821`` is classified
    ``unknown`` with confidence 0.0, then relabelled ``provide_info`` because it
    carries an entity. A relabelled turn can therefore show a confidence below
    the 0.40 threshold, or 0.0.
    """

    reply: str
    intent: str
    confidence: float
    entities: dict = field(default_factory=dict)
    actions: list[str] = field(default_factory=list)
    nlu_intent: str = ""

    @property
    def relabelled(self) -> bool:
        """True when the dialogue context changed the classifier's intent."""
        return bool(self.nlu_intent) and self.nlu_intent != self.intent


class _Turn:
    """Mutable scratchpad for one turn (reply parts and actions taken)."""

    def __init__(self, text: str, entities: Entities):
        self.text = text
        self.entities = entities
        self.parts: list[str] = []
        self.actions: list[str] = []
        self.slot_changed = False
        self.speed_handled = False

    def say(self, msg: str) -> None:
        if msg:
            self.parts.append(msg)


class DialogueManager:
    def __init__(self, classifier: HybridIntentClassifier, extractor: EntityExtractor, retriever: GuideRetriever,
                 checklist: SetupChecklist, visits: VisitService, settings: Settings | None = None):
        self.classifier = classifier
        self.extractor = extractor
        self.retriever = retriever
        self.checklist = checklist
        self.visits = visits
        self.settings = settings or get_settings()

    # ------------------------------------------------------------------ public API
    def new_state(self, session_id: str) -> DialogueState:
        return DialogueState(session_id=session_id)

    def welcome(self) -> str:
        return f"{R.WELCOME}\n\n{R.VISIT_CODE_QUESTION}"

    def handle(self, state: DialogueState, text: str) -> TurnResult:
        pre = preprocess(text, self.settings.max_input_chars)
        state.turn += 1
        if pre.is_empty:
            reply = "I didn't receive any text. " + self._reprompt(state)
            state.remember("user", text or "", "empty")
            state.remember("assistant", reply)
            return TurnResult(reply, "empty", 0.0)

        pred = self.classifier.predict(pre.normalized)
        ents = self.extractor.extract(pre.normalized, expected_slot=state.pending)
        # Safety first: an urgent phrase overrides whatever the classifier said, and
        # its entities are not applied, so the setup state is left exactly as it was.
        urgent = bool(URGENT_RE.search(pre.normalized))
        intent = "urgent_symptom" if urgent else self._contextualize(state, pred.intent, ents)
        turn = _Turn(pre.normalized, ents)
        if pre.truncated:
            turn.say(f"(Your message was long, so I only read the first {self.settings.max_input_chars} characters.)")

        if not urgent:
            if state.pending == "resolution" and intent not in {"affirm", "deny", "report_problem"}:
                state.pending, state.issue = None, None
            self._apply_entities(state, turn, intent)

        handler = getattr(self, f"_on_{intent}", self._on_unknown)
        handler(state, turn)
        if intent != "unknown":
            state.unknown_streak = 0

        reply = "\n\n".join(turn.parts) or self._reprompt(state)
        state.remember("user", text, intent)
        state.remember("assistant", reply)
        return TurnResult(reply, intent, round(pred.confidence, 3), ents.as_dict(), turn.actions,
                          nlu_intent=pred.intent)

    def summary(self, state: DialogueState) -> dict:
        device = state.slots.get("device_type")
        done, total = self.checklist.progress(device, state.completed_steps)
        return {
            "session_id": state.session_id,
            "slots": state.slots,
            "visit": state.visit,
            "device_label": self.checklist.device_labels.get(device),
            "progress": {"done": done, "total": total},
            "steps": [{"id": s.id, "title": s.title, "required": s.required, "done": s.id in state.completed_steps}
                      for s in self.checklist.steps_for(device)],
            "pending": state.pending,
            "outcome": state.outcome,
            "escalations": state.escalations,
            "corrections": state.corrections,
        }

    # ------------------------------------------------------------------ NLU post-processing
    def _contextualize(self, state: DialogueState, intent: str, ents: Entities) -> str:
        """Re-interpret short/ambiguous replies using the question we just asked.

        Rules, in order:
        1. While waiting for a fix outcome (``pending == "resolution"``), a step
           report or problem report with no step named is read as yes / no.
        2. While waiting to confirm joining, "yes" means ``join_visit``.
        3. A "correction" with nothing earlier to correct is plain ``provide_info``.
        4. A low-information intent (unknown / yes / no / greeting) that carries
           a slot value (code, device, speed, browser, OS) is ``provide_info``.
           This is why "TH-4821" alone is ``provide_info`` with confidence 0.0.
        """
        if state.pending == "resolution":
            if intent == "report_step_done" and not ents.steps:
                return "affirm"
            if intent == "report_problem" and not ents.steps:
                return "deny"
        if state.pending == "confirm_join":
            if intent == "affirm":
                return "join_visit"
        if intent == "correction" and not (
                (ents.device_type and state.slots["device_type"]) or (ents.visit_code and state.slots["visit_code"])
                or (ents.browser and state.slots["browser"]) or ents.negated_device_types
                or not (ents.device_type or ents.visit_code or ents.browser)):
            return "provide_info"
        if intent in {"unknown", "affirm", "deny", "greet"} and (
                ents.visit_code or ents.invalid_visit_code or ents.device_type or ents.speed_mbps is not None
                or ents.browser or ents.os_version):
            return "provide_info"
        return intent

    # ------------------------------------------------------------------ slot filling
    def _apply_entities(self, state: DialogueState, turn: _Turn, intent: str) -> None:
        e, slots = turn.entities, state.slots
        if e.invalid_visit_code:
            state.invalid_code_attempts += 1
            turn.say(f"'{e.invalid_visit_code}' doesn't look like a visit code. Codes are TH followed by 4 digits, e.g. TH-1234.")
            state.pending = "visit_code"
            turn.actions.append("reject_invalid_code")
        if e.visit_code and e.visit_code != slots["visit_code"]:
            self._set_visit_code(state, turn, e.visit_code)
        if e.device_type and e.device_type != slots["device_type"]:
            self._set_device(state, turn, e.device_type)
        elif intent == "correction" and e.negated_device_types and not e.device_type:
            turn.say("Which device are you using instead? (laptop/desktop, iPhone/iPad, or Android)")
            state.pending = "device_type"
        if e.browser and e.browser != slots["browser"]:
            self._record_change(state, turn, "browser", e.browser)
        if e.browser_version is not None:
            slots["browser_version"] = e.browser_version
        if e.os_version is not None:
            slots["os_version"] = e.os_version
        if e.browser or e.browser_version is not None or e.os_version is not None:
            self._check_compatibility(state, turn)
        if e.speed_mbps is not None:
            self._set_speed(state, turn, e.speed_mbps, correcting=intent == "correction")

    def _record_change(self, state: DialogueState, turn: _Turn, slot: str, value, *, log: bool = True) -> object:
        """Set a slot and return its old value.

        A changed value is logged in ``state.corrections`` unless ``log`` is False,
        which is for values that change for real rather than because the user
        misspoke, such as a new speed-test result.
        """
        old = state.slots[slot]
        state.slots[slot] = value
        turn.slot_changed = True
        if log and old is not None and old != value:
            state.corrections.append({"turn": state.turn, "slot": slot, "old": old, "new": value})
            turn.actions.append(f"correct_{slot}")
        return old

    def _set_visit_code(self, state: DialogueState, turn: _Turn, code: str) -> None:
        lk = self.visits.lookup(code)
        if not lk.usable:
            state.invalid_code_attempts += 1
            msgs = {
                "not_found": f"I couldn't find a visit with code {code}. Please check your confirmation and try again.",
                "cancelled": f"Visit {code} was cancelled, so it can't be joined. Please contact the clinic to rebook, or send another code.",
                "expired": f"The join window for visit {code} (started {lk.visit['start'] if lk.visit else ''}) has closed. Please contact the clinic to rebook.",
            }
            turn.say(msgs.get(lk.status, "That code is not valid."))
            if state.invalid_code_attempts >= 3:
                turn.say("If your code keeps failing, see Troubleshooting Guide [TG-12] \"Visit code or visit link not working\" "
                         "or contact the clinic for a new code.")
            state.pending = "visit_code"
            turn.actions.append(f"visit_{lk.status}")
            return
        old = self._record_change(state, turn, "visit_code", code)
        state.visit = lk.visit
        state.invalid_code_attempts = 0
        state.mark_done("visit_code")
        if state.pending == "visit_code":
            state.pending = None
        prefix = f"Updated your visit code from {old} to {code}. " if old else ""
        turn.say(prefix + R.visit_found_text(lk.visit, lk.status, lk.opens_at.strftime("%H:%M") if lk.opens_at else None))
        turn.actions.append("visit_validated")

    def _set_device(self, state: DialogueState, turn: _Turn, device: str) -> None:
        old = self._record_change(state, turn, "device_type", device)
        if state.pending == "device_type":
            state.pending = None
        label = self.checklist.device_labels[device]
        if old:
            reset = [s for s in self.checklist.device_specific_ids if state.unmark(s)]
            msg = f"Got it - switched your device from {self.checklist.device_labels[old]} to {label}."
            if reset:
                titles = [self.checklist.get(s, device).title.lower() for s in self.checklist.step_ids if s in reset]
                msg += (f" I've reset {R.human_list(titles)} because they have to be done again on the new device; "
                        "your other progress is kept.")
            if device != "desktop":
                state.slots["browser"] = state.slots["browser_version"] = None
            # The OS version described the old device (iOS 12 is not Android 12),
            # so drop it; the new device's version is checked when the user gives it.
            state.slots["os_version"] = None
            turn.say(msg)
        else:
            turn.say(f"Great - device set to: {label}.")

    def _check_compatibility(self, state: DialogueState, turn: _Turn) -> None:
        s = state.slots
        problem = browser_problem(s["browser"], s["browser_version"]) if s["device_type"] in (None, "desktop") \
            else os_problem(s["device_type"], s["os_version"])
        if problem:
            state.unmark("app")
            ref = "[TG-10] \"Browser not supported\"" if s["device_type"] in (None, "desktop") \
                else "[TG-11] \"App will not install or device too old\""
            turn.say(f"Compatibility problem: {problem} (Troubleshooting Guide {ref}).")
            turn.actions.append("compatibility_failed")
        elif s["browser"] and s["device_type"] in (None, "desktop"):
            msg = f"{s['browser'].title()} is a supported browser"
            if state.mark_done("app"):
                msg += " - marked 'open a supported browser' as done"
            turn.say(msg + ".")

    def _set_speed(self, state: DialogueState, turn: _Turn, speed: float, correcting: bool = False) -> None:
        # Running the speed test again gives a new measurement, not a correction;
        # it only counts as one when the user says the earlier figure was wrong.
        self._record_change(state, turn, "speed_mbps", speed, log=correcting)
        turn.speed_handled = True
        minimum = self.settings.min_speed_mbps
        if state.pending == "speed":
            state.pending = None
        if speed >= minimum:
            state.mark_done("network")
            turn.say(f"{speed:g} Mbps meets the {minimum:g} Mbps minimum - internet check done.")
            turn.actions.append("network_ok")
        else:
            state.unmark("network")
            turn.say(f"{speed:g} Mbps is below the {minimum:g} Mbps minimum needed for video.")
            state.issue = {"query": "slow internet low speed test", "prefer": ["network"], "tried": []}
            turn.actions.append("network_low")
            self._troubleshoot(state, turn)

    # ------------------------------------------------------------------ policy helpers
    def _advance(self, state: DialogueState, turn: _Turn) -> None:
        """Move the task forward: resume an issue, ask for a missing slot, or give the next step."""
        if state.pending == "resolution":
            return
        device = state.slots["device_type"]
        if state.issue and not state.issue["tried"] and device:
            self._troubleshoot(state, turn)
            return
        if not state.slots["visit_code"]:
            if not any(a.startswith(("visit_", "reject_invalid")) for a in turn.actions):
                turn.say(R.VISIT_CODE_QUESTION)
            state.pending = "visit_code"
            return
        if not device:
            state.pending = "device_type"
            turn.say(R.DEVICE_QUESTION)
            return
        if not state.checklist_shown:
            state.checklist_shown = True
            turn.say(R.checklist_text(self.checklist, device, state.completed_steps))
        nxt = self.checklist.next_step(device, state.completed_steps)
        done, total = self.checklist.progress(device, state.completed_steps)
        if nxt is None or not nxt.required:
            tip = f"\n(Optional tip: {nxt.instructions})" if nxt else ""
            turn.say(f"All {total} required steps are done - you're ready to join.{tip}\nShall I connect you to the visit now? (yes/no)")
            state.pending, state.last_suggested_step = "confirm_join", (nxt.id if nxt else None)
            return
        turn.say(R.next_step_text(nxt, done, total))
        state.last_suggested_step = nxt.id
        state.pending = "speed" if nxt.id == "network" else None

    def _troubleshoot(self, state: DialogueState, turn: _Turn) -> None:
        issue = state.issue
        device = state.slots["device_type"]
        if device is None:
            state.pending = "device_type"
            turn.say("To find the right fix, " + R.DEVICE_QUESTION[0].lower() + R.DEVICE_QUESTION[1:])
            return
        hits = self.retriever.search(issue["query"], device, top_k=5, exclude=set(issue["tried"]),
                                     prefer_steps=issue.get("prefer"))
        prefer = issue.get("prefer") or []
        if prefer and hits:
            focused = [h for h in hits if h.entry.related_step in prefer]
            # keep follow-up suggestions on the component the user complained about
            hits = focused if (focused or issue["tried"]) else hits
        if not hits or len(issue["tried"]) >= self.settings.max_troubleshoot_attempts:
            self._escalate(state, turn, found=bool(issue["tried"]))
            return
        entry = hits[0].entry
        issue["tried"].append(entry.id)
        issue["related_step"] = entry.related_step
        issue["mark_on_fix"] = entry.related_step in (issue.get("prefer") or [])
        if entry.related_step and state.unmark(entry.related_step):
            issue["mark_on_fix"] = True
            turn.say(f"I've unticked '{self.checklist.get(entry.related_step, device).title}' until this is fixed.")
        state.pending = "resolution"
        turn.say(R.guide_text(entry, len(issue["tried"])))
        turn.actions.append(f"retrieved_{entry.id}")

    def _escalate(self, state: DialogueState, turn: _Turn, found: bool) -> None:
        issue = state.issue or {"query": turn.text, "tried": []}
        ticket = "SUP-" + hashlib.sha1(f"{state.session_id}:{issue['query']}:{state.turn}".encode()).hexdigest()[:6].upper()
        state.escalations.append({"ticket": ticket, "issue": issue["query"], "tried": issue["tried"],
                                  "device": state.slots["device_type"], "visit_code": state.slots["visit_code"]})
        lead = ("Sorry, the guide steps didn't solve it." if found
                else "I couldn't find a matching entry in the troubleshooting guide for that.")
        turn.say(f"{lead} I've flagged this for the (simulated) support team - ticket {ticket}. "
                 "They will contact you before the visit. You can keep going with the other setup steps meanwhile.")
        turn.actions.append("escalated")
        state.issue, state.pending = None, None

    def _reprompt(self, state: DialogueState) -> str:
        return {
            "visit_code": R.VISIT_CODE_QUESTION,
            "device_type": R.DEVICE_QUESTION,
            "speed": R.SPEED_QUESTION,
            "resolution": "Did the last fix work? (yes/no)",
            "confirm_join": "Shall I connect you to the visit now? (yes/no)",
        }.get(state.pending or "", "How can I help with your telehealth setup? Type 'help' to see what I can do.")

    def _join(self, state: DialogueState, turn: _Turn) -> None:
        if not state.slots["visit_code"] or not state.slots["device_type"]:
            turn.say("Before joining I need a couple of details.")
            self._advance(state, turn)
            return
        device = state.slots["device_type"]
        missing = self.checklist.missing_required(device, state.completed_steps)
        if missing:
            turn.say("You can't join yet - these required steps are still open: "
                     + R.human_list([m.title.lower() for m in missing]) + ".")
            state.pending = None
            self._advance(state, turn)
            turn.actions.append("join_blocked")
            return
        s = state.slots
        checks = run_preflight(device, s["browser"], s["browser_version"], s["os_version"], s["speed_mbps"],
                               state.completed_steps, self.settings.min_speed_mbps)
        failed = [c for c in checks if not c.passed]
        if failed:
            turn.say("Pre-flight check failed: " + "; ".join(f"{c.name}: {c.detail}" for c in failed) + ".")
            for c in failed:
                if c.name in state.completed_steps:
                    state.unmark(c.name)
            self._advance(state, turn)
            turn.actions.append("preflight_failed")
            return
        result = self.visits.join(s["visit_code"], state.session_id)
        state.pending = None
        turn.actions.append(f"join_{result.status}")
        if result.success:
            state.outcome = {"status": result.status, "waiting_room_url": result.waiting_room_url,
                             "queue_position": result.queue_position, "visit_code": s["visit_code"]}
            turn.say(f"Pre-flight check passed (network, compatibility, camera, microphone).\n{result.message}\n"
                     f"Waiting-room link (simulated): {result.waiting_room_url}\n"
                     f"You are number {result.queue_position} in the queue. Keep this window open; the provider will admit you.")
        elif result.status == "too_early":
            state.outcome = {"status": "ready_too_early", "visit_code": s["visit_code"]}
            turn.say(f"Your device is fully set up. {result.message} Come back then and say 'join my visit'.")
        else:
            turn.say(result.message)

    # ------------------------------------------------------------------ intent handlers
    def _on_greet(self, state, turn):
        turn.say("Hello! I'm the Telehealth Setup Assistant.")
        self._advance(state, turn)

    def _on_start_setup(self, state, turn):
        if not turn.parts:
            turn.say("Sure, let's get you ready for your video visit.")
        self._advance(state, turn)

    def _on_provide_info(self, state, turn):
        self._advance(state, turn)

    def _on_report_step_done(self, state, turn):
        device = state.slots["device_type"]
        steps = [s for s in turn.entities.steps if not (s == "network" and turn.speed_handled)]
        if not steps and not turn.speed_handled and state.last_suggested_step:
            steps = [state.last_suggested_step]
        if not steps:
            if not turn.speed_handled:
                turn.say("Which step did you complete? For example: 'I installed the app' or 'camera allowed'.")
            else:
                self._advance(state, turn)
            return
        marked, notes = [], []
        if "av_test" in steps:
            for implied in ("camera", "microphone"):
                if implied not in steps and implied not in state.completed_steps:
                    steps.append(implied)
                    notes.append(implied)
        for step_id in steps:
            if step_id == "network" and state.slots["speed_mbps"] is None:
                state.pending = "speed"
                turn.say("Thanks. To confirm the internet check, " + R.SPEED_QUESTION[0].lower() + R.SPEED_QUESTION[1:])
                continue
            if step_id == "app" and "compatibility_failed" in turn.actions:
                continue
            if state.mark_done(step_id):
                marked.append(self.checklist.get(step_id, device).title)
        if marked:
            msg = "Marked as done: " + R.human_list(marked) + "."
            if notes:
                msg += " (A working audio/video test also confirms camera and microphone access.)"
            turn.say(msg)
            turn.actions.append("steps_marked")
        elif not turn.parts:
            turn.say("Those steps were already marked as done.")
        if state.pending != "speed":
            self._advance(state, turn)

    def _on_report_problem(self, state, turn):
        if turn.speed_handled:
            self._advance(state, turn)
            return
        prefer = [s for s in turn.entities.steps if s != "app"] or turn.entities.steps
        if state.pending == "resolution" and state.issue and not turn.entities.steps:
            self._on_deny(state, turn)
            return
        state.issue = {"query": turn.text, "prefer": prefer, "tried": []}
        self._troubleshoot(state, turn)

    def _on_affirm(self, state, turn):
        if state.pending == "resolution" and state.issue and state.issue.get("related_step") == "network":
            state.issue, state.slots["speed_mbps"] = None, None
            state.pending = "speed"
            turn.say("Great! Please run the speed test again so I can confirm. " + R.SPEED_QUESTION)
            turn.actions.append("issue_resolved")
            return
        if state.pending == "resolution" and state.issue:
            step = state.issue.get("related_step")
            msg = "Great, glad that fixed it!"
            if step and state.issue.get("mark_on_fix") and state.mark_done(step):
                msg += f" Marked '{self.checklist.get(step, state.slots['device_type']).title}' as done."
            turn.say(msg)
            turn.actions.append("issue_resolved")
            state.issue, state.pending = None, None
        self._advance(state, turn)

    def _on_deny(self, state, turn):
        if state.pending == "resolution" and state.issue:
            self._troubleshoot(state, turn)
            if state.pending is None:
                self._advance(state, turn)
            return
        if state.pending == "confirm_join":
            state.pending = None
            turn.say("No problem. Say 'join my visit' whenever you're ready.")
            return
        turn.say("Okay.")
        self._advance(state, turn)

    def _on_ask_progress(self, state, turn):
        device = state.slots["device_type"]
        turn.say(R.checklist_text(self.checklist, device, state.completed_steps))
        state.checklist_shown = True
        if not device:
            turn.say("Tell me your device so I can tailor the instructions.")
        missing = self.checklist.missing_required(device, state.completed_steps)
        if missing:
            turn.say(f"Next: {missing[0].title}. Say 'next step' for instructions.")
            state.last_suggested_step = missing[0].id
        else:
            turn.say("Everything required is done - say 'join my visit' when you're ready.")

    def _on_ask_next_step(self, state, turn):
        self._advance(state, turn)

    def _on_correction(self, state, turn):
        if not turn.slot_changed and not turn.parts:
            turn.say("What would you like to correct? You can change your visit code, device or browser, "
                     "e.g. 'my code is TH-7742' or 'I'm using an iPhone'.")
            return
        self._advance(state, turn)

    def _on_join_visit(self, state, turn):
        self._join(state, turn)

    def _on_help(self, state, turn):
        turn.say(R.HELP)
        # Asking for help mid-setup should not lose the question the user was answering.
        if state.pending:
            turn.say(self._reprompt(state))

    def _on_urgent_symptom(self, state, turn):
        turn.say(R.URGENT)
        turn.actions.append("urgent")
        if state.pending:
            turn.say(self._reprompt(state))

    def _on_out_of_scope(self, state, turn):
        turn.say(R.OUT_OF_SCOPE)
        turn.actions.append("out_of_scope")
        if state.pending:
            turn.say(self._reprompt(state))

    def _on_restart(self, state, turn):
        fresh = DialogueState(session_id=state.session_id, turn=state.turn)
        state.__dict__.update(fresh.__dict__)
        turn.parts.clear()
        turn.say("Okay, I've cleared everything and we're starting over.\n\n" + R.VISIT_CODE_QUESTION)
        state.pending = "visit_code"

    def _on_goodbye(self, state, turn):
        done, total = self.checklist.progress(state.slots["device_type"], state.completed_steps)
        turn.say(f"Goodbye! Your progress is saved ({done}/{total} required steps done). Come back any time before your visit.")

    def _on_thanks(self, state, turn):
        turn.say("You're welcome!")
        if state.pending:
            turn.say(self._reprompt(state))

    def _on_unknown(self, state, turn):
        if turn.slot_changed or turn.parts:
            self._advance(state, turn)
            return
        state.unknown_streak += 1
        if state.unknown_streak >= 2:
            turn.say("I'm still not sure what you mean. You can say: 'next step', 'what is left?', "
                     "'my camera is not working', 'join my visit', or 'help'.")
        else:
            turn.say("Sorry, I didn't understand that. " + self._reprompt(state))


def build_manager(settings: Settings | None = None, visits: VisitService | None = None) -> DialogueManager:
    settings = settings or get_settings()
    d = settings.data_dir
    return DialogueManager(
        classifier=HybridIntentClassifier.from_file(d / "intents.json", settings.intent_threshold),
        extractor=EntityExtractor(),
        retriever=GuideRetriever.from_file(d / "troubleshooting_guide.json"),
        checklist=SetupChecklist.from_file(d / "setup_steps.json"),
        visits=visits or VisitService.from_file(d / "visits.json", window_before_min=settings.join_window_before_min,
                                                window_after_min=settings.join_window_after_min),
        settings=settings,
    )
