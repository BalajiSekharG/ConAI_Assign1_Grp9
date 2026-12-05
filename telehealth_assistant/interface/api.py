"""FastAPI REST API and static web chat UI.

Run:  uvicorn telehealth_assistant.interface.api:app --reload
"""
from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .. import __version__
from .service import AssistantService

STATIC_DIR = Path(__file__).parent / "static"
log = logging.getLogger("telehealth")


class ChatRequest(BaseModel):
    session_id: str | None = Field(None, description="Existing session id; omit to start a new session")
    message: str = Field(..., max_length=2000, description="User utterance")


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    intent: str
    confidence: float
    entities: dict
    actions: list[str]
    state: dict


def create_app(service: AssistantService | None = None) -> FastAPI:
    app = FastAPI(title="Telehealth Setup Assistant", version=__version__,
                  description="Task-oriented conversational assistant that helps patients set up and join a simulated telehealth visit.")
    app.state.service = service or AssistantService()
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    def svc() -> AssistantService:
        return app.state.service

    @app.exception_handler(Exception)
    async def unhandled(request: Request, exc: Exception):  # pragma: no cover - defensive
        log.exception("Unhandled error on %s", request.url.path)
        return JSONResponse(status_code=500, content={"detail": "Internal error. Please try again."})

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/health")
    def health():
        return {"status": "ok", "version": __version__}

    @app.post("/sessions")
    def create_session():
        session_id, welcome = svc().start_session()
        state = svc().get_state(session_id)
        return {"session_id": session_id, "reply": welcome, "state": svc().manager.summary(state)}

    @app.post("/chat", response_model=ChatResponse)
    def chat(req: ChatRequest):
        session_id = req.session_id
        if session_id is None:
            session_id, _ = svc().start_session()
        try:
            result, state = svc().chat(session_id, req.message)
        except KeyError:
            raise HTTPException(status_code=404, detail=f"Unknown session '{session_id}'. Create one with POST /sessions.")
        return ChatResponse(session_id=session_id, reply=result.reply, intent=result.intent,
                            confidence=result.confidence, entities=result.entities, actions=result.actions,
                            state=svc().manager.summary(state))

    @app.get("/sessions/{session_id}")
    def get_session(session_id: str):
        state = svc().get_state(session_id)
        if state is None:
            raise HTTPException(status_code=404, detail="Unknown session")
        return svc().manager.summary(state)

    @app.get("/sessions/{session_id}/transcript")
    def transcript(session_id: str):
        if svc().get_state(session_id) is None:
            raise HTTPException(status_code=404, detail="Unknown session")
        return {"session_id": session_id, "turns": svc().store.transcript(session_id)}

    @app.delete("/sessions/{session_id}")
    def delete_session(session_id: str):
        if not svc().store.delete(session_id):
            raise HTTPException(status_code=404, detail="Unknown session")
        return {"deleted": session_id}

    return app


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
app = create_app()
