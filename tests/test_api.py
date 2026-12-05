"""API tests using FastAPI's TestClient (Member 4)."""
import pytest
from fastapi.testclient import TestClient

from telehealth_assistant.interface.api import create_app
from telehealth_assistant.interface.service import AssistantService
from telehealth_assistant.storage import SessionStore


@pytest.fixture
def client(manager):
    return TestClient(create_app(AssistantService(manager, SessionStore(":memory:"))))


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_full_flow_via_api(client):
    sid = client.post("/sessions").json()["session_id"]
    for msg in ["TH-4821, laptop, using Chrome", "15 mbps", "audio and video test worked", "consent accepted"]:
        r = client.post("/chat", json={"session_id": sid, "message": msg})
        assert r.status_code == 200
    r = client.post("/chat", json={"session_id": sid, "message": "yes"}).json()
    assert r["state"]["outcome"]["status"] == "waiting_room"
    assert r["state"]["progress"] == {"done": 7, "total": 7}
    turns = client.get(f"/sessions/{sid}/transcript").json()["turns"]
    assert len(turns) == 11


def test_unknown_session_404(client):
    r = client.post("/chat", json={"session_id": "nope", "message": "hi"})
    assert r.status_code == 404


def test_message_too_long_422(client):
    r = client.post("/chat", json={"message": "x" * 2001})
    assert r.status_code == 422


def test_chat_without_session_creates_one(client):
    r = client.post("/chat", json={"message": "TH-4821"})
    assert r.status_code == 200 and r.json()["state"]["visit"]["code"] == "TH-4821"


def test_web_ui_served(client):
    assert "Telehealth Setup Assistant" in client.get("/").text
