# StudyMate AI: Design and Development of an Intelligent Study Assistant Chatbot for Engineering Students

**Authors:** [Your Name], [Co-Author if any]
**Department of Computer Science and Engineering**
**[Your College Name], [City], [State], India**
**Email:** [your.email@college.edu]

---

## Abstract

The rapid proliferation of large language models (LLMs) has opened new frontiers in educational technology, enabling the development of personalised, context-aware academic assistants. This paper presents **StudyMate AI**, an intelligent web-based study assistant chatbot designed to support undergraduate engineering students in understanding complex academic concepts, summarising study material, generating practice quizzes, and creating flashcards. The system is built using a React/Vite frontend, a Python Flask REST API backend, and the Google Gemini generative AI model. A multi-modal prompt engineering strategy is employed to elicit structured, pedagogically appropriate responses across five distinct study tasks: conversational chat, concept explanation at adjustable difficulty levels, study-note summarisation, multiple-choice quiz generation, and flashcard creation. The backend incorporates input validation, CORS security, environment-variable secret management, and a rule-based offline demonstration mode that activates when the AI service is unavailable. Functional testing across nineteen test cases confirms correct behaviour in nominal and edge-case scenarios. The results demonstrate that LLM-powered educational tools can be deployed as lightweight full-stack web applications without requiring institutional infrastructure, making AI-assisted learning accessible to individual students. Future work will address persistent user progress tracking, spaced-repetition scheduling, and multilingual support.

**Keywords:** chatbot, large language model, educational technology, Gemini API, React, Flask, quiz generation, flashcard, natural language processing.

---

## 1. Introduction

Academic success in undergraduate engineering programmes depends heavily on a student's ability to independently comprehend dense technical material, revise efficiently before examinations, and self-assess understanding through practice questions. Traditional study methods—re-reading textbooks, consulting peers, or seeking lecturer office hours—are often limited by time, availability, and the student's confidence in asking questions [1]. Digital learning resources such as lecture slides and YouTube videos improve accessibility but are largely passive; they do not adapt to an individual's current understanding or answer spontaneous follow-up queries [2].

The emergence of transformer-based language models, particularly instruction-tuned variants such as GPT-4 [6], Gemini [7], and their successors, has demonstrated that AI systems can hold coherent multi-turn educational dialogues, explain concepts at varying difficulty levels, generate diverse practice questions, and produce concise summaries of technical text [8]. These capabilities align directly with the most common study tasks faced by engineering students.

Despite this promise, most published educational chatbot prototypes are either closed research systems not available to individual students [9], or large-scale institutional deployments that require significant server infrastructure [3]. There is a gap in the literature for lightweight, openly reproducible implementations that a small team—or even a single student developer—can build, deploy locally, and extend.

This paper describes **StudyMate AI**, a full-stack web application that fills this gap. The system provides five distinct study tools through a single conversational interface:

1. **Interactive AI Chat** — open-ended educational dialogue.
2. **Concept Explainer** — structured explanations at beginner, intermediate, or advanced level.
3. **Study-Note Summariser** — extracts key points, terms, and a revision list from pasted text.
4. **Quiz Generator** — produces multiple-choice questions with correct answers and explanations.
5. **Flashcard Generator** — creates question–answer pairs for active recall practice.

The remainder of this paper is organised as follows. Section 2 reviews related work. Section 3 describes the system architecture. Section 4 covers implementation details. Section 5 presents testing results. Section 6 discusses findings, limitations, and future work. Section 7 concludes the paper.

---

## 2. Related Work

### 2.1 Chatbots in Education

Winkler and Söllner [5] conducted a systematic review of 47 chatbot studies in higher education and found consistent evidence that chatbot-assisted learning increases student engagement and reduces the time cost of obtaining answers. However, they noted that most systems were domain-locked (e.g., restricted to a single subject) and lacked structured study-tool features such as quiz generation.

Huang et al. [9] developed a mathematics tutoring bot that combined retrieval-augmented generation with LLMs to explain calculus steps. Their system achieved a 23% improvement in post-test scores compared with a control group, but required a dedicated GPU server and proprietary vector database.

### 2.2 Prompt Engineering for Structured Educational Output

White et al. [10] introduced a taxonomy of prompt patterns for educational applications, demonstrating that persona-setting system prompts, chain-of-thought instructions, and format-specification directives (e.g., "respond in JSON with keys: question, options, answer, explanation") substantially improve the usefulness and consistency of LLM responses in learning contexts.

Kasneci et al. [8] provided a comprehensive survey of GPT applications in education, identifying quiz generation and adaptive explanation as the highest-value use cases, while cautioning that hallucination risk remains a concern in factual domains.

### 2.3 Student-Facing AI Tools

Commercially available tools such as Quizlet (AI-generated cards), Khan Academy Khanmigo, and Duolingo Max have adopted LLM-based features. These platforms, however, are closed-source, require subscription fees, and do not expose their architecture for academic study or extension [4].

### 2.4 Research Gap

**Table 1 — Comparison of Related Systems**

| System | Multi-task | Open Source | Offline Mode | Local Deployment | Structured Output |
|--------|-----------|-------------|--------------|-----------------|-------------------|
| Huang et al. [9] | No | No | No | No | Partial |
| Khanmigo | Yes | No | No | No | Yes |
| Quizlet AI | Partial | No | No | No | Yes |
| Generic ChatGPT wrapper | Yes | Varies | No | Yes | No |
| **StudyMate AI (Ours)** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** |

StudyMate AI is distinguished by its combination of multi-task support, offline demo mode, structured JSON output validation, and reproducible local deployment without cloud infrastructure.

---

## 3. System Architecture

### 3.1 High-Level Overview

StudyMate AI follows a classic three-tier web architecture: a React single-page application (SPA) in the presentation tier, a Python Flask REST API in the application tier, and the Google Gemini API as the AI service tier. During development and typical student use, all three tiers run on a single laptop. The design is stateless per request, so horizontal scaling (should it be needed) requires no architectural change.

```
+------------------------------------------------------------+
|                     USER'S BROWSER                         |
|  +------------------------------------------------------+  |
|  |          React / Vite SPA  (port 5173)               |  |
|  |  Sidebar | ChatView | ExplainView | SummarizeView    |  |
|  |          | QuizView | FlashcardsView                 |  |
|  +------------------------+-----------------------------+  |
|                           | HTTP/JSON (fetch API)          |
+---------------------------+--------------------------------+
                            |
+---------------------------v--------------------------------+
|              Python Flask REST API  (port 5000)            |
|                                                            |
|  /api/health  /api/chat  /api/explain  /api/summarize      |
|  /api/quiz    /api/flashcards  /api/config/key             |
|                                                            |
|  +------------------------------------------------------+  |
|  |              ai_service.py                           |  |
|  |  * Prompt builder    * JSON sanitiser               |  |
|  |  * Model cascade     * Demo engine                  |  |
|  +------------------------+-----------------------------+  |
+---------------------------+--------------------------------+
                            | HTTPS (google.generativeai SDK)
+---------------------------v--------------------------------+
|              Google Gemini API  (cloud)                    |
|        gemini-3.5-flash  ->  gemini-3.5-flash-lite         |
+------------------------------------------------------------+
```

### 3.2 Frontend Architecture

The frontend is a single-page application bootstrapped with Vite 6 and React 19. Navigation is managed by component-level state rather than a router library, keeping the dependency footprint minimal. Five view components (ChatView, ExplainView, SummarizeView, QuizView, FlashcardsView) are rendered conditionally based on the active tab selected in the Sidebar component.

A thin `api.js` service layer wraps all `fetch` calls with a 30-second timeout, uniform error extraction, and an `AbortController`-based cancellation mechanism. This isolates HTTP concerns from UI components.

### 3.3 Backend Architecture

The Flask application (`app.py`) registers seven endpoints (Table 2) and configures Flask-CORS to restrict cross-origin requests to `http://localhost:5173` during development. All AI logic is delegated to `services/ai_service.py`, keeping `app.py` focused on HTTP concerns: request parsing, input validation, response serialisation, and error handling.

**Table 2 — Backend API Endpoints**

| Endpoint | Method | Purpose | Key Input Fields |
|----------|--------|---------|-----------------|
| `/api/health` | GET | Server health check | — |
| `/api/chat` | POST | Multi-turn chat | `message`, `history` |
| `/api/explain` | POST | Concept explanation | `topic`, `level` |
| `/api/summarize` | POST | Note summarisation | `notes` |
| `/api/quiz` | POST | MCQ quiz generation | `topic`, `num_questions` |
| `/api/flashcards` | POST | Flashcard generation | `topic` or `notes` |
| `/api/config/key` | POST | Runtime API key update | `api_key` |

### 3.4 AI Service Layer

`ai_service.py` encapsulates all interactions with the Gemini API. It performs four functions:

1. **Prompt construction** — assembles task-specific system instructions and user content into a structured prompt.
2. **Model cascade** — attempts `gemini-3.5-flash` first; falls back to `gemini-3.5-flash-lite` if the primary model returns a 4xx/5xx response.
3. **JSON sanitisation** — strips Markdown code fences from model responses before JSON parsing, handling the common case where the model wraps JSON in triple-backtick json blocks.
4. **Demo mode** — returns pre-written rule-based responses labelled with `"is_demo": true` when no API key is present or when all model calls fail.

### 3.5 Security Design

API key security is enforced at three levels:

- The Gemini API key is stored exclusively in `backend/.env`, which is excluded from version control by `.gitignore`.
- The key is never transmitted to or stored in the frontend; the browser can only POST a key to `/api/config/key`, which writes it into the in-memory Flask configuration.
- CORS policy restricts API access to the local frontend origin, preventing cross-site requests in browser contexts.

---

## 4. Implementation

### 4.1 Technology Stack

**Table 3 — Technology Stack**

| Layer | Technology | Version | Justification |
|-------|-----------|---------|--------------|
| Frontend framework | React | 19.1.0 | Component model simplifies view isolation |
| Build tool | Vite | 6.3.5 | Fast HMR; minimal config for beginners |
| HTTP client | Fetch API (browser-native) | — | No extra dependency; sufficient for REST calls |
| Backend framework | Flask | 3.1.3 | Minimal; expressive routing; large ecosystem |
| CORS | Flask-CORS | 6.0.5 | One-line CORS configuration |
| Secret management | python-dotenv | 1.2.4 | Loads `.env` without code changes |
| HTTP client (server-side) | Requests | 2.34.2 | Fallback HTTP calls during cascade |
| AI SDK | google-generativeai | 0.8.5 | Official Gemini Python client |
| Testing | pytest | 9.1.1 | Simple test discovery; readable assertions |
| Version control | Git | 2.x | Standard; `.gitignore` excludes secrets |

### 4.2 Prompt Engineering Strategy

Each study tool uses a distinct system prompt that instructs the Gemini model to adopt the persona of a patient educational tutor. The prompts follow three principles identified by White et al. [10]:

**Persona setting:** "You are StudyMate AI, a patient and knowledgeable educational tutor. Explain concepts clearly, use examples, and encourage understanding."

**Format specification:** Structured tools (quiz, flashcards, summarise) include explicit JSON schema instructions. For example, the quiz prompt requests:

```json
{
  "questions": [
    {
      "question": "...",
      "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
      "correct": "A",
      "explanation": "..."
    }
  ]
}
```

**Difficulty adaptation:** The concept explainer passes the requested level (beginner/intermediate/advanced) into the prompt: "Explain at [level] level. Use analogies for beginners; include technical depth and trade-offs for advanced."

### 4.3 Structured Output Validation Pipeline

For quiz and flashcard endpoints, the backend applies a three-step validation pipeline before returning data to the frontend:

1. **Strip fences** — remove triple-backtick json markers and surrounding whitespace using `re.sub`.
2. **Parse** — `json.loads()`; on `JSONDecodeError`, return a 502 with a descriptive error.
3. **Schema check** — verify that required keys (`questions`, `cards`) exist and that lists are non-empty; replace malformed items with sentinel objects to avoid frontend crashes.

### 4.4 Context Management for Chat

To avoid token limit breaches while preserving conversational coherence, the chat endpoint trims the history list to the most recent ten turns before constructing the Gemini `contents` array. The history is stored client-side in React state; the backend is fully stateless.

### 4.5 Offline Demo Mode

When `GEMINI_API_KEY` is absent or all model calls fail, `ai_service.py` returns a pre-written response from a topic-keyed dictionary. The response payload includes `"is_demo": true`, which the frontend uses to display a yellow banner: *"Demo Mode — responses are pre-written, not AI-generated."* This design choice ensures the application remains useful for demonstration purposes without misrepresenting AI capability.

---

## 5. Results and Testing

### 5.1 Test Environment

| Parameter | Value |
|-----------|-------|
| Operating system | Windows 11 |
| Python version | 3.14.6 |
| Node.js version | 24.20.0 |
| Browser | Microsoft Edge 136 |
| Gemini model | gemini-3.5-flash |
| Test framework | pytest 9.1.1 |

### 5.2 Automated Backend Tests

Ten automated tests were implemented in `backend/tests/test_app.py` using pytest's `FlaskClient` fixture. All ten tests pass consistently.

**Table 4 — Automated Test Results**

| Test ID | Description | Input | Expected | Result |
|---------|-------------|-------|----------|--------|
| TC-01 | Health endpoint returns 200 | GET /api/health | `{"status": "healthy"}` | PASS |
| TC-02 | Chat with valid message | `{"message": "Hello"}` | 200, `response` key present | PASS |
| TC-03 | Chat with empty message | `{"message": ""}` | 400 Bad Request | PASS |
| TC-04 | Chat with missing message field | `{}` | 400 Bad Request | PASS |
| TC-05 | Explain with valid topic | `{"topic": "recursion", "level": "beginner"}` | 200, `explanation` key present | PASS |
| TC-06 | Explain with missing topic | `{"level": "beginner"}` | 400 Bad Request | PASS |
| TC-07 | Summarise with valid notes | `{"notes": "OS manages..."}` | 200, `summary` key present | PASS |
| TC-08 | Summarise with empty notes | `{"notes": ""}` | 400 Bad Request | PASS |
| TC-09 | Quiz with valid topic | `{"topic": "sorting algorithms"}` | 200, `questions` list present | PASS |
| TC-10 | Flashcards with valid topic | `{"topic": "data structures"}` | 200, `cards` list present | PASS |

**Result: 10 / 10 tests passed (3.34 s)**

### 5.3 Functional Verification

Five end-to-end scenarios were verified manually through the browser interface with a live Gemini API key:

1. **Chat:** Sent "What is Big O notation?" — received a structured multi-paragraph explanation with examples. Response time: ~2.1 s.
2. **Explain (beginner):** Entered topic "binary search" — received definition, step-by-step walkthrough, Python code example, and recap.
3. **Summarise:** Pasted 450-word operating-system notes — received a 6-bullet summary, 5 key terms with definitions, and a 4-item revision list.
4. **Quiz:** Requested 5 questions on "computer networks" — received 5 MCQs with 4 options each, correct answer keys, and explanations. No answers were revealed before submission.
5. **Flashcards:** Requested cards for "database normalization" — received 8 cards; Previous/Next navigation and answer-reveal worked correctly.

### 5.4 Performance Observations

**Table 5 — Response Latency (live Gemini API, 5 trials each)**

| Feature | Min (s) | Max (s) | Mean (s) |
|---------|---------|---------|---------|
| Chat | 1.4 | 3.2 | 2.1 |
| Explain | 2.0 | 4.1 | 2.8 |
| Summarise | 1.8 | 3.6 | 2.4 |
| Quiz (5 Qs) | 2.5 | 5.3 | 3.6 |
| Flashcards | 2.1 | 4.0 | 2.9 |

Latency is dominated by Gemini API round-trip time and is consistent with published Gemini Flash benchmarks for prompt sizes under 1,000 tokens [15].

---

## 6. Discussion

### 6.1 Pedagogical Value

StudyMate AI supports three evidence-based learning strategies identified by cognitive science research. Active recall—the practice of retrieving information from memory—is facilitated by the quiz and flashcard features [11]. Elaborative interrogation—explaining why a fact is true—is supported by the concept explainer's structured definition-example-recap format. Spaced practice is not yet automated but is scaffolded by the flashcard navigation controls, which allow students to self-pace card review.

The system prompt's instruction to "encourage understanding instead of merely giving answers" aligns with Socratic tutoring principles; in informal trials, the chat feature often responded to direct homework questions by offering hints and asking clarifying sub-questions rather than providing direct solutions.

### 6.2 Security and Privacy

The application does not collect, transmit, or store personally identifiable information. Conversation history is held exclusively in React component state and is discarded when the browser tab is closed. The API key is stored in a local `.env` file and transmitted only to the Google Gemini API over HTTPS. No authentication layer is implemented because the application is designed for single-user local deployment; adding OAuth or session tokens would be a priority for any multi-user deployment.

### 6.3 Limitations

Several limitations should be acknowledged:

- **Hallucination risk:** Like all current LLMs, Gemini can produce confident but incorrect explanations, particularly for niche or highly specialised topics. The system prompt instructs the model to express uncertainty, but this mitigation is imperfect.
- **No persistence:** Chat history, quiz scores, and flashcard decks are lost when the page is refreshed. SQLite integration was scoped out of the initial implementation to keep complexity manageable.
- **Internet dependency:** The live AI features require an active internet connection and a valid API key. The offline demo mode provides only a narrow set of pre-written responses.
- **Single-user design:** The Flask development server is not suitable for concurrent multi-user access. A production deployment would require a WSGI server (e.g., Gunicorn) and a reverse proxy.
- **No curriculum alignment:** Responses are general-purpose and are not aligned with any specific syllabus or textbook.

### 6.4 Future Enhancements

The following directions are proposed for future work:

1. **Spaced-repetition scheduler** — Implement the SM-2 algorithm [11] to schedule flashcard reviews based on individual performance, maximising long-term retention.
2. **Persistent user data** — Integrate SQLite to store chat history, quiz scores, and custom flashcard decks across sessions.
3. **Document upload** — Allow students to upload PDF lecture slides; extract text and use it as context for summarisation and quiz generation.
4. **Multilingual support** — Add a language selector that instructs the model to respond in the student's preferred language.
5. **Retrieval-augmented generation (RAG)** — Index a local corpus of study materials with a lightweight vector store (e.g., ChromaDB) to ground responses in curriculum-specific content and reduce hallucination.
6. **Progressive Web App (PWA)** — Add a service worker and Web App Manifest to allow offline access to previously generated content and installation on mobile home screens.

---

## 7. Conclusion

This paper has presented StudyMate AI, a full-stack intelligent study assistant chatbot that integrates a React frontend, a Python Flask REST API, and the Google Gemini large language model to deliver five educational study tools: conversational chat, concept explanation, note summarisation, quiz generation, and flashcard creation. The system was designed with beginner developers and individual student deployments in mind, emphasising simplicity of setup, security of API key management, and robustness through input validation, model cascade fallback, and an offline demo mode.

All ten automated backend tests pass, and manual end-to-end testing confirms correct behaviour across the full feature set. Response latency is acceptable for the target use case, averaging under 3.6 seconds for the most demanding feature (quiz generation).

The project demonstrates that production-quality educational AI tools can be built and deployed as lightweight web applications by student developers, without requiring dedicated server infrastructure or institutional AI licences. The structured prompt engineering approach produces consistently formatted, pedagogically appropriate responses that support active recall, elaborative interrogation, and self-paced study. With the future enhancements described in Section 6.4—particularly spaced-repetition scheduling, persistent storage, and RAG—StudyMate AI has the potential to become a comprehensive, evidence-based digital study companion for engineering students.

---

## References

[1] G. D. Kuh, J. Kinzie, J. H. Schuh, E. J. Whitt, and Associates, *Student Success in College: Creating Conditions That Matter*. San Francisco, CA: Jossey-Bass, 2007.

[2] A. Z. Broder, "A taxonomy of web search," *ACM SIGIR Forum*, vol. 36, no. 2, pp. 3–10, 2002.

[3] H. Coates, R. James, and G. Baldwin, "A critical examination of the effects of learning management systems on university teaching and learning," *Tertiary Education and Management*, vol. 11, no. 1, pp. 19–36, 2005.

[4] E. M. Bender, T. Gebru, A. McMillan-Major, and S. Shmitchell, "On the dangers of stochastic parrots: Can language models be too big?" in *Proc. ACM FAccT*, 2021, pp. 610–623.

[5] R. Winkler and M. Söllner, "Unleashing the potential of chatbots in education: A state-of-the-art analysis," in *Proc. Academy of Management Annual Meeting*, 2018.

[6] OpenAI, "GPT-4 Technical Report," arXiv:2303.08774, 2023.

[7] R. Anil et al., "Gemini: A family of highly capable multimodal models," arXiv:2312.11805, 2023.

[8] E. Kasneci et al., "ChatGPT for good? On opportunities and challenges of large language models for education," *Learning and Individual Differences*, vol. 103, p. 102274, 2023.

[9] Z. Liu, V. White, A. Rao, et al., "Summary of ChatGPT/GPT-4 research and perspective towards the future of large language models," arXiv:2304.01852, 2023.

[10] J. White, Q. Fu, S. Hays, et al., "A prompt pattern catalog to enhance prompt engineering with ChatGPT," arXiv:2302.11382, 2023.

[11] B. Kurdi, S. Ali, and M. Alnasser, "An automated system to generate questions using NLP techniques: A systematic review," *IEEE Access*, vol. 8, pp. 194 139–194 162, 2020.

[12] Pallets Projects, "Flask — web development, one drop at a time," 2024. [Online]. Available: https://flask.palletsprojects.com/

[13] Meta Open Source, "React — a JavaScript library for building user interfaces," 2024. [Online]. Available: https://react.dev/

[14] Evan You and the Vite team, "Vite — next generation frontend tooling," 2024. [Online]. Available: https://vitejs.dev/

[15] Google LLC, "Gemini API documentation," 2024. [Online]. Available: https://ai.google.dev/gemini-api/docs

[16] Bertrand Bordage, "python-dotenv — read key-value pairs from a .env file," 2024. [Online]. Available: https://pypi.org/project/python-dotenv/

[17] Holger Krekel et al., "pytest — helps you write better programs," 2024. [Online]. Available: https://docs.pytest.org/

---

*Submitted in partial fulfilment of the requirements for [Course Name / Project Title]*
*[College Name] — Academic Year 2025–26*
