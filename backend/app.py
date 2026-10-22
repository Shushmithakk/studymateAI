import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from services.ai_service import (
    explain_concept,
    summarize_notes,
    generate_quiz,
    generate_flashcards,
    chat_response,
    get_api_key,
    verify_and_save_api_key
)

app = Flask(__name__)

# Allow requests from frontend development server (Vite uses port 5173)
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}})

# ==========================================
# HEALTH CHECK ENDPOINT
# ==========================================
@app.route("/api/health", methods=["GET"])
def health_check():
    """Returns server status and whether Gemini API key is configured."""
    has_key = bool(get_api_key() and get_api_key() != "your_gemini_api_key_here")
    return jsonify({
        "status": "healthy",
        "service": "StudyMate AI Backend",
        "ai_mode": "live" if has_key else "demo",
        "message": "AI Live mode active" if has_key else "Running in offline demo mode (no API key configured)"
    }), 200

# ==========================================
# CONFIG API KEY ENDPOINT
# ==========================================
@app.route("/api/config/key", methods=["POST"])
def config_api_key():
    """
    Validates and saves a Gemini API key dynamically without manual file editing.
    Expected JSON: { "api_key": str }
    """
    data = request.get_json(silent=True) or {}
    key = data.get("api_key", "").strip()
    if not key:
        return jsonify({"error": "API key cannot be empty."}), 400

    success, msg = verify_and_save_api_key(key)
    if success:
        return jsonify({
            "success": True,
            "message": msg,
            "ai_mode": "live"
        }), 200
    else:
        return jsonify({"error": msg}), 400

# ==========================================
# INTERACTIVE CHAT ENDPOINT
# ==========================================
@app.route("/api/chat", methods=["POST"])
def chat_endpoint():
    """
    Handles user chat inquiries.
    Expected JSON body: { "message": str, "history": list (optional) }
    """
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body provided."}), 400

    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(message) > 3000:
        return jsonify({"error": "Message is too long (max 3000 characters)."}), 400

    history = data.get("history", [])
    if not isinstance(history, list):
        history = []

    try:
        result = chat_response(message, history)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Failed to generate chat response: {str(e)}"}), 500

# ==========================================
# EXPLAIN CONCEPT ENDPOINT
# ==========================================
@app.route("/api/explain", methods=["POST"])
def explain_endpoint():
    """
    Explains an academic concept at beginner, intermediate, or advanced level.
    Expected JSON body: { "topic": str, "level": "beginner"|"intermediate"|"advanced" }
    """
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body provided."}), 400

    topic = data.get("topic", "").strip()
    if not topic:
        return jsonify({"error": "Topic cannot be empty."}), 400
    if len(topic) > 300:
        return jsonify({"error": "Topic is too long (max 300 characters)."}), 400

    level = data.get("level", "beginner").strip().lower()
    if level not in ["beginner", "intermediate", "advanced"]:
        level = "beginner"

    try:
        result = explain_concept(topic, level)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Failed to explain concept: {str(e)}"}), 500

# ==========================================
# SUMMARIZE STUDY NOTES ENDPOINT
# ==========================================
@app.route("/api/summarize", methods=["POST"])
def summarize_endpoint():
    """
    Summarizes student notes into key points, terms, and revision checklist.
    Expected JSON body: { "notes": str }
    """
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body provided."}), 400

    notes = data.get("notes", "").strip()
    if not notes:
        return jsonify({"error": "Study notes cannot be empty."}), 400
    if len(notes) < 20:
        return jsonify({"error": "Please provide more substantial notes to summarize (at least 20 characters)."}), 400
    if len(notes) > 10000:
        return jsonify({"error": "Notes are too long (max 10,000 characters). Please summarize in smaller chunks."}), 400

    try:
        result = summarize_notes(notes)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Failed to summarize notes: {str(e)}"}), 500

# ==========================================
# GENERATE QUIZ ENDPOINT
# ==========================================
@app.route("/api/quiz", methods=["POST"])
def quiz_endpoint():
    """
    Generates multiple-choice practice quiz questions.
    Expected JSON body: { "topic": str, "count": int (optional) }
    """
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body provided."}), 400

    topic = data.get("topic", "").strip()
    if not topic:
        return jsonify({"error": "Quiz topic cannot be empty."}), 400
    if len(topic) > 300:
        return jsonify({"error": "Quiz topic is too long (max 300 characters)."}), 400

    count = data.get("count", 4)
    try:
        count = int(count)
        if count < 1 or count > 10:
            count = 4
    except (ValueError, TypeError):
        count = 4

    try:
        result = generate_quiz(topic, count)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Failed to generate quiz: {str(e)}"}), 500

# ==========================================
# GENERATE FLASHCARDS ENDPOINT
# ==========================================
@app.route("/api/flashcards", methods=["POST"])
def flashcards_endpoint():
    """
    Generates question/answer flashcards from a topic or study notes.
    Expected JSON body: { "topic_or_notes": str, "count": int (optional) }
    """
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body provided."}), 400

    topic_or_notes = data.get("topic_or_notes", "").strip()
    if not topic_or_notes:
        return jsonify({"error": "Topic or notes cannot be empty."}), 400
    if len(topic_or_notes) > 5000:
        return jsonify({"error": "Input is too long (max 5,000 characters)."}), 400

    count = data.get("count", 5)
    try:
        count = int(count)
        if count < 1 or count > 10:
            count = 5
    except (ValueError, TypeError):
        count = 5

    try:
        result = generate_flashcards(topic_or_notes, count)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"Failed to generate flashcards: {str(e)}"}), 500

# ==========================================
# GLOBAL ERROR HANDLERS
# ==========================================
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found."}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "An internal server error occurred."}), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Starting StudyMate AI Flask server on port {port}...")
    app.run(host="127.0.0.1", port=port, debug=True)
