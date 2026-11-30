import pytest
pytest.importorskip("fastapi")
from fastapi.testclient import TestClient
from tutor.api import create_app
from tutor.store import SessionStore


def test_assessment_updates_state(tmp_path):
    store = SessionStore(tmp_path / "test.db")
    client = TestClient(create_app(store))
    key = client.post("/sessions").json()["session_id"]
    cases = client.get("/exercises/first-repeat/cases").json()
    assert len(cases["inputs"]) == 4
    assert "expected" not in cases
    url = f"/sessions/{key}/assessment/first-repeat"
    assert client.post(url, json={"outputs": [1], "assisted": False}).status_code == 422
    assert not store.load(key).history
    response = client.post(url, json={"outputs": [1, 4, None, None], "assisted": False})
    assert response.status_code == 200
    assert response.json()["correct"]
    assert len(store.load(key).history) == 1
