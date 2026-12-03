import json
import os
import sys

import pytest

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from conftest import FakeResponse, gemini_ok
from services import ai_service


# ---------- basic endpoints (demo mode) ----------

def test_health_check(client):
    data = client.get("/api/health").get_json()
    assert data["status"] == "healthy"
    assert data["ai_mode"] == "demo"


def test_chat_empty_message(client):
    response = client.post("/api/chat", json={"message": "   "})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_chat_valid_message(client):
    data = client.post("/api/chat", json={"message": "Explain recursion"}).get_json()
    assert data["is_demo"] is True
    assert "Recursion" in data["reply"]


def test_explain_concept(client):
    data = client.post("/api/explain", json={"topic": "Binary Search Trees", "level": "beginner"}).get_json()
    assert isinstance(data["step_by_step"], list)
    for key in ("definition", "practical_example", "recap"):
        assert key in data


def test_summarize_validation(client):
    response = client.post("/api/summarize", json={"notes": "Too short"})
    assert response.status_code == 400


def test_summarize_valid_notes(client):
    notes = ("Operating systems manage computer hardware and software resources. "
             "The kernel is the core component that controls memory, processes, and peripheral devices.")
    data = client.post("/api/summarize", json={"notes": notes}).get_json()
    for key in ("concise_summary", "important_points", "key_terms", "quick_revision_list"):
        assert key in data


def test_quiz_generation(client):
    data = client.post("/api/quiz", json={"topic": "Computer Networks", "count": 3}).get_json()
    q1 = data["questions"][0]
    assert len(q1["options"]) == 4
    assert 0 <= q1["correct_index"] <= 3


def test_flashcards_generation(client):
    data = client.post("/api/flashcards", json={"topic_or_notes": "Object Oriented Programming", "count": 3}).get_json()
    assert "front" in data["cards"][0] and "back" in data["cards"][0]


def test_not_found_endpoint(client):
    assert client.get("/api/unknown_route").status_code == 404


def test_config_api_key_empty(client):
    response = client.post("/api/config/key", json={"api_key": ""})
    assert response.status_code == 400


# ---------- input handling ----------

def test_non_string_topic_rejected(client):
    assert client.post("/api/explain", json={"topic": 123}).status_code == 400
    assert client.post("/api/quiz", json={"topic": ["a"]}).status_code == 400


def test_demo_chat_does_not_match_os_inside_words(client):
    """'most' and 'cost' contain 'os' but must not trigger the operating-systems answer."""
    data = client.post("/api/chat", json={"message": "What is the most common cost?"}).get_json()
    assert "Deadlock" not in data["reply"]
    data = client.post("/api/chat", json={"message": "what is a deadlock"}).get_json()
    assert "Deadlock" in data["reply"]


def test_chat_history_is_sanitised_and_limited(client, live):
    fake = live(text="ok")
    history = ["not a dict", None, 5] + [{"sender": "user", "text": f"msg{i}"} for i in range(30)]
    response = client.post("/api/chat", json={"message": "hi", "history": history})
    assert response.status_code == 200
    assert "msg29" in fake.last_prompt and "msg20" in fake.last_prompt
    assert "msg19" not in fake.last_prompt  # only the last 10 messages are sent


# ---------- live-mode output checking ----------

def test_live_quiz_valid(client, live):
    q = {"question": "Q?", "options": ["a", "b", "c", "d"], "correct_index": 2, "explanation": "because"}
    live(text=json.dumps({"questions": [q]}))
    data = client.post("/api/quiz", json={"topic": "x"}).get_json()
    assert data["is_demo"] is False
    assert data["questions"][0]["correct_index"] == 2


def test_live_quiz_drops_invalid_items(client, live):
    good = {"question": "Q?", "options": ["a", "b", "c", "d"], "correct_index": 1, "explanation": "e"}
    bad_index = {"question": "Q?", "options": ["a", "b", "c", "d"], "correct_index": 7, "explanation": "e"}
    bad_options = {"question": "Q?", "options": ["a", "b"], "correct_index": 0, "explanation": "e"}
    live(text=json.dumps({"questions": [bad_index, good, bad_options]}))
    data = client.post("/api/quiz", json={"topic": "x"}).get_json()
    assert len(data["questions"]) == 1 and data["questions"][0]["correct_index"] == 1


def test_live_quiz_all_invalid_returns_502(client, live):
    live(text=json.dumps({"questions": [{"question": "Q?", "options": ["a"], "correct_index": 9}]}))
    response = client.post("/api/quiz", json={"topic": "x"})
    assert response.status_code == 502
    assert "error" in response.get_json()


def test_live_bad_json_returns_502_not_demo_data(client, live):
    live(text="this is not json")
    response = client.post("/api/flashcards", json={"topic_or_notes": "x"})
    assert response.status_code == 502
    assert "is_demo" not in response.get_json()


def test_live_json_in_code_fence_is_accepted(client, live):
    payload = {"cards": [{"front": "f", "back": "b"}]}
    live(text="```json\n" + json.dumps(payload) + "\n```")
    data = client.post("/api/flashcards", json={"topic_or_notes": "x"}).get_json()
    assert data["cards"][0]["front"] == "f"


def test_live_api_error_returns_502(client, live):
    live(error="Gemini API rate limit exceeded.")
    response = client.post("/api/chat", json={"message": "hi"})
    assert response.status_code == 502
    assert "rate limit" in response.get_json()["error"]


# ---------- Gemini request behaviour ----------

def test_key_sent_in_header_not_url(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secret-key")
    seen = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        seen.update(url=url, headers=headers)
        return gemini_ok()
    monkeypatch.setattr(ai_service.requests, "post", fake_post)
    ok, text, _ = ai_service.call_gemini_api("hi")
    assert ok and text == "hello"
    assert "secret-key" not in seen["url"]
    assert seen["headers"]["x-goog-api-key"] == "secret-key"


def test_falls_back_to_next_model_on_429(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setenv("GEMINI_MODEL", "model-a")
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append(url)
        return FakeResponse(429) if len(calls) == 1 else gemini_ok("second model")
    monkeypatch.setattr(ai_service.requests, "post", fake_post)
    ok, text, _ = ai_service.call_gemini_api("hi")
    assert ok and text == "second model"
    assert "model-a" in calls[0] and "model-a" not in calls[1]


def test_no_fallback_on_403(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    calls = []

    def fake_post(url, headers=None, json=None, timeout=None):
        calls.append(url)
        return FakeResponse(403)
    monkeypatch.setattr(ai_service.requests, "post", fake_post)
    ok, msg, is_demo = ai_service.call_gemini_api("hi")
    assert not ok and not is_demo and len(calls) == 1


def test_truncated_reply_is_reported(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    cut = FakeResponse(200, {"candidates": [{"content": {"parts": [{"text": "{\"que"}]}, "finishReason": "MAX_TOKENS"}]})
    monkeypatch.setattr(ai_service.requests, "post", lambda *a, **k: cut)
    ok, msg, _ = ai_service.call_gemini_api("hi")
    assert not ok and "cut off" in msg
