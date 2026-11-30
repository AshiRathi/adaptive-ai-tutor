import pytest
pytest.importorskip("fastapi")
from fastapi.testclient import TestClient
from tutor.api import create_app
from tutor.store import SessionStore


def test_session_flow(tmp_path):
    client = TestClient(create_app(SessionStore(tmp_path / "test.db")))
    key = client.post("/sessions").json()["session_id"]
    response = client.post(f"/sessions/{key}/attempts",
                           json={"exercise": "first-repeat", "correct": True, "assisted": False})
    assert response.status_code == 200
    assert response.json()["state"]["mastery"] > .2
    assert response.json()["assessment"] == "self_reported"
    assert client.get(f"/sessions/{key}/guidance/first-repeat").status_code == 200


def test_unknown_session(tmp_path):
    client = TestClient(create_app(SessionStore(tmp_path / "test.db")))
    assert client.get("/sessions/missing/guidance/balanced").status_code == 404
