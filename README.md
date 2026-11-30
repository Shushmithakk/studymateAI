# 🎓 StudyMate AI — Intelligent Study Assistant Chatbot

> A modern, full-stack, AI-powered study companion built with **React (Vite)**, **Python (Flask)**, and **Google Gemini Generative AI**.

---

## 🌟 Overview & Key Features

StudyMate AI is designed as a college CSE capstone project to help students comprehend complex concepts, summarize lecture notes, and test their understanding via interactive self-assessments:

1. **💬 Interactive AI Chat Tutor:** Context-aware dialogue configured as a patient, encouraging educational tutor.
2. **💡 Concept Explainer:** Structured 4-stage breakdown (Definition, Steps, Practical Analogy, Recap) with 3 difficulty tiers (Beginner, Intermediate, Advanced).
3. **📋 Notes Summarizer:** Transforms raw notes into concise summaries, bullet points, key terms glossary, and exam checklists.
4. **📝 Practice Quiz Generator:** Generates 4-option MCQs with real-time answer locking, score tallying, and explanations.
5. **🗂️ Study Flashcards:** Active-recall flashcards with interactive 3D flip effect and deck navigation.
6. **🛡️ Built-in Demo / Offline Fallback Mode:** Works right out of the box even without an API key or when offline!

---

## 📁 Project Directory Structure

```text
StudyMate-AI/
├── backend/
│   ├── app.py                # Main Flask application & REST endpoints
│   ├── requirements.txt      # Python dependencies
│   ├── .env.example          # Environment variables template
│   ├── .env                  # Local environment file (API keys)
│   ├── services/
│   │   ├── __init__.py
│   │   └── ai_service.py     # Gemini API integration & Fallback Demo engine
│   └── tests/
│       └── test_app.py       # Automated unit tests using pytest
├── frontend/
│   ├── package.json          # Node dependencies & build scripts
│   ├── vite.config.js        # Vite build tool configuration
│   ├── index.html            # Main HTML entry point
│   ├── .env.example          # Frontend environment variables template
│   ├── .env                  # Frontend environment configuration
│   └── src/
│       ├── main.jsx          # React DOM entry point
│       ├── App.jsx           # Top-level view router & state
│       ├── index.css         # Modern academic CSS design system
│       ├── services/
│       │   └── api.js        # Async API client with timeout & error handling
│       └── components/
│           ├── Sidebar.jsx          # Left navigation bar & status pills
│           ├── ChatView.jsx         # Conversational chat interface
│           ├── ExplainView.jsx      # Multi-level concept breakdown
│           ├── SummarizeView.jsx    # Notes summarizer & key terms
│           ├── QuizView.jsx         # Practice MCQ quiz with live scoring
│           ├── FlashcardsView.jsx   # Interactive flip cards
│           ├── MarkdownText.jsx     # Formatter for headings, code & lists
│           └── SuggestedPrompts.jsx # Quick clickable prompt chips
├── docs/
│   ├── abstract.md                  # Academic abstract
│   ├── project-report.md            # 24-section college project report
│   ├── test-cases.md                # Test plan & automated test results
│   └── viva-and-presentation.md     # 10 slides, demo script & 10 viva Q&As
├── README.md                        # Setup and developer documentation
└── .gitignore                       # Git exclusion rules
```

---

## 🚀 Quick Start Guide (Windows & VS Code)

### Prerequisites

Ensure you have the following installed on your Windows machine:
1. **Python 3.10+** (Check with `python --version` in PowerShell)
2. **Node.js 18+ & npm** (Check with `node --version` and `npm --version`)
3. **Visual Studio Code**

---

### Step 1: Open the Project in VS Code

1. Open **Visual Studio Code**.
2. Click **File > Open Folder...**
3. Select `StudyMate-AI` (located at `C:\Users\Shushmitha\.gemini\antigravity\scratch\StudyMate-AI`).

---

### Step 2: Set Up and Start the Python Backend

Open a **new terminal** in VS Code (`Terminal > New Terminal` or `Ctrl + Shift + ` ` `):

```powershell
# 1. Navigate to the backend folder
cd backend

# 2. Activate the virtual environment
.\venv\Scripts\Activate.ps1

# (If PowerShell displays an execution policy warning, run):
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 3. Verify packages are installed
pip install -r requirements.txt

# 4. Start the Flask server
python app.py
```

The terminal will display:
```text
Starting StudyMate AI Flask server on port 5000...
 * Running on http://127.0.0.1:5000
```
> Keep this terminal window open!

---

### Step 3: Set Up and Start the React Frontend

Open a **second terminal** in VS Code (click the `+` icon in the terminal panel):

```powershell
# 1. Navigate to the frontend folder
cd frontend

# 2. Install dependencies (if not already installed)
npm install

# 3. Start the Vite development server
npm run dev
```

The terminal will display:
```text
  VITE v5.4.21  ready in 180 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

Now open **http://localhost:5173** in Google Chrome or Microsoft Edge!

---

## 🔑 AI Mode Configuration (Optional)

StudyMate AI features two operating modes:

### Mode 1: Built-in Offline Demo Mode (Default)
- No API key required!
- Ready for immediate offline evaluation and college viva demonstrations.
- Generates curated, high-quality educational responses for computing topics (Recursion, Normalization, OSI layers, Deadlocks, etc.).

### Mode 2: Live Generative AI (Google Gemini)
To connect to live Google Gemini AI:
1. Get a free API key at [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Open `backend/.env` in VS Code.
3. Paste your key:
   ```env
   GEMINI_API_KEY=AIzaSy...YourActualKeyHere
   ```
4. Save the file and restart the backend terminal (`Ctrl + C`, then `python app.py`).
5. Refresh your browser — the status indicator in the top right will turn green: **⚡ Gemini LLM Active**!

---

## 🧪 Running Automated Unit Tests

To verify backend endpoints and validation rules:

```powershell
cd backend
.\venv\Scripts\pytest tests -v
```

All 9 tests will execute and pass:
```text
tests/test_app.py::test_health_check PASSED
tests/test_app.py::test_chat_empty_message PASSED
tests/test_app.py::test_chat_valid_message PASSED
tests/test_app.py::test_explain_concept PASSED
tests/test_app.py::test_summarize_validation PASSED
tests/test_app.py::test_summarize_valid_notes PASSED
tests/test_app.py::test_quiz_generation PASSED
tests/test_app.py::test_flashcards_generation PASSED
tests/test_app.py::test_not_found_endpoint PASSED

============================== 9 passed in 1.09s ==============================
```

---

## 📄 Documentation & Presentation Material

All college submission files are ready in the `docs/` folder:
- **`docs/abstract.md`**: Academic abstract for seminar and project submission.
- **`docs/project-report.md`**: Complete 24-section college project report with Mermaid diagrams.
- **`docs/test-cases.md`**: Full test specifications, boundary checks, and test matrix.
- **`docs/viva-and-presentation.md`**: 10-slide outline, 2-3 minute demo script, and 10 common viva questions with answers.

---

## 🛡️ License & Academic Integrity
Developed as a Computer Science & Engineering assignment. Free for educational study and non-commercial research.
"# studymate" 
