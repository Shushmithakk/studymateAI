# College Project Report: StudyMate AI — Intelligent Study Assistant

---

## 1. Title Page Template

```text
================================================================================
                    A PROJECT REPORT ON
       STUDYMATE AI — INTELLIGENT STUDY ASSISTANT CHATBOT

              Submitted in partial fulfillment of the
                   Requirements for the Degree of
                     BACHELOR OF TECHNOLOGY
                                IN
                 COMPUTER SCIENCE AND ENGINEERING

Submitted by:
  [Student Name]                     Roll No: [Roll Number]
  Department of Computer Science and Engineering

Under the Guidance of:
  [Guide / Professor Name]
  [Designation, Department of Computer Science & Engineering]

                   [COLLEGE / UNIVERSITY NAME]
                   [ACADEMIC YEAR: 2025–2026]
================================================================================
```

---

## 2. Abstract

In undergraduate computer science education, learners are consistently faced with complex algorithmic models, multi-layered system architectures, and dense theoretical material. While conventional search engines provide fragmented web links and general-purpose LLMs lack pedagogical structure, students need a dedicated, student-centered learning environment.

**StudyMate AI** is a modern, full-stack educational web application designed to serve as an intelligent, patient personal tutor. Built using a decoupled client-server architecture with a React (Vite) single-page frontend and a Python (Flask) REST API backend, the system integrates Google Gemini Generative AI models. It organizes learning into five core modules: interactive conversational tutoring, multi-tiered concept explanation (beginner, intermediate, advanced), study notes summarization, automated practice quiz generation with immediate feedback, and active-recall flashcard study. The platform features strict input validation, server-side credential isolation, responsive styling, and an offline educational fallback mode that ensures uninterrupted demonstration even during network disruptions.

---

## 3. Introduction

The rapid acceleration of software engineering and computer science curricula requires students to independently assimilate extensive foundational knowledge, spanning operating systems, database management, computer networks, and algorithms. Traditional self-study approaches relying on physical textbooks or static PDF slides often lead to passive reading without active engagement or comprehension checks.

StudyMate AI addresses these challenges by transforming passive study into an interactive, dialogue-driven experience. The application functions as an on-demand tutor that explains complex ideas using analogies, tests student comprehension via auto-generated quizzes, and formats lengthy class notes into structured revision guides.

---

## 4. Problem Statement

Undergraduate engineering students face several persistent difficulties during independent study:
1. **Cognitive Overload:** Complex textbook chapters often fail to bridge the gap between high-level theory and concrete intuition.
2. **Lack of Immediate Clarification:** When revising outside lecture hours, students have no instant, patient mentor to clarify doubts or answer follow-up questions.
3. **Inefficient Exam Revision:** Manually summarizing lengthy lecture notes and extracting key definitions consumes valuable preparation time.
4. **Absence of Formative Self-Assessment:** Students rarely have immediate access to customized practice questions tailored specifically to the syllabus section they just revised.

---

## 5. Motivation

The primary motivation behind StudyMate AI is to democratize high-quality, personalized academic mentorship. While commercial AI chat tools exist, they are generalists that often provide immediate code or direct solutions rather than teaching the underlying principles. By engineering dedicated prompt architectures, structured JSON data flows, and active-recall assessment mechanisms, StudyMate AI bridges the gap between raw generative AI and pedagogical best practices.

---

## 6. Objectives

The specific objectives of the project are:
1. **Architect a Decoupled Web Application:** Build a modular React (Vite) frontend and a Python (Flask) backend communicating over RESTful JSON endpoints.
2. **Engineer an Interactive Educational Chatbot:** Implement conversational context handling that acts as an encouraging, patient tutor.
3. **Develop a Multi-Tiered Explainer:** Enable students to adjust the conceptual depth of explanations across beginner, intermediate, and advanced levels.
4. **Automate Lecture Summarization:** Provide structured synthesis of lecture notes into concise summaries, key points, and glossaries.
5. **Implement Formative Assessment Tools:** Build an interactive MCQ practice engine with score tracking and flashcards for active recall.
6. **Ensure Robustness and Security:** Maintain API keys strictly server-side, validate user inputs, and provide an offline demonstration fallback mode.

---

## 7. Scope of the Project

### In Scope
- Web-based single-page application compatible with desktop, laptop, and mobile browsers.
- Five dedicated study interfaces: Chat, Explain, Summarize, Quiz, and Flashcards.
- Server-side integration with Google Gemini Generative AI APIs.
- Built-in rule-based simulation engine for offline evaluations and viva presentations.
- Client-side state preservation for continuous study sessions.

### Out of Scope (Future Work)
- Long-term multi-user authentication and database persistence (e.g., PostgreSQL / Firebase).
- Direct multi-modal file uploads (e.g., scanning handwritten PDF pages via OCR).
- Voice-based audio interaction.

---

## 8. Existing System and Its Limitations

| Dimension | Existing System (Search Engines & General LLMs) | Limitations |
| :--- | :--- | :--- |
| **Search Engines (Google, Bing)** | Returns millions of static links and documentation pages. | Time-consuming; lacks direct answers; requires manual filtering of conflicting sources. |
| **Static LMS (Moodle, Blackboard)** | Hosts course syllabi, assignment dropboxes, and static slides. | Zero interactivity; no personalized question answering or adaptive explanations. |
| **Generic Chatbots (Standard ChatGPT/Gemini)** | Broad general-purpose conversational interfaces. | Gives direct answers without pedagogical guidance; unstructured output requiring manual formatting; exposes students to API fees or complex setups. |

---

## 9. Proposed System

The proposed StudyMate AI architecture implements an end-to-end educational pipeline:
1. **Modern Frontend:** React with Vite provides instantaneous UI rendering, tabbed navigation, and interactive scoreboards without page reloads.
2. **Secure Proxy Backend:** Flask acts as an intermediary, sanitizing requests, managing timeouts, and protecting LLM credentials.
3. **Structured Pedagogical Prompting:** System prompts constrain AI output into validated JSON schemas, ensuring consistent display of definitions, steps, and quizzes.
4. **Resilient Fallback Architecture:** If the user does not possess an external API key or encounters network failures, the server automatically serves curated educational demonstrations.

---

## 10. Functional and Non-Functional Requirements

### Functional Requirements
- **FR-01 (Chat Interaction):** The system shall accept student academic questions, maintain conversational context up to recent exchanges, and return structured responses.
- **FR-02 (Multi-Level Explanation):** The system shall accept a topic and a selected level (beginner, intermediate, advanced) and return a 4-part breakdown (definition, step-by-step, practical example, recap).
- **FR-03 (Notes Summarization):** The system shall process pasted study notes (up to 10,000 characters) and output concise summaries, key points, terms, and revision checklists.
- **FR-04 (Quiz Generation & Scoring):** The system shall generate multiple-choice questions with 4 options, conceal correct answers until the student chooses an option, provide explanatory feedback, and tally total scores.
- **FR-05 (Flashcards):** The system shall produce interactive digital flashcards allowing front-to-back flip transitions and card navigation.

### Non-Functional Requirements
- **NFR-01 (Security):** API keys must remain strictly server-side in `.env` files and never be sent to the browser or committed to version control.
- **NFR-02 (Performance):** Frontend response rendering under 100ms; backend API request handling with a 25-30 second timeout boundary.
- **NFR-03 (Usability & Responsiveness):** Clean academic aesthetic, readable typography (Inter font), responsive layout adapting to screen widths from 360px to 4K displays.
- **NFR-04 (Reliability):** 100% graceful degradation; no unhandled backend crashes on malformed requests or external API downtime.

---

## 11. Hardware and Software Requirements

### Minimum Hardware Requirements
- **Processor:** Intel Core i3 / AMD Ryzen 3 or higher.
- **Memory (RAM):** 4 GB RAM (8 GB recommended for development).
- **Storage:** 500 MB free hard disk space.
- **Network:** Standard broadband internet connection (for live AI mode).

### Software Requirements
- **Operating System:** Windows 10/11, macOS, or Linux.
- **Runtime Environments:** Python 3.10+ (tested on Python 3.14) and Node.js v18+ (tested on v24.20.0).
- **Package Managers:** `pip` (Python) and `npm` (Node.js).
- **IDE:** Visual Studio Code.
- **Web Browser:** Google Chrome, Microsoft Edge, or Mozilla Firefox.

---

## 12. Technology Stack and Justification

```mermaid
graph TD
    subgraph Client ["Frontend (Client Tier)"]
        React["React 18"]
        Vite["Vite Build Tool"]
        CSS["Modern Vanilla CSS (Custom Design System)"]
    end

    subgraph Server ["Backend (Application Tier)"]
        Flask["Python Flask 3.1"]
        FlaskCors["Flask-CORS"]
        PyDotEnv["python-dotenv"]
        Requests["Python Requests"]
    end

    subgraph External ["External Services Tier"]
        Gemini["Google Gemini 1.5 Flash LLM API"]
        DemoEngine["Built-in Fallback Demo Engine"]
    end

    Client -->|HTTP / JSON via REST| Server
    Server -->|Secure HTTPS REST Call| Gemini
    Server -.->|Automatic Fallback| DemoEngine
```

### Technology Justifications:
- **React with Vite:** Vite provides sub-second hot-module reloading and rapid production builds. React's component state model enables smooth interactivity for quizzes and flashcards without page refreshes.
- **Python with Flask:** Python is the de-facto standard in artificial intelligence. Flask is lightweight, beginner-friendly, and imposes minimal overhead compared to heavy frameworks like Django.
- **Google Gemini API:** Offers generous free-tier access for students and developers, rapid inference speeds, and reliable JSON schema generation.
- **python-dotenv:** Ensures complete separation of configuration from code, preventing credential leaks.

---

## 13. System Architecture Diagram

```mermaid
flowchart TD
    User([Student / User]) <-->|Interacts via Browser| UI[React UI / Single Page App]
    
    subgraph FrontendApp ["Frontend Application (Port 5173)"]
        UI --> Router[View Controller / Tabs]
        Router --> ChatComp[Chat View]
        Router --> ExplainComp[Explain View]
        Router --> SummaryComp[Summarize View]
        Router --> QuizComp[Quiz View]
        Router --> FlashComp[Flashcards View]
        
        ChatComp --> ApiService[api.js Client Module]
        ExplainComp --> ApiService
        SummaryComp --> ApiService
        QuizComp --> ApiService
        FlashComp --> ApiService
    end

    ApiService <-->|HTTP REST / JSON Requests| FlaskApp[Flask Backend Server (Port 5000)]

    subgraph BackendApp ["Backend Application (Port 5000)"]
        FlaskApp --> AuthCheck[Config & CORS Middleware]
        AuthCheck --> Endpoints{Route Handler}
        
        Endpoints -->|/api/chat| ChatHandler[Chat Service]
        Endpoints -->|/api/explain| ExplainHandler[Explain Service]
        Endpoints -->|/api/summarize| SummarizeHandler[Summary Service]
        Endpoints -->|/api/quiz| QuizHandler[Quiz Service]
        Endpoints -->|/api/flashcards| FlashHandler[Flashcards Service]
        
        ChatHandler --> AIService[ai_service.py Orchestrator]
        ExplainHandler --> AIService
        SummarizeHandler --> AIService
        QuizHandler --> AIService
        FlashHandler --> AIService
        
        AIService --> KeyDecision{API Key Present & Valid?}
        KeyDecision -->|Yes| GeminiAPI[Google Gemini LLM Endpoint]
        KeyDecision -->|No / Offline| DemoEngine[Rule-based Educational Fallback]
    end
```

---

## 14. Data Flow Diagram (DFD)

### Level 0 DFD (Context Level)

```mermaid
flowchart LR
    Student([Student]) <-->|Questions, Notes, Quiz Answers| StudyMate[StudyMate AI System]
    StudyMate <-->|Prompts & Structured JSON Responses| Gemini([Google Gemini AI Cloud])
```

### Level 1 DFD (Detailed Processing)

```mermaid
flowchart TD
    Student([Student]) -->|Enters Query / Notes / Topic| InputValidation[1.0 Validate & Sanitize Input]
    InputValidation -->|Valid Payload| RouteDispatcher[2.0 Dispatch to Endpoint Controller]
    
    RouteDispatcher -->|Chat Prompt| PromptBuilder[3.0 Format Pedagogical Prompt & Context]
    RouteDispatcher -->|Topic & Level| PromptBuilder
    RouteDispatcher -->|Study Notes| PromptBuilder
    
    PromptBuilder --> APICheck{4.0 API Connection Available?}
    APICheck -->|Yes| RemoteLLM[5.0 Execute HTTPS Gemini Request]
    APICheck -->|No / Rate Limited| LocalDemo[6.0 Generate Structured Demo Data]
    
    RemoteLLM --> JSONParser[7.0 Clean Markdown Fences & Validate JSON]
    LocalDemo --> JSONParser
    
    JSONParser --> ResponseFormatter[8.0 Format REST JSON Response]
    ResponseFormatter -->|Rendered Cards, Bubbles & Quizzes| Student
```

---

## 15. Use-Case Diagram

```mermaid
flowchart LR
    Student([Student])

    subgraph UseCases ["StudyMate AI System Boundaries"]
        UC1((Ask Academic Doubt in Chat))
        UC2((Request Concept Explanation))
        UC3((Select Explanation Depth))
        UC4((Summarize Study Notes))
        UC5((Generate Practice Quiz))
        UC6((Submit Quiz & View Score))
        UC7((Practice With Flashcards))
        UC8((Flip & Navigate Cards))
        UC9((Switch to Demo Fallback))
    end

    Student --> UC1
    Student --> UC2
    Student --> UC3
    Student --> UC4
    Student --> UC5
    Student --> UC6
    Student --> UC7
    Student --> UC8
    
    UC1 -.-> UC9
    UC2 -.-> UC9
    UC4 -.-> UC9
    UC5 -.-> UC9
    UC7 -.-> UC9
```

---

## 16. Module Descriptions

### Module 1: Chat Assistant Module
- **Purpose:** Manages continuous conversational dialogue.
- **Features:** Keeps a sliding window of recent conversation history (last 6 messages) to maintain context without token explosion. Formats markdown, handles user typing indicators, and supports quick question resets.

### Module 2: Concept Explainer Module
- **Purpose:** Dissects academic topics into 4 intuitive pedagogical dimensions.
- **Features:** Accepts a user-selected difficulty tier (`beginner`, `intermediate`, `advanced`) and generates: (1) Core definition, (2) Step-by-step logic, (3) Real-world analogy or code snippet, and (4) Quick recap.

### Module 3: Notes Summarizer Module
- **Purpose:** Converts unstructured lecture notes into high-yield revision material.
- **Features:** Extracts a cohesive executive summary, four vital bullet points, a key terms glossary with definitions, and an exam preparation checklist.

### Module 4: Practice Quiz Module
- **Purpose:** Delivers formative knowledge assessment.
- **Features:** Generates 4-option multiple-choice questions with server-stored correct indices. Conceals answers until the user interacts, highlights correct (green) and incorrect (red) choices, reveals explanations, and tallies dynamic scores.

### Module 5: Flashcard Study Module
- **Purpose:** Implements active-recall memorization.
- **Features:** Generates discrete question/concept cards with interactive 3D flip animation to reveal the answer, alongside sequential navigation controls (Next, Prev, Flip).

### Module 6: Backend Security & AI Service Orchestrator
- **Purpose:** Mediates between client requests and external AI APIs.
- **Features:** Validates lengths, manages JSON repair algorithms, handles timeouts, and guarantees zero server crashes by supplying curated offline fallback data.

---

## 17. API Design

| Endpoint | Method | Input Parameters | Output Response Structure | Status Codes |
| :--- | :--- | :--- | :--- | :--- |
| `/api/health` | `GET` | None | `{ status: "healthy", service: "...", ai_mode: "live"\|"demo" }` | `200` |
| `/api/chat` | `POST` | `{ message: string, history?: array }` | `{ reply: string, is_demo: boolean }` | `200`, `400`, `500` |
| `/api/explain` | `POST` | `{ topic: string, level: string }` | `{ topic, level, definition, step_by_step, practical_example, recap, is_demo }` | `200`, `400`, `500` |
| `/api/summarize` | `POST` | `{ notes: string }` | `{ concise_summary, important_points, key_terms, quick_revision_list, is_demo }` | `200`, `400`, `500` |
| `/api/quiz` | `POST` | `{ topic: string, count?: number }` | `{ topic, questions: [{ id, question, options, correct_index, explanation }], is_demo }` | `200`, `400`, `500` |
| `/api/flashcards` | `POST` | `{ topic_or_notes: string, count?: number }` | `{ topic_or_notes, cards: [{ id, front, back }], is_demo }` | `200`, `400`, `500` |

---

## 18. Implementation Details

- **Secure Environment Management:** Configuration is externalized via `python-dotenv`. The server checks for `GEMINI_API_KEY`. If undefined or set to default placeholders, the backend switches into demonstration mode without throwing runtime errors.
- **Robust JSON Sanitization:** LLMs occasionally wrap structured output in markdown syntax (````json ... ````). The `clean_json_text()` function uses regular expressions to strip fences and sanitize strings prior to `json.loads()`.
- **CORS Protection:** Using `Flask-CORS`, access is constrained to local development origins (`http://localhost:5173` and `http://127.0.0.1:5173`).
- **Sliding History Buffer:** Rather than appending infinite tokens, the chat service preserves only the recent 6 message turns, keeping latency and token costs minimal.

---

## 19. Test Plan and Test Results

### Automated Backend Tests (Executed via pytest)

| Test ID | Test Case Description | Input Tested | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Verify health check endpoint | `GET /api/health` | HTTP 200 with `status: "healthy"` | HTTP 200, `status: "healthy"` | **PASS** |
| **TC-02** | Validate empty chat input rejection | `POST /api/chat` with `{"message": "   "}` | HTTP 400 with descriptive error | HTTP 400, `error: "Message cannot be empty."` | **PASS** |
| **TC-03** | Verify valid chat reply generation | `POST /api/chat` with `"Explain recursion"` | HTTP 200 with non-empty `reply` string | HTTP 200 with formatted educational reply | **PASS** |
| **TC-04** | Verify concept explanation structure | `POST /api/explain` with `"Binary Search Trees"` | HTTP 200 with definition, steps, example, recap | HTTP 200 with all 4 required schema keys | **PASS** |
| **TC-05** | Validate short notes rejection in summarizer | `POST /api/summarize` with `"Too short"` | HTTP 400 with minimum character error | HTTP 400, length validation caught | **PASS** |
| **TC-06** | Verify study notes summarizer output | `POST /api/summarize` with valid notes | HTTP 200 with summary, points, terms, checklist | HTTP 200 with structured sections | **PASS** |
| **TC-07** | Verify practice quiz structure & options | `POST /api/quiz` with `"Computer Networks"` | HTTP 200 with 4 options per question & valid index | HTTP 200 with 4 options and valid `correct_index` | **PASS** |
| **TC-08** | Verify flashcard front/back generation | `POST /api/flashcards` with `"OOP"` | HTTP 200 with cards containing `front` and `back` | HTTP 200 with valid flashcard deck | **PASS** |
| **TC-09** | Verify 404 handler for invalid routes | `GET /api/unknown_route` | HTTP 404 with JSON error message | HTTP 404, clean JSON response | **PASS** |

---

## 20. Advantages and Limitations

### Advantages
1. **Curriculum Focused:** Designed explicitly for university engineering learners rather than general casual banter.
2. **Pedagogical Scaffolding:** Emphasizes understanding definitions, steps, and analogies before looking at answers.
3. **High Fault Tolerance:** Seamless fallback ensures that presentations and evaluations never fail due to API outages or missing keys.
4. **Zero Key Exposure:** Secure architecture isolates third-party credentials from client-side inspection.

### Limitations
1. **Session Scope:** Chat history is currently preserved for the active browser session; persistence across browser restarts requires local storage or database integration.
2. **Text-Centric:** Mathematical equations and diagrammatic workflows are rendered via text and markdown rather than compiled vector graphics.

---

## 21. Privacy and Security Considerations

1. **Zero Secret Leakage:** The React frontend contains zero secret keys or environment credentials.
2. **Minimal Data Collection:** No personal identification numbers, student passwords, or email addresses are stored or collected.
3. **CORS Boundary Enforcement:** Cross-Origin Resource Sharing is locked down to local development hosts to prevent unauthorized cross-site scripting attacks.
4. **Input Size Bounds:** Hard character limits (300 chars for topics, 3000 for chat, 10,000 for notes) prevent denial-of-service token attacks.

---

## 22. Future Enhancements

1. **Database Integration:** Incorporate SQLite or PostgreSQL to allow students to bookmark favorite flashcard decks and save generated summaries.
2. **PDF / OCR Ingestion:** Enable drag-and-drop ingestion of lecture slides and handwritten notes using OCR.
3. **LaTeX MathJax Rendering:** Integrate full LaTeX mathematical rendering for advanced physics and discrete mathematics formulas.
4. **Speech-to-Text Support:** Provide voice query inputs for accessibility.

---

## 23. Conclusion

StudyMate AI demonstrates the practical realization of an intelligent, student-centric academic assistant. By combining a modern, reactive user interface in React with a robust, secure Flask backend and state-of-the-art Generative AI models, the project fulfills all objectives of a comprehensive Computer Science and Engineering capstone assignment. Its structured approach to conceptual breakdown, automated testing, active-recall quizzes, and dependable fallback resilience proves that generative AI can be transformed into an impactful, pedagogical tool.

---

## 24. References

1. **Flask Documentation (v3.1):** Pallets Projects. *Flask: A lightweight WSGI web application framework.* https://flask.palletsprojects.com/
2. **React Documentation (v18):** Meta Platforms, Inc. *React: The library for web and native user interfaces.* https://react.dev/
3. **Vite Documentation (v5):** Evan You & Vite Contributors. *Next Generation Frontend Tooling.* https://vitejs.dev/
4. **Google Gemini API Documentation:** Google DeepMind. *Google AI Studio and Gemini API REST Reference.* https://ai.google.dev/docs
5. **Python-dotenv:** Saurabh Kumar. *Read key-value pairs from a .env file and set them as environment variables.* https://github.com/theskumar/python-dotenv
6. **Pytest Framework:** Holger Krekel and pytest development team. *pytest: simple powerful testing with Python.* https://docs.pytest.org/
