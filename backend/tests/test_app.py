import pytest
import sys
import os

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Test health check returns status healthy."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
    assert "service" in data
    assert "ai_mode" in data

def test_chat_empty_message(client):
    """Test that chat endpoint rejects empty message."""
    response = client.post("/api/chat", json={"message": "   "})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data

def test_chat_valid_message(client):
    """Test chat returns a valid reply."""
    response = client.post("/api/chat", json={"message": "Explain recursion"})
    assert response.status_code == 200
    data = response.get_json()
    assert "reply" in data
    assert len(data["reply"]) > 0

def test_explain_concept(client):
    """Test explain concept endpoint returns all required sections."""
    response = client.post("/api/explain", json={
        "topic": "Binary Search Trees",
        "level": "beginner"
    })
    assert response.status_code == 200
    data = response.get_json()
    assert "definition" in data
    assert "step_by_step" in data
    assert isinstance(data["step_by_step"], list)
    assert "practical_example" in data
    assert "recap" in data

def test_summarize_validation(client):
    """Test that summarize rejects too-short inputs."""
    response = client.post("/api/summarize", json={"notes": "Too short"})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data

def test_summarize_valid_notes(client):
    """Test summarize with valid study notes."""
    notes = (
        "Operating systems manage computer hardware and software resources. "
        "The kernel is the core component that controls memory, processes, "
        "and peripheral devices. Virtual memory maps virtual addresses used by an application "
        "onto physical addresses in computer memory."
    )
    response = client.post("/api/summarize", json={"notes": notes})
    assert response.status_code == 200
    data = response.get_json()
    assert "concise_summary" in data
    assert "important_points" in data
    assert "key_terms" in data
    assert "quick_revision_list" in data

def test_quiz_generation(client):
    """Test quiz endpoint returns MCQs with 4 options and valid correct_index."""
    response = client.post("/api/quiz", json={"topic": "Computer Networks", "count": 3})
    assert response.status_code == 200
    data = response.get_json()
    assert "questions" in data
    questions = data["questions"]
    assert len(questions) > 0
    q1 = questions[0]
    assert "question" in q1
    assert "options" in q1
    assert len(q1["options"]) == 4
    assert 0 <= q1["correct_index"] <= 3
    assert "explanation" in q1

def test_flashcards_generation(client):
    """Test flashcards endpoint returns front and back cards."""
    response = client.post("/api/flashcards", json={"topic_or_notes": "Object Oriented Programming", "count": 3})
    assert response.status_code == 200
    data = response.get_json()
    assert "cards" in data
    cards = data["cards"]
    assert len(cards) > 0
    c1 = cards[0]
    assert "front" in c1
    assert "back" in c1

def test_not_found_endpoint(client):
    """Test 404 for unknown endpoints."""
    response = client.get("/api/unknown_route")
    assert response.status_code == 404

def test_config_api_key_empty(client):
    """Test that config key endpoint rejects empty key."""
    response = client.post("/api/config/key", json={"api_key": ""})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data
