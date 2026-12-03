# 🎓 StudyMate AI — Intelligent Study Assistant Chatbot

> A modern, full-stack, AI-powered study companion built with **React (Vite)**, **Python (Flask)**, and **Google Gemini Generative AI**.

---

## 🌟 Overview & Key Features

StudyMate AI helps engineering students with both **studies** and **placement preparation**.

**Study tools**
1. **💬 AI Chat Tutor:** streamed replies (first words appear in about a second), with the last 10 messages as context.
2. **💡 Concept Explainer:** definition, steps, analogy and recap at beginner, intermediate or advanced level.
3. **📋 Notes Summarizer:** summary, key points, glossary and exam checklist.
4. **📝 Practice Quiz** and **🗂️ Flashcards:** generated from any topic; the server validates the AI's JSON before showing it.

**Placement preparation**
5. **🧮 Aptitude Practice:** quantitative, logical and verbal questions. Quant and logical questions are **generated and answered by code** (answers are computed, never written by an AI), so they are always correct and appear instantly. Verbal questions come from a hand-written bank.
6. **👨‍💻 Coding Practice:** 10 placement-style problems. Your Python solution is **run against test cases** (some hidden), so pass or fail is a fact. Hints are curated, or AI-written from your code when an API key is set.
7. **🎤 Mock Interview:** technical and HR questions, scored 0 to 10. Each question has a fixed checklist of key points. With a key, Gemini judges your answer against it and writes a model answer; without a key, a keyword checklist is used and labelled as such.
8. **📁 Project and Resume Helper:** interview questions about *your* project, and a resume-bullet review (rule-based checks for weak verbs, missing numbers and length, plus AI rewrites with a key that use `[placeholders]` instead of invented numbers).

**Behaviour you can rely on**
- **Demo mode** works with no API key. Only chat, aptitude, coding and the rubric checks are meaningful there; explanations, summaries, quizzes and flashcards in demo mode are generic templates and are labelled as such.
- **No silent fake answers:** if a live Gemini call fails or returns unusable output, the API returns HTTP 502 with a clear message instead of substituting demo content.
- **Speed:** every response shows its timing. Aptitude and coding load in milliseconds. Chat streams. Explanations and summaries are cached for 10 minutes. Other AI features take as long as Gemini takes (typically a few seconds).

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
│   │   ├── ai_service.py     # Gemini calls (REST), streaming, cache, validation, demo engine
│   │   ├── aptitude.py       # Aptitude question generators with computed answers
│   │   ├── coding.py         # Problem bank and test-case runner
│   │   └── placement.py      # Mock interview, project questions, resume review
│   └── tests/
│       ├── conftest.py       # Shared fixtures (tests never call the real API)
│       ├── test_app.py       # Core endpoint and Gemini-call tests
│       └── test_placement.py # Aptitude, coding, interview, project, resume, streaming tests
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
│           ├── AptitudeView.jsx     # Timed aptitude practice with topic breakdown
│           ├── CodingView.jsx       # Problem list, editor, test results, hints
│           ├── InterviewView.jsx    # Mock interview with scored feedback
│           ├── ProjectResumeView.jsx# Project questions and resume review
│           ├── TimingBadge.jsx      # Shows response time
│           ├── MarkdownText.jsx     # Formatter for headings, code & lists
│           └── SuggestedPrompts.jsx # Quick clickable prompt chips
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
3. Select the `StudyMate-AI` project folder (the folder that contains `backend` and `frontend`).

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

All tests run offline: a fixture clears the API key and the Gemini calls are replaced with fakes, so the results do not depend on `backend/.env` or your internet connection.

```text
57 passed
```

What they cover: every endpoint, input validation, the model-fallback rules (retry on 404, 429, 5xx and timeouts; stop on 400 and 403), the API key being sent in a header and not the URL, rejection of malformed AI output with HTTP 502, aptitude answers re-derived by independent code, the coding runner (accepted, wrong answer, compile error, runtime error, infinite loop, no API key exposed to student code), streaming, and caching.

What they do **not** cover: the accuracy of Gemini's explanations, quiz questions and interview feedback, and the browser UI. Those were checked by hand only.

---

## ⚙️ Speed and model choice

Set `GEMINI_MODEL` in `backend/.env` to the fastest Flash-Lite model your key supports for lower latency. If that model is missing, rate-limited or erroring, the app automatically tries the next model in its fallback list. Gemini response time is outside this app's control, so use the on-screen timing badges to measure it on your own network.

## 🔒 Security notes

- The API key lives in `backend/.env` (ignored by git) and is sent to Google in a request header. The browser never receives it.
- The coding runner executes your own Python code on your own machine in a separate process with a 5 second limit, and it is **not a hardened sandbox**. Run the app locally only; do not expose it to the internet.
- Flask debug mode is off unless you set `FLASK_DEBUG=1`.

---

## 🛡️ License & Academic Integrity
Developed as a Computer Science & Engineering assignment. Free for educational study and non-commercial research.
 
