"""Unit tests for preprocessing, intent classification and entity extraction (Member 1)."""
import pytest

from telehealth_assistant.config import DATA_DIR
from telehealth_assistant.nlu import EntityExtractor, HybridIntentClassifier, preprocess


@pytest.fixture(scope="module")
def clf():
    return HybridIntentClassifier.from_file(DATA_DIR / "intents.json")


def test_preprocess_normalises_and_flags_truncation():
    p = preprocess("  My CAM isn\u2019t   working!!  ", max_chars=500)
    assert p.normalized == "my cam is not working!!"
    assert "camera" in p.content_tokens
    long = preprocess("a" * 600, max_chars=500)
    assert long.truncated and len(long.normalized) == 500
    assert preprocess("   ").is_empty


@pytest.mark.parametrize("text,intent", [
    ("hello", "greet"),
    ("help me get ready for my online appointment", "start_setup"),
    ("my microphone does not work", "report_problem"),
    ("I have installed the app", "report_step_done"),
    ("what do I still need to do", "ask_progress"),
    ("what should I do next", "ask_next_step"),
    ("actually I am using an iPad", "correction"),
    ("connect me to the doctor", "join_visit"),
    ("can you diagnose my rash", "out_of_scope"),
    ("yes", "affirm"),
    ("nope", "deny"),
    ("start over", "restart"),
])
def test_intents(clf, text, intent):
    assert clf.predict(text).intent == intent


def test_unknown_for_gibberish(clf):
    assert clf.predict("qwzx plmk").intent == "unknown"


@pytest.fixture(scope="module")
def ext():
    return EntityExtractor()


def test_visit_code_variants(ext):
    assert ext.extract("my code is th 4821").visit_code == "TH-4821"
    assert ext.extract("TH-4821").visit_code == "TH-4821"
    assert ext.extract("4821").visit_code is None
    assert ext.extract("4821", expected_slot="visit_code").visit_code == "TH-4821"
    assert ext.extract("TH-48").invalid_visit_code == "TH-48"


def test_device_with_negation(ext):
    e = ext.extract("I'm on an iPhone, not Android")
    assert e.device_type == "ios" and e.negated_device_types == ["android"]
    assert ext.extract("using chrome").device_type == "desktop"


def test_speed_versions_and_steps(ext):
    e = ext.extract("speed test shows 0.8 Mbps")
    assert e.speed_mbps == 0.8 and "network" in e.steps
    assert ext.extract("chrome 95").browser_version == 95
    assert ext.extract("I have ios 14").os_version == 14
    assert set(ext.extract("I allowed the camera and the mic").steps) == {"camera", "microphone"}
