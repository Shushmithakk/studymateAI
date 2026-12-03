import json
import os
import time
from flask import Flask, Response, g, request, jsonify, stream_with_context
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.exceptions import HTTPException

# Load environment variables from .env file
load_dotenv()

from services.ai_service import (
    explain_concept,
    summarize_notes,
    generate_quiz,
    generate_flashcards,
    chat_response,
    get_api_key,
    verify_and_save_api_key,
    AIServiceError,
    stream_chat,
)
from services import aptitude, coding, placement

app = Flask(__name__)


def get_str(data, key):
    """Returns data[key] stripped if it is a string, otherwise an empty string."""
    value = data.get(key, "")
    return value.strip() if isinstance(value, str) else ""


# Allow requests from frontend development server (Vite uses port 5173)
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}},
     expose_headers=["X-Response-Time-ms"])


@app.before_request
def _start_timer():
    g.started = time.perf_counter()


@app.after_request
def _add_timing(response):
    """Server-side processing time, so response speed can be measured and reported."""
    started = getattr(g, "started", None)
    if started is not None:
        response.headers["X-Response-Time-ms"] = str(round((time.perf_counter() - started) * 1000))
    return response

# ==========================================
# HEALTH CHECK ENDPOINT
# ==========================================
@app.route("/api/health", methods=["GET"])
def health_check():
    """Returns server status and whether Gemini API key is configured."""
    has_key = bool(get_api_key())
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
    key = get_str(data, "api_key")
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

    message = get_str(data, "message")
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(message) > 3000:
        return jsonify({"error": "Message is too long (max 3000 characters)."}), 400

    history = data.get("history", [])
    if not isinstance(history, list):
        history = []

    result = chat_response(message, history)
    return jsonify(result), 200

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

    topic = get_str(data, "topic")
    if not topic:
        return jsonify({"error": "Topic cannot be empty."}), 400
    if len(topic) > 300:
        return jsonify({"error": "Topic is too long (max 300 characters)."}), 400

    level = get_str(data, "level").lower()
    if level not in ["beginner", "intermediate", "advanced"]:
        level = "beginner"

    result = explain_concept(topic, level)
    return jsonify(result), 200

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

    notes = get_str(data, "notes")
    if not notes:
        return jsonify({"error": "Study notes cannot be empty."}), 400
    if len(notes) < 20:
        return jsonify({"error": "Please provide more substantial notes to summarize (at least 20 characters)."}), 400
    if len(notes) > 10000:
        return jsonify({"error": "Notes are too long (max 10,000 characters). Please summarize in smaller chunks."}), 400

    result = summarize_notes(notes)
    return jsonify(result), 200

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

    topic = get_str(data, "topic")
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

    result = generate_quiz(topic, count)
    return jsonify(result), 200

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

    topic_or_notes = get_str(data, "topic_or_notes")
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

    result = generate_flashcards(topic_or_notes, count)
    return jsonify(result), 200

# ==========================================
# STREAMING CHAT (first words appear quickly)
# ==========================================
@app.route("/api/chat/stream", methods=["POST"])
def chat_stream_endpoint():
    """Server-sent events: {"text": chunk} ... then {"done": true, "is_demo": bool} or {"error": msg}."""
    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body provided."}), 400
    message = get_str(data, "message")
    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(message) > 3000:
        return jsonify({"error": "Message is too long (max 3000 characters)."}), 400
    history = data.get("history", [])
    live = bool(get_api_key())

    def events():
        try:
            for chunk in stream_chat(message, history if isinstance(history, list) else []):
                yield f"data: {json.dumps({'text': chunk})}\n\n"
            yield f"data: {json.dumps({'done': True, 'is_demo': not live})}\n\n"
        except AIServiceError as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        except Exception:
            app.logger.exception("Streaming chat failed")
            yield f"data: {json.dumps({'error': 'An internal server error occurred.'})}\n\n"

    return Response(stream_with_context(events()), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

# ==========================================
# APTITUDE (generated and checked by code, no AI needed)
# ==========================================
@app.route("/api/aptitude", methods=["GET"])
def aptitude_endpoint():
    """Query: category=quant|logical|verbal|mixed, count=1-20, seed=int (optional)."""
    category = request.args.get("category", "quant")
    try:
        count = int(request.args.get("count", 5))
        seed = int(request.args["seed"]) if "seed" in request.args else None
        questions = aptitude.generate(category, count, seed)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"category": category, "questions": questions, "generated_by": "code", "is_demo": False}), 200

# ==========================================
# CODING PRACTICE
# ==========================================
@app.route("/api/coding/problems", methods=["GET"])
def coding_problems():
    return jsonify({"problems": coding.list_problems()}), 200

@app.route("/api/coding/problems/<problem_id>", methods=["GET"])
def coding_problem(problem_id):
    problem = coding.get_problem(problem_id)
    if not problem:
        return jsonify({"error": "Problem not found."}), 404
    return jsonify(problem), 200

@app.route("/api/coding/run", methods=["POST"])
def coding_run():
    """Runs the student's Python code (must define solve) against the problem's test cases."""
    data = request.get_json(silent=True) or {}
    problem_id, code = get_str(data, "problem_id"), data.get("code")
    if not isinstance(code, str) or not code.strip():
        return jsonify({"error": "Code cannot be empty."}), 400
    if not coding.get_problem(problem_id):
        return jsonify({"error": "Problem not found."}), 404
    return jsonify(coding.run_code(problem_id, code)), 200

@app.route("/api/coding/hint", methods=["POST"])
def coding_hint():
    """AI hint based on the student's code when a key is set, otherwise a curated hint. Never a full solution."""
    data = request.get_json(silent=True) or {}
    problem_id = get_str(data, "problem_id")
    problem = coding.get_problem(problem_id)
    if not problem:
        return jsonify({"error": "Problem not found."}), 404
    try:
        level = max(1, min(int(data.get("level", 1)), 3))
    except (TypeError, ValueError):
        level = 1
    code = data.get("code") if isinstance(data.get("code"), str) else ""
    text = placement.ai_hint(problem["title"], problem["statement"], code, level) if get_api_key() else None
    if text:
        return jsonify({"hint": text, "level": level, "source": "ai"}), 200
    return jsonify({"hint": coding.curated_hint(problem_id, level), "level": level, "source": "curated"}), 200

# ==========================================
# MOCK INTERVIEW, PROJECT QUESTIONS, RESUME REVIEW
# ==========================================
@app.route("/api/interview/question", methods=["GET"])
def interview_question():
    """Query: category=technical|hr|mixed, exclude=<question> (repeatable)."""
    category = request.args.get("category", "mixed")
    if category not in ("technical", "hr", "mixed"):
        return jsonify({"error": "category must be technical, hr or mixed."}), 400
    return jsonify(placement.random_question(category, request.args.getlist("exclude"))), 200

@app.route("/api/interview/evaluate", methods=["POST"])
def interview_evaluate():
    data = request.get_json(silent=True) or {}
    question, answer = get_str(data, "question"), get_str(data, "answer")
    if not question or len(question) > 300:
        return jsonify({"error": "A valid question is required."}), 400
    if len(answer) < 10:
        return jsonify({"error": "Please write a longer answer (at least 10 characters)."}), 400
    if len(answer) > 3000:
        return jsonify({"error": "Answer is too long (max 3000 characters)."}), 400
    category = get_str(data, "category") or "technical"
    return jsonify(placement.evaluate_answer(question, answer, category)), 200

@app.route("/api/project/questions", methods=["POST"])
def project_questions():
    data = request.get_json(silent=True) or {}
    title, description, tech = get_str(data, "title"), get_str(data, "description"), get_str(data, "tech")
    if not title or len(title) > 120:
        return jsonify({"error": "Project title is required (max 120 characters)."}), 400
    if len(description) < 20:
        return jsonify({"error": "Describe the project in at least 20 characters."}), 400
    if len(description) > 3000 or len(tech) > 200:
        return jsonify({"error": "Description (max 3000) or technologies (max 200) is too long."}), 400
    return jsonify(placement.project_questions(title, description, tech)), 200

@app.route("/api/resume/review", methods=["POST"])
def resume_review():
    data = request.get_json(silent=True) or {}
    bullets, role = get_str(data, "bullets"), get_str(data, "role")
    if len(bullets) < 10:
        return jsonify({"error": "Paste at least one resume bullet (one per line)."}), 400
    if len(bullets) > 4000 or len(role) > 80:
        return jsonify({"error": "Bullets (max 4000 characters) or role (max 80) is too long."}), 400
    return jsonify(placement.review_resume(bullets, role)), 200

# ==========================================
# GLOBAL ERROR HANDLERS
# ==========================================
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found."}), 404

@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405

@app.errorhandler(AIServiceError)
def ai_service_error(e):
    """A live Gemini call failed or returned unusable output: report it, do not fake an answer."""
    return jsonify({"error": str(e)}), 502

@app.errorhandler(Exception)
def unhandled_error(e):
    if isinstance(e, HTTPException):
        return jsonify({"error": e.description}), e.code
    app.logger.exception("Unhandled error")  # details go to the server log, not the browser
    return jsonify({"error": "An internal server error occurred."}), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"Starting StudyMate AI Flask server on port {port}...")
    debug = os.getenv("FLASK_DEBUG", "0") == "1"  # off by default: the debugger allows code execution
    app.run(host="127.0.0.1", port=port, debug=debug)
