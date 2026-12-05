"""Dialogue state (the assistant's memory across turns). Serialisable to JSON for persistence."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

HISTORY_LIMIT = 20


def _empty_slots() -> dict:
    return {"visit_code": None, "device_type": None, "browser": None, "browser_version": None,
            "os_version": None, "speed_mbps": None}


@dataclass
class DialogueState:
    session_id: str
    turn: int = 0
    slots: dict = field(default_factory=_empty_slots)
    visit: dict | None = None
    completed_steps: list[str] = field(default_factory=list)
    pending: str | None = None          # visit_code | device_type | speed | resolution | confirm_join
    last_suggested_step: str | None = None
    checklist_shown: bool = False
    issue: dict | None = None           # {"query", "prefer", "tried": [guide ids]}
    corrections: list[dict] = field(default_factory=list)
    escalations: list[dict] = field(default_factory=list)
    invalid_code_attempts: int = 0
    unknown_streak: int = 0
    outcome: dict | None = None
    history: list[dict] = field(default_factory=list)

    def remember(self, role: str, text: str, intent: str | None = None) -> None:
        self.history.append({"role": role, "text": text, "intent": intent})
        del self.history[:-HISTORY_LIMIT]

    def mark_done(self, step_id: str) -> bool:
        if step_id in self.completed_steps:
            return False
        self.completed_steps.append(step_id)
        return True

    def unmark(self, step_id: str) -> bool:
        if step_id in self.completed_steps:
            self.completed_steps.remove(step_id)
            return True
        return False

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "DialogueState":
        known = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        state = cls(**known)
        state.slots = {**_empty_slots(), **(state.slots or {})}
        return state
