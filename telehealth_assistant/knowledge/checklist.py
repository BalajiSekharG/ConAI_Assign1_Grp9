"""Device-aware setup checklist built from data/setup_steps.json."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Step:
    id: str
    title: str
    required: bool
    device_specific: bool
    instructions: str
    auto: bool = False


class SetupChecklist:
    def __init__(self, data: dict):
        self.app_name = data.get("app_name", "Telehealth app")
        self.device_labels = {k: v["label"] for k, v in data["device_types"].items()}
        self._raw_steps = data["steps"]
        self.step_ids = [s["id"] for s in self._raw_steps]

    @classmethod
    def from_file(cls, path: str | Path) -> "SetupChecklist":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    @property
    def device_types(self) -> list[str]:
        return list(self.device_labels)

    @property
    def device_specific_ids(self) -> set[str]:
        return {s["id"] for s in self._raw_steps if s.get("device_specific")}

    def steps_for(self, device: str | None) -> list[Step]:
        steps = []
        for s in self._raw_steps:
            instr = s["instructions"].get(device or "", s["instructions"].get("default"))
            if instr is None:
                instr = s["instructions"].get("desktop", "")
            steps.append(Step(s["id"], s["title"], s["required"], s.get("device_specific", False), instr, s.get("auto", False)))
        return steps

    def get(self, step_id: str, device: str | None) -> Step | None:
        return next((s for s in self.steps_for(device) if s.id == step_id), None)

    def next_step(self, device: str | None, completed: list[str]) -> Step | None:
        pending = [s for s in self.steps_for(device) if s.id not in completed]
        required = [s for s in pending if s.required]
        return (required or pending or [None])[0]

    def missing_required(self, device: str | None, completed: list[str]) -> list[Step]:
        return [s for s in self.steps_for(device) if s.required and s.id not in completed]

    def progress(self, device: str | None, completed: list[str]) -> tuple[int, int]:
        required = [s for s in self.steps_for(device) if s.required]
        return sum(1 for s in required if s.id in completed), len(required)
