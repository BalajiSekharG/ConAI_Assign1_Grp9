"""Tests for checklist logic and BM25 guide retrieval (Member 3)."""
import pytest

from telehealth_assistant.config import DATA_DIR
from telehealth_assistant.knowledge import GuideRetriever, SetupChecklist


@pytest.fixture(scope="module")
def retriever():
    return GuideRetriever.from_file(DATA_DIR / "troubleshooting_guide.json")


@pytest.fixture(scope="module")
def checklist():
    return SetupChecklist.from_file(DATA_DIR / "setup_steps.json")


@pytest.mark.parametrize("query,device,expected", [
    ("my camera is not working", "ios", "TG-02"),
    ("my camera is not working", "desktop", "TG-01"),
    ("video keeps freezing and lagging", "android", "TG-09"),
    ("the app will not install", "android", "TG-11"),
    ("I am stuck in the waiting room", None, "TG-13"),
    ("there is an echo", "desktop", "TG-08"),
])
def test_top1_retrieval(retriever, query, device, expected):
    assert retriever.search(query, device)[0].entry.id == expected


def test_device_filter_excludes_other_platforms(retriever):
    ids = {h.entry.id for h in retriever.search("camera not working", "ios", top_k=10)}
    assert "TG-01" not in ids and "TG-03" not in ids


def test_step_boost_prefers_microphone(retriever):
    hits = retriever.search("the provider cannot hear me", "desktop", prefer_steps=["microphone"])
    assert hits[0].entry.id == "TG-04"


def test_no_hit_for_unrelated_query(retriever):
    assert retriever.search("qwerty zxcv") == []


def test_checklist_device_instructions_and_progress(checklist):
    assert "App Store" in checklist.get("app", "ios").instructions
    assert "Chrome" in checklist.get("app", "desktop").instructions
    assert checklist.progress("ios", ["visit_code", "network"]) == (2, 7)
    assert checklist.next_step("ios", ["visit_code"]).id == "network"
    assert checklist.next_step("ios", [s for s in checklist.step_ids if s != "location"]).id == "location"
