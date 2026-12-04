from fastapi.testclient import TestClient
import app as app_module
from extract import Intake

FAKE = Intake(intent="complaint", urgency="high", customer_name="Darnell",
              phone="843-555-0199", email=None,
              summary="Charged twice", next_action="Refund the duplicate charge")

def make_client(monkeypatch, result=FAKE, error=None):
    monkeypatch.setattr(app_module, "API_KEY", "test-key")
    def fake_extract(text):
        if error:
            raise error
        return result
    monkeypatch.setattr(app_module, "extract", fake_extract)
    return TestClient(app_module.app)

def test_health(monkeypatch):
    assert make_client(monkeypatch).get("/health").json() == {"status": "ok"}

def test_extract_success(monkeypatch):
    r = make_client(monkeypatch).post("/extract", json={"text": "hi"}, headers={"x-api-key": "test-key"})
    assert r.status_code == 200
    assert r.json()["intent"] == "complaint"

def test_wrong_key_rejected(monkeypatch):
    r = make_client(monkeypatch).post("/extract", json={"text": "hi"}, headers={"x-api-key": "wrong"})
    assert r.status_code == 401

def test_empty_text_rejected(monkeypatch):
    r = make_client(monkeypatch).post("/extract", json={"text": ""}, headers={"x-api-key": "test-key"})
    assert r.status_code == 422

def test_bad_model_output_returns_502(monkeypatch):
    c = make_client(monkeypatch, error=ValueError("bad output"))
    r = c.post("/extract", json={"text": "hi"}, headers={"x-api-key": "test-key"})
    assert r.status_code == 502