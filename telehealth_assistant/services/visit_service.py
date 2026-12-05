"""Mock telehealth visit service (synthetic schedule, simulated join)."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable

CODE_FORMAT = re.compile(r"^TH-\d{4}$")


@dataclass
class VisitLookup:
    status: str  # invalid_format | not_found | cancelled | expired | too_early | joinable
    code: str
    visit: dict | None = None
    start: datetime | None = None
    opens_at: datetime | None = None

    @property
    def usable(self) -> bool:
        return self.status in {"joinable", "too_early"}


@dataclass
class JoinResult:
    success: bool
    status: str
    message: str
    waiting_room_url: str | None = None
    queue_position: int | None = None


class VisitService:
    def __init__(self, visits: list[dict], clock: Callable[[], datetime] | None = None,
                 anchor: datetime | None = None, window_before_min: int = 15, window_after_min: int = 30):
        self.clock = clock or datetime.now
        anchor = anchor or self.clock()
        self.window_before = timedelta(minutes=window_before_min)
        self.window_after = timedelta(minutes=window_after_min)
        self.visits = {}
        for v in visits:
            item = dict(v)
            item["start"] = (anchor + timedelta(minutes=v["start_offset_minutes"])).replace(second=0, microsecond=0)
            self.visits[v["code"].upper()] = item

    @classmethod
    def from_file(cls, path: str | Path, **kwargs) -> "VisitService":
        return cls(json.loads(Path(path).read_text(encoding="utf-8"))["visits"], **kwargs)

    @staticmethod
    def valid_format(code: str | None) -> bool:
        return bool(code and CODE_FORMAT.match(code))

    def lookup(self, code: str) -> VisitLookup:
        code = (code or "").upper()
        if not self.valid_format(code):
            return VisitLookup("invalid_format", code)
        visit = self.visits.get(code)
        if visit is None:
            return VisitLookup("not_found", code)
        start = visit["start"]
        opens = start - self.window_before
        summary = {k: visit[k] for k in ("code", "provider", "department", "status")}
        summary["start"] = start.strftime("%Y-%m-%d %H:%M")
        if visit["status"] == "cancelled":
            return VisitLookup("cancelled", code, summary, start, opens)
        now = self.clock()
        if now > start + self.window_after:
            return VisitLookup("expired", code, summary, start, opens)
        if now < opens:
            return VisitLookup("too_early", code, summary, start, opens)
        return VisitLookup("joinable", code, summary, start, opens)

    def join(self, code: str, session_id: str) -> JoinResult:
        lk = self.lookup(code)
        if lk.status == "joinable":
            token = hashlib.sha256(f"{code}:{session_id}".encode()).hexdigest()[:12]
            minutes_to_start = max(0, int((lk.start - self.clock()).total_seconds() // 60))
            return JoinResult(True, "waiting_room",
                              f"You are in the (simulated) waiting room for your {lk.visit['department']} visit with "
                              f"{lk.visit['provider']}, starting at {lk.start:%H:%M} (in about {minutes_to_start} min).",
                              f"https://telehealth.example.invalid/visit/{code}?t={token}", 1)
        if lk.status == "too_early":
            return JoinResult(False, "too_early", f"The visit room opens at {lk.opens_at:%H:%M} "
                                                  f"({int(self.window_before.total_seconds() // 60)} min before the {lk.start:%H:%M} start).")
        messages = {
            "cancelled": "This visit was cancelled. Please contact the clinic to rebook.",
            "expired": "The join window for this visit has closed. Please contact the clinic to rebook.",
            "not_found": "I could not find a visit with that code.",
            "invalid_format": "That visit code is not in the expected format (TH-1234).",
        }
        return JoinResult(False, lk.status, messages[lk.status])
