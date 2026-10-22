# StudyMate AI — Test Cases & Validation Document

This document records the complete functional, boundary, negative, and integration test cases for **StudyMate AI**.

---

## 1. Automated Test Execution

All automated backend tests are written using `pytest` and can be executed via PowerShell from the `backend/` directory:

```powershell
cd StudyMate-AI\backend
.\venv\Scripts\pytest tests -v
```

### Automated Test Results Log

```text
============================= test session starts =============================
platform win32 -- Python 3.14.6, pytest-9.1.1, pluggy-1.7.0
rootdir: C:\Users\Shushmitha\.gemini\antigravity\scratch\StudyMate-AI\backend
collected 9 items

tests/test_app.py::test_health_check PASSED                              [ 11%]
tests/test_app.py::test_chat_empty_message PASSED                        [ 22%]
tests/test_app.py::test_chat_valid_message PASSED                        [ 33%]
tests/test_app.py::test_explain_concept PASSED                           [ 44%]
tests/test_app.py::test_summarize_validation PASSED                      [ 55%]
tests/test_app.py::test_summarize_valid_notes PASSED                     [ 66%]
tests/test_app.py::test_quiz_generation PASSED                           [ 77%]
tests/test_app.py::test_flashcards_generation PASSED                     [ 88%]
tests/test_app.py::test_not_found_endpoint PASSED                        [100%]

============================== 9 passed in 1.09s ==============================
```

---

## 2. Test Cases Specification

### Category A: Core Backend Endpoints & Validation

| Test ID | Module | Description | Input Data | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | System | Backend Health Endpoint | `GET /api/health` | Returns `HTTP 200` with `status: "healthy"` and `ai_mode` indicator | `{"status": "healthy", "service": "...", "ai_mode": "demo"}` | **PASS** |
| **TC-02** | Chat | Empty Message Rejection | `POST /api/chat` with `{ "message": "   " }` | Returns `HTTP 400` with `"Message cannot be empty."` | `HTTP 400` validation error | **PASS** |
| **TC-03** | Chat | Long Message Boundary | Message > 3000 chars | Returns `HTTP 400` with character limit message | `HTTP 400` boundary caught | **PASS** |
| **TC-04** | Chat | Valid Academic Prompt | `{ "message": "Explain recursion" }` | Returns `HTTP 200` with formatted educational markdown text | `HTTP 200` with clear explanation & example | **PASS** |
| **TC-05** | Explain | Multi-Level Explanation Schema | `{ "topic": "B-Trees", "level": "intermediate" }` | Returns `HTTP 200` with `definition`, `step_by_step`, `practical_example`, `recap` | All 4 schema fields present and populated | **PASS** |
| **TC-06** | Explain | Invalid Level Fallback | `{ "topic": "Deadlock", "level": "super_expert" }` | Gracefully defaults level to `"beginner"` without crash | Defaults to beginner and returns `HTTP 200` | **PASS** |
| **TC-07** | Summary | Minimum Length Validation | `{ "notes": "Short text" }` | Returns `HTTP 400` stating notes must be at least 20 chars | `HTTP 400` rejection returned | **PASS** |
| **TC-08** | Summary | Structured Notes Synthesis | 500 characters of lecture notes on Operating Systems | Returns `HTTP 200` with concise summary, 4 bullet points, key terms, and revision list | All 4 structured components returned | **PASS** |
| **TC-09** | Quiz | Multiple Choice Format | `{ "topic": "Computer Networks", "count": 4 }` | Returns `HTTP 200` with array of questions, each having exactly 4 options and valid `correct_index` | 4 questions with 4 options and integer indices 0–3 | **PASS** |
| **TC-10** | Flashcards | Q&A Card Pairs | `{ "topic_or_notes": "OOP Concepts", "count": 5 }` | Returns `HTTP 200` with array of 5 cards, each with `front` and `back` | 5 flashcard pairs generated | **PASS** |
| **TC-11** | Routing | Non-Existent Endpoint | `GET /api/nonexistent` | Returns `HTTP 404` with JSON error payload | `{"error": "Endpoint not found."}` | **PASS** |

---

### Category B: Frontend UI & Interactive Testing

| Test ID | Component | Action | Expected Behavior | Manual Verification |
| :--- | :--- | :--- | :--- | :--- |
| **TC-12** | ChatView | Press Enter key in textarea | Submits message without requiring button click | Verified |
| **TC-13** | ChatView | Press Shift+Enter | Creates newline in textarea without submitting | Verified |
| **TC-14** | ChatView | Click "Clear Chat" | Resets conversation bubbles and restores welcome prompt | Verified |
| **TC-15** | ChatView | Click suggested prompt chip | Automatically populates and submits the selected question | Verified |
| **TC-16** | QuizView | Click answer option button | Immediately highlights option, locks further changes, reveals explanation, and updates score | Verified |
| **TC-17** | Flashcards | Click flashcard container | Toggles 3D card between front (question) and back (answer) | Verified |
| **TC-18** | Flashcards | Click Next / Previous buttons | Navigates cleanly between flashcard deck items | Verified |
| **TC-19** | AppLayout | Resize browser window to mobile width (<768px) | Sidebar collapses into hamburger drawer menu | Verified |
