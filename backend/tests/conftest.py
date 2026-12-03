import json
import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from services import ai_service


@pytest.fixture(autouse=True)
def demo_mode(monkeypatch):
    """Every test starts in demo mode with no network, whatever is in backend/.env."""
    monkeypatch.setenv("GEMINI_API_KEY", "")
    ai_service.clear_cache()


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def live(monkeypatch):
    """Pretend an API key exists and let each test supply the model's raw reply."""
    def set_reply(text=None, error=None):
        monkeypatch.setenv("GEMINI_API_KEY", "test-key")
        def fake(prompt, system_prompt=ai_service.SYSTEM_INSTRUCTION, json_mode=False):
            fake.last_prompt = prompt
            return (False, error, False) if error else (True, text, False)
        monkeypatch.setattr(ai_service, "call_gemini_api", fake)
        return fake
    return set_reply


class FakeResponse:
    def __init__(self, status, body=None):
        self.status_code = status
        self._body = body or {}
        self.text = json.dumps(self._body)

    def json(self):
        return self._body


def gemini_ok(text="hello"):
    return FakeResponse(200, {"candidates": [{"content": {"parts": [{"text": text}]}, "finishReason": "STOP"}]})


