"""Tests for the mock visit service, pre-flight checks and SQLite store (Member 4)."""
from datetime import timedelta

import pytest

from telehealth_assistant.config import DATA_DIR
from telehealth_assistant.services import VisitService, run_preflight
from telehealth_assistant.storage import SessionStore


@pytest.fixture
def visits(fixed_now):
    return VisitService.from_file(DATA_DIR / "visits.json", clock=lambda: fixed_now, anchor=fixed_now)


@pytest.mark.parametrize("code,status", [
    ("TH-4821", "joinable"), ("TH-5530", "too_early"), ("TH-3307", "expired"),
    ("TH-6194", "cancelled"), ("TH-0000", "not_found"), ("TH48", "invalid_format"),
])
def test_lookup_status(visits, code, status):
    assert visits.lookup(code).status == status


def test_join_window_moves_with_clock(fixed_now):
    later = fixed_now + timedelta(minutes=230)
    svc = VisitService.from_file(DATA_DIR / "visits.json", clock=lambda: later, anchor=fixed_now)
    assert svc.lookup("TH-5530").status == "joinable"


def test_dynamic_schedule_stays_joinable_over_time(fixed_now):
    current = [fixed_now]
    svc = VisitService.from_file(DATA_DIR / "visits.json", clock=lambda: current[0])
    assert svc.lookup("TH-4821").status == "joinable"
    current[0] = fixed_now + timedelta(days=2)
    assert svc.lookup("TH-4821").status == "joinable"
    assert svc.lookup("TH-3307").status == "expired"


def test_join_returns_waiting_room(visits):
    res = visits.join("TH-4821", "s1")
    assert res.success and res.status == "waiting_room" and "TH-4821" in res.waiting_room_url
    assert not visits.join("TH-6194", "s1").success


def test_preflight_rules():
    ok = run_preflight("desktop", "chrome", 120, None, 10.0, ["camera", "microphone"])
    assert all(c.passed for c in ok)
    bad = {c.name: c.passed for c in run_preflight("ios", None, None, 14, 0.5, [])}
    assert bad == {"network": False, "compatibility": False, "camera": False, "microphone": False}


def test_session_store_roundtrip():
    store = SessionStore(":memory:")
    store.save("abc", {"turn": 1})
    store.save("abc", {"turn": 2})
    store.log_turn("abc", "user", "hi", "greet", 1.0)
    assert store.load("abc") == {"turn": 2}
    assert store.transcript("abc")[0]["intent"] == "greet"
    assert store.delete("abc") and store.load("abc") is None
