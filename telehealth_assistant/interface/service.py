"""Application service shared by the API and CLI: loads/saves state and logs turns."""
from __future__ import annotations

import logging
import uuid

from ..dialogue import DialogueManager, DialogueState, TurnResult, build_manager
from ..storage import SessionStore

log = logging.getLogger("telehealth")


class AssistantService:
    def __init__(self, manager: DialogueManager | None = None, store: SessionStore | None = None):
        self.manager = manager or build_manager()
        self.store = store or SessionStore(self.manager.settings.db_path)

    def start_session(self) -> tuple[str, str]:
        session_id = uuid.uuid4().hex[:12]
        state = self.manager.new_state(session_id)
        welcome = self.manager.welcome()
        state.pending = "visit_code"
        state.remember("assistant", welcome)
        self.store.save(session_id, state.to_dict())
        self.store.log_turn(session_id, "assistant", welcome)
        return session_id, welcome

    def get_state(self, session_id: str) -> DialogueState | None:
        data = self.store.load(session_id)
        return DialogueState.from_dict(data) if data else None

    def chat(self, session_id: str, message: str) -> tuple[TurnResult, DialogueState]:
        state = self.get_state(session_id)
        if state is None:
            raise KeyError(session_id)
        result = self.manager.handle(state, message)
        self.store.save(session_id, state.to_dict())
        self.store.log_turn(session_id, "user", message, result.intent, result.confidence)
        self.store.log_turn(session_id, "assistant", result.reply)
        log.info("session=%s turn=%d intent=%s conf=%.2f actions=%s", session_id, state.turn, result.intent,
                 result.confidence, result.actions)
        return result, state
