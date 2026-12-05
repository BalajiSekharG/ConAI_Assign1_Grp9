import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from telehealth_assistant.evaluation.scenarios import FIXED_NOW, make_manager  # noqa: E402


@pytest.fixture
def manager():
    return make_manager()


@pytest.fixture
def chat(manager):
    state = manager.new_state("test")
    state.pending = "visit_code"

    def say(text):
        return manager.handle(state, text)

    say.state = state
    return say


@pytest.fixture
def fixed_now():
    return FIXED_NOW
