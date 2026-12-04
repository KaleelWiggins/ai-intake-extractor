from types import SimpleNamespace
import pytest
import extract as ex

GOOD = {
    "intent": "booking", "urgency": "medium", "customer_name": "Marcus",
    "phone": "803-555-0142", "email": None,
    "summary": "Truck detail before Saturday", "next_action": "Call to schedule",
}

def fake_response(data):
    return SimpleNamespace(content=[SimpleNamespace(type="tool_use", input=data)])

def test_valid_output(monkeypatch):
    monkeypatch.setattr(ex.client.messages, "create", lambda **kw: fake_response(GOOD))
    result = ex.extract("any text")
    assert result.intent == "booking"
    assert result.email is None

def test_retries_once_on_bad_output(monkeypatch):
    calls = []
    def fake(**kw):
        calls.append(1)
        return fake_response({"intent": "nonsense"} if len(calls) == 1 else GOOD)
    monkeypatch.setattr(ex.client.messages, "create", fake)
    assert ex.extract("any text").intent == "booking"
    assert len(calls) == 2

def test_gives_up_after_retries(monkeypatch):
    monkeypatch.setattr(ex.client.messages, "create", lambda **kw: fake_response({"intent": "nonsense"}))
    with pytest.raises(ValueError):
        ex.extract("any text")