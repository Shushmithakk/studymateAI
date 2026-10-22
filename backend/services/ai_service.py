import os
import json
import re
import requests

SYSTEM_INSTRUCTION = (
    "You are StudyMate AI, a patient, encouraging, and highly knowledgeable educational tutor. "
    "Your mission is to help students understand challenging academic concepts deeply and clearly. "
    "Guidelines:\n"
    "- Explain concepts using accessible, structured language with clear headings and bullet points.\n"
    "- Adapt explanations according to the user's requested level (beginner, intermediate, advanced).\n"
    "- Use relatable real-world analogies and concrete code/examples where helpful.\n"
    "- Encourage active problem-solving and conceptual understanding rather than rote answers.\n"
    "- If you are uncertain about a fact or context is missing, honestly admit it rather than inventing information.\n"
    "- Remind students gently that AI can occasionally make mistakes and they should verify key formulas or exam specifics."
)

def get_api_key():
    """Retrieve API key from environment variable."""
    return os.getenv("GEMINI_API_KEY", "").strip()

def verify_and_save_api_key(new_key):
    """
    Validates a newly provided Gemini API key by making a test request.
    If valid, persists it to backend/.env and updates os.environ.
    Returns (success: bool, message: str)
    """
    cleaned_key = new_key.strip()
    if not cleaned_key:
        return False, "API key cannot be empty."

    models_to_test = [get_model(), "gemini-3.5-flash", "gemini-3.5-flash-lite"]
    seen = set()
    models_to_test = [m for m in models_to_test if not (m in seen or seen.add(m))]

    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": "Ping test"}]}],
        "generationConfig": {"maxOutputTokens": 10}
    }

    last_error = ""
    for test_model in models_to_test:
        test_url = f"https://generativelanguage.googleapis.com/v1beta/models/{test_model}:generateContent?key={cleaned_key}"
        try:
            res = requests.post(test_url, headers=headers, json=payload, timeout=12)
            if res.status_code == 200:
                # Key is valid! Update os.environ
                os.environ["GEMINI_API_KEY"] = cleaned_key
                os.environ["GEMINI_MODEL"] = test_model
                # Persist to .env file
                env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
                env_lines = []
                key_written = False
                model_written = False
                if os.path.exists(env_path):
                    with open(env_path, "r", encoding="utf-8") as f:
                        for line in f:
                            if line.startswith("GEMINI_API_KEY="):
                                env_lines.append(f"GEMINI_API_KEY={cleaned_key}\n")
                                key_written = True
                            elif line.startswith("GEMINI_MODEL="):
                                env_lines.append(f"GEMINI_MODEL={test_model}\n")
                                model_written = True
                            else:
                                env_lines.append(line)
                if not key_written:
                    env_lines.append(f"GEMINI_API_KEY={cleaned_key}\n")
                if not model_written:
                    env_lines.append(f"GEMINI_MODEL={test_model}\n")

                with open(env_path, "w", encoding="utf-8") as f:
                    f.writelines(env_lines)

                return True, f"Gemini API Key verified and saved successfully! Connected to {test_model}."
            elif res.status_code == 404:
                last_error = f"Model {test_model} not supported for this key."
                continue
            elif res.status_code == 400:
                return False, "Invalid API Key format. Please copy the complete key from Google AI Studio."
            elif res.status_code == 403:
                return False, "Google Gemini API rejected this key (403 Forbidden). Please check if Gemini API is enabled in your Google AI Studio account."
            elif res.status_code == 429:
                return False, "Gemini API rate limit reached. Your key may have hit quota limits."
            else:
                last_error = f"Gemini API returned HTTP {res.status_code}: {res.text}"
        except requests.exceptions.Timeout:
            return False, "Verification timed out. Check your internet connection."
        except requests.exceptions.ConnectionError:
            return False, "Could not connect to Google API servers. Check your network or firewall."
        except Exception as e:
            return False, f"Error verifying key: {str(e)}"

    return False, last_error or "Could not verify API key with Google servers."


def get_model():
    """Retrieve model name from environment variable, default to gemini-3.5-flash."""
    return os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip()

def clean_json_text(raw_text):
    """
    Strips markdown code blocks (```json ... ```) or whitespace from LLM response
    and extracts valid JSON string.
    """
    text = raw_text.strip()
    # Check for markdown code fences
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, re.IGNORECASE)
    if match:
        text = match.group(1).strip()
    return text

def call_gemini_api(prompt, system_prompt=SYSTEM_INSTRUCTION, json_mode=False):
    """
    Direct REST call to Google Gemini generateContent API.
    Supports automatic model fallback between gemini-3.5-flash and gemini-3.5-flash-lite.
    Returns (success: bool, result_or_error: dict|str, is_demo: bool)
    """
    api_key = get_api_key()
    if not api_key or api_key == "your_gemini_api_key_here":
        return False, "NO_API_KEY", True

    candidate_models = [get_model(), "gemini-3.5-flash", "gemini-3.5-flash-lite"]
    # Remove duplicates while preserving order
    seen = set()
    models_to_try = [m for m in candidate_models if not (m in seen or seen.add(m))]

    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "systemInstruction": {
            "parts": [
                {"text": system_prompt}
            ]
        },
        "generationConfig": {
            "temperature": 0.4 if json_mode else 0.7,
            "maxOutputTokens": 2048,
        }
    }

    if json_mode:
        payload["generationConfig"]["responseMimeType"] = "application/json"

    last_error = ""
    for model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=25)
            if response.status_code == 200:
                data = response.json()
                candidates = data.get("candidates", [])
                if candidates and "content" in candidates[0] and "parts" in candidates[0]["content"]:
                    reply_text = candidates[0]["content"]["parts"][0].get("text", "")
                    return True, reply_text, False
                return False, "Empty or unexpected response structure from Gemini API.", False
            elif response.status_code == 404:
                # Model not found, try next candidate model
                last_error = f"Model {model} not found."
                continue
            elif response.status_code == 429:
                return False, "Gemini API rate limit exceeded. Please wait a moment or check your quota.", False
            elif response.status_code == 400:
                error_msg = response.json().get("error", {}).get("message", "Invalid request parameter.")
                return False, f"Gemini API Bad Request (400): {error_msg}", False
            elif response.status_code == 403:
                return False, "Gemini API Key is invalid or unauthorized. Please verify your GEMINI_API_KEY in backend/.env.", False
            else:
                last_error = f"Gemini API returned HTTP status {response.status_code}: {response.text}"
        except requests.exceptions.Timeout:
            return False, "The request to Gemini API timed out after 25 seconds. Please try again.", False
        except requests.exceptions.ConnectionError:
            return False, "Failed to connect to the Gemini API. Please check your internet connection.", False
        except Exception as e:
            return False, f"Unexpected error while calling Gemini API: {str(e)}", False

    return False, last_error or "Failed to generate response from Gemini API.", False

# ==========================================
# RULE-BASED EDUCATIONAL DEMO / FALLBACK
# ==========================================

DEMO_DISCLAIMER = "Notice: Running in Simulated Demonstration Mode (Offline / No API Key configured). Add your GEMINI_API_KEY in backend/.env for real-time generative AI."

def generate_demo_chat(message):
    msg_lower = message.lower()
    if "recursion" in msg_lower:
        content = (
            "### What is Recursion?\n\n"
            "**Recursion** is a programming technique where a function solves a problem by calling a smaller instance of itself.\n\n"
            "#### Key Components:\n"
            "1. **Base Case**: The condition that terminates recursion (prevents infinite loop).\n"
            "2. **Recursive Case**: The logic where the function calls itself with a reduced subproblem.\n\n"
            "```python\ndef factorial(n):\n    if n <= 1: # Base Case\n        return 1\n    return n * factorial(n - 1) # Recursive Case\n```\n\n"
            "#### Practical Analogy:\n"
            "Think of Russian nesting dolls (Matryoshka). You open each doll until you reach the smallest solid doll (base case), then put them all back together!"
        )
    elif "normalization" in msg_lower or "database" in msg_lower:
        content = (
            "### Database Normalization\n\n"
            "**Normalization** is the process of organizing database tables to reduce data redundancy and improve data integrity.\n\n"
            "- **1NF (First Normal Form)**: Atomic values, unique column names, no repeating groups.\n"
            "- **2NF**: In 1NF and all non-key attributes are fully functionally dependent on the primary key (no partial dependencies).\n"
            "- **3NF**: In 2NF and no transitive dependencies (non-key attributes depend only on the primary key).\n"
            "- **BCNF**: Stricter version of 3NF where every determinant must be a candidate key.\n\n"
            "*Tip: Normalization makes data insertion and updating safer, while denormalization is sometimes used in analytics for read speed.*"
        )
    elif "network" in msg_lower or "osi" in msg_lower:
        content = (
            "### The 7 Layers of the OSI Model\n\n"
            "A mnemonic to remember from top to bottom is: **'All People Seem To Need Data Processing'**\n\n"
            "1. **Application Layer (Layer 7)**: User interface, HTTP, DNS, FTP.\n"
            "2. **Presentation Layer (Layer 6)**: Data encryption, compression, formatting (SSL/TLS).\n"
            "3. **Session Layer (Layer 5)**: Establishes, manages, and terminates sessions.\n"
            "4. **Transport Layer (Layer 4)**: End-to-end delivery, reliability (TCP, UDP).\n"
            "5. **Network Layer (Layer 3)**: Routing packets, logical addressing (IP, Routers).\n"
            "6. **Data Link Layer (Layer 2)**: Framing, MAC addressing, error checking (Switches).\n"
            "7. **Physical Layer (Layer 1)**: Bits transmission via physical media (Cables, Wi-Fi)."
        )
    elif "operating system" in msg_lower or "os" in msg_lower or "deadlock" in msg_lower:
        content = (
            "### Operating Systems: Deadlock & Prevention\n\n"
            "A **deadlock** occurs when a set of concurrent processes are blocked because each process is holding a resource and waiting for another resource held by another process.\n\n"
            "#### The 4 Coffman Conditions for Deadlock:\n"
            "1. **Mutual Exclusion**: Resources cannot be shared simultaneously.\n"
            "2. **Hold and Wait**: A process holds at least one resource and waits for others.\n"
            "3. **No Preemption**: Resources cannot be forcibly taken from a process.\n"
            "4. **Circular Wait**: A closed chain of processes exists where each process waits for a resource held by the next.\n\n"
            "*To prevent deadlock, the OS invalidates at least one of these four conditions.*"
        )
    else:
        content = (
            f"### Study Guidance on '{message}'\n\n"
            f"Thank you for asking about **{message}**! As your study mentor, here is how we can break this down:\n\n"
            "1. **Core Concept**: Begin by identifying the fundamental definition and the specific problem this concept solves.\n"
            "2. **Key Principles**: Break down the topic into 2 to 3 main sub-components or underlying rules.\n"
            "3. **Real-world Application**: Connect this concept to practical applications in computer science or everyday software engineering.\n"
            "4. **Exam Tip**: Practice drawing the corresponding block diagram or writing a concise pseudo-code example.\n\n"
            "Try using the dedicated **Explain Concept**, **Summarize**, **Quiz**, or **Flashcard** tabs on the left sidebar for structured breakdowns!"
        )

    return {
        "reply": content,
        "is_demo": True,
        "demo_disclaimer": DEMO_DISCLAIMER
    }

def generate_demo_explain(topic, level="beginner"):
    level = level.lower()
    return {
        "topic": topic,
        "level": level,
        "definition": f"At a {level} level, '{topic}' is a foundational concept in computing designed to solve structured problems efficiently through organized rules and algorithms.",
        "step_by_step": [
            f"Step 1: Understand the objective — Identify the core input, processing, and output involved in {topic}.",
            "Step 2: Break down the logic — Decompose the main process into manageable, logical sub-steps.",
            "Step 3: Analyze constraints — Check edge cases, space/time complexity, and operational bounds.",
            "Step 4: Implementation — Formulate the pseudo-code or architectural blueprint."
        ],
        "practical_example": f"Imagine managing a library checkout system. Using {topic}, you can catalog items systematically, ensure fast lookups, and avoid redundant or conflicting records.",
        "recap": f"Remember: Master the basic definition first, trace a small dry run by hand, and apply {topic} to concrete problems to solidify your understanding.",
        "is_demo": True,
        "demo_disclaimer": DEMO_DISCLAIMER
    }

def generate_demo_summary(notes):
    first_line = notes.strip().split("\n")[0][:60]
    return {
        "concise_summary": f"This study material covers key computing concepts beginning with '{first_line}...', emphasizing structural principles, standard workflows, and core operational trade-offs.",
        "important_points": [
            "Clear understanding of foundational definitions and system architecture.",
            "Identification of primary inputs, processing steps, and intended outputs.",
            "Key trade-offs between computational performance, storage overhead, and complexity.",
            "Application of standard design patterns and best engineering practices."
        ],
        "key_terms": [
            {"term": "Abstraction", "definition": "Hiding internal implementation details while exposing only necessary interfaces."},
            {"term": "Throughput", "definition": "The rate at which a system processes work items per unit of time."},
            {"term": "Latency", "definition": "The time delay between a request initiation and its completed response."}
        ],
        "quick_revision_list": [
            "Review definitions of all primary components before your test.",
            "Memorize the standard formulas, Big-O metrics, or layer protocols.",
            "Practice explaining the step-by-step workflow out loud without looking at notes."
        ],
        "is_demo": True,
        "demo_disclaimer": DEMO_DISCLAIMER
    }

def generate_demo_quiz(topic, count=4):
    sample_questions = [
        {
            "id": 1,
            "question": f"Which of the following best characterizes the primary goal of studying '{topic}'?",
            "options": [
                f"To structure and optimize solutions related to {topic}",
                "To eliminate the need for memory management completely",
                "To replace all software architecture with hardware",
                "To bypass operating system security protocols"
            ],
            "correct_index": 0,
            "explanation": f"The primary goal of studying {topic} is to understand how to design efficient, reliable, and scalable computational solutions."
        },
        {
            "id": 2,
            "question": "What is the typical time complexity of binary search on a sorted array of size N?",
            "options": [
                "O(N^2)",
                "O(log N)",
                "O(N)",
                "O(1)"
            ],
            "correct_index": 1,
            "explanation": "Binary search repeatedly divides the search interval in half, yielding O(log N) logarithmic time complexity."
        },
        {
            "id": 3,
            "question": "Which protocol works at the Transport layer of the OSI model and guarantees reliable, ordered delivery?",
            "options": [
                "UDP",
                "IP",
                "TCP",
                "HTTP"
            ],
            "correct_index": 2,
            "explanation": "TCP (Transmission Control Protocol) is connection-oriented, performing three-way handshakes and retransmissions to guarantee reliability."
        },
        {
            "id": 4,
            "question": "What is a primary advantage of modular system design?",
            "options": [
                "Increases global variable dependency",
                "Allows independent testing, maintainability, and code reuse",
                "Slows down software compile times intentionally",
                "Guarantees zero power consumption on CPU"
            ],
            "correct_index": 1,
            "explanation": "Modular design decouples complex systems into self-contained units, making development, testing, and debugging significantly easier."
        }
    ]
    return {
        "topic": topic,
        "questions": sample_questions[:count],
        "is_demo": True,
        "demo_disclaimer": DEMO_DISCLAIMER
    }

def generate_demo_flashcards(topic_or_notes, count=5):
    sample_cards = [
        {
            "id": 1,
            "front": f"What is the fundamental purpose of {topic_or_notes}?",
            "back": f"It provides a structured methodology to analyze, design, and implement computational solutions for {topic_or_notes}."
        },
        {
            "id": 2,
            "front": "What is the difference between a Process and a Thread?",
            "back": "A Process is an independent executing program with its own memory address space; a Thread is a lightweight sub-unit of execution within a process sharing the same address space."
        },
        {
            "id": 3,
            "front": "What does ACID stand for in Database Transactions?",
            "back": "Atomicity, Consistency, Isolation, and Durability."
        },
        {
            "id": 4,
            "front": "What is the Base Case in a recursive algorithm?",
            "back": "The terminating condition that returns a value directly without making further recursive calls, preventing infinite recursion."
        },
        {
            "id": 5,
            "front": "What is Polymorphism in Object-Oriented Programming?",
            "back": "The ability of different objects to respond to the same message or method call in their own specific way (e.g. method overriding and overloading)."
        }
    ]
    return {
        "topic_or_notes": topic_or_notes,
        "cards": sample_cards[:count],
        "is_demo": True,
        "demo_disclaimer": DEMO_DISCLAIMER
    }

# ==========================================
# PUBLIC API METHODS
# ==========================================

def explain_concept(topic, level="beginner"):
    """Explains an academic concept at beginner, intermediate, or advanced level."""
    prompt = f"""
Explain the concept: "{topic}"
Difficulty Level: {level}

Please respond ONLY with a valid JSON object matching this exact schema:
{{
  "topic": "{topic}",
  "level": "{level}",
  "definition": "A clear, accessible definition adapted to the {level} level.",
  "step_by_step": [
    "Step 1: ...",
    "Step 2: ...",
    "Step 3: ...",
    "Step 4: ..."
  ],
  "practical_example": "A concrete, relatable real-world analogy or code/math example.",
  "recap": "A punchy 1-2 sentence recap highlighting the main takeaway."
}}
"""
    success, reply, is_demo = call_gemini_api(prompt, json_mode=True)
    if not success:
        if is_demo:
            return generate_demo_explain(topic, level)
        # If API failed for quota/auth reasons, gracefully provide fallback
        demo_res = generate_demo_explain(topic, level)
        demo_res["api_error"] = str(reply)
        return demo_res

    try:
        cleaned = clean_json_text(reply)
        data = json.loads(cleaned)
        # Validate required fields
        if not all(k in data for k in ("definition", "step_by_step", "practical_example", "recap")):
            return generate_demo_explain(topic, level)
        data["is_demo"] = False
        return data
    except Exception:
        return generate_demo_explain(topic, level)

def summarize_notes(notes):
    """Summarizes user-provided study notes."""
    prompt = f"""
Analyze the following student study notes and provide a structured study summary:

STUDY NOTES:
{notes[:4000]}

Please respond ONLY with a valid JSON object matching this exact schema:
{{
  "concise_summary": "A 2-4 sentence cohesive summary of the text.",
  "important_points": [
    "Key bullet point 1",
    "Key bullet point 2",
    "Key bullet point 3",
    "Key bullet point 4"
  ],
  "key_terms": [
    {{"term": "Term Name", "definition": "Clear concise definition"}},
    {{"term": "Term Name", "definition": "Clear concise definition"}},
    {{"term": "Term Name", "definition": "Clear concise definition"}}
  ],
  "quick_revision_list": [
    "Exam checklist item 1",
    "Exam checklist item 2",
    "Exam checklist item 3"
  ]
}}
"""
    success, reply, is_demo = call_gemini_api(prompt, json_mode=True)
    if not success:
        if is_demo:
            return generate_demo_summary(notes)
        demo_res = generate_demo_summary(notes)
        demo_res["api_error"] = str(reply)
        return demo_res

    try:
        cleaned = clean_json_text(reply)
        data = json.loads(cleaned)
        if not all(k in data for k in ("concise_summary", "important_points", "key_terms", "quick_revision_list")):
            return generate_demo_summary(notes)
        data["is_demo"] = False
        return data
    except Exception:
        return generate_demo_summary(notes)

def generate_quiz(topic, count=4):
    """Generates multiple choice practice questions for a topic."""
    prompt = f"""
Generate an educational practice quiz with {count} multiple choice questions on the topic: "{topic}".
Each question MUST have exactly 4 options.
DO NOT reveal the answer in the question text.
correct_index MUST be an integer between 0 and 3 indicating the index of the correct answer in the options array.

Please respond ONLY with a valid JSON object matching this exact schema:
{{
  "topic": "{topic}",
  "questions": [
    {{
      "id": 1,
      "question": "Question text here?",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "correct_index": 0,
      "explanation": "Brief explanation of why this answer is correct."
    }}
  ]
}}
"""
    success, reply, is_demo = call_gemini_api(prompt, json_mode=True)
    if not success:
        if is_demo:
            return generate_demo_quiz(topic, count)
        demo_res = generate_demo_quiz(topic, count)
        demo_res["api_error"] = str(reply)
        return demo_res

    try:
        cleaned = clean_json_text(reply)
        data = json.loads(cleaned)
        questions = data.get("questions", [])
        if not questions or not isinstance(questions, list):
            return generate_demo_quiz(topic, count)
        # Validate question structure
        for q in questions:
            if not all(k in q for k in ("question", "options", "correct_index", "explanation")):
                return generate_demo_quiz(topic, count)
            if not isinstance(q["options"], list) or len(q["options"]) != 4:
                return generate_demo_quiz(topic, count)
        data["is_demo"] = False
        return data
    except Exception:
        return generate_demo_quiz(topic, count)

def generate_flashcards(topic_or_notes, count=5):
    """Generates question/answer flashcards from a topic or pasted notes."""
    prompt = f"""
Generate {count} educational study flashcards based on the following subject/material:
"{topic_or_notes[:3000]}"

Front of card: A focused, clear question, problem, or term.
Back of card: A concise, accurate explanation or answer that a student can memorize.

Please respond ONLY with a valid JSON object matching this exact schema:
{{
  "topic_or_notes": "{topic_or_notes[:60]}",
  "cards": [
    {{
      "id": 1,
      "front": "Question or Key Concept?",
      "back": "Concise answer or explanation."
    }}
  ]
}}
"""
    success, reply, is_demo = call_gemini_api(prompt, json_mode=True)
    if not success:
        if is_demo:
            return generate_demo_flashcards(topic_or_notes, count)
        demo_res = generate_demo_flashcards(topic_or_notes, count)
        demo_res["api_error"] = str(reply)
        return demo_res

    try:
        cleaned = clean_json_text(reply)
        data = json.loads(cleaned)
        cards = data.get("cards", [])
        if not cards or not isinstance(cards, list):
            return generate_demo_flashcards(topic_or_notes, count)
        for c in cards:
            if not all(k in c for k in ("front", "back")):
                return generate_demo_flashcards(topic_or_notes, count)
        data["is_demo"] = False
        return data
    except Exception:
        return generate_demo_flashcards(topic_or_notes, count)

def chat_response(message, history=None):
    """
    Handles interactive chat conversation.
    Limits conversation history to last 6 messages to avoid unbounded token growth.
    """
    if history is None:
        history = []

    # Limit history to recent messages
    recent_history = history[-6:]
    history_context = ""
    if recent_history:
        history_context = "Conversation context so far:\n"
        for item in recent_history:
            sender = "Student" if item.get("sender") == "user" else "Tutor"
            history_context += f"{sender}: {item.get('text', '')}\n"
        history_context += "\n"

    prompt = f"""{history_context}Student's current message:
"{message}"

Provide a patient, structured, helpful educational response.
"""
    success, reply, is_demo = call_gemini_api(prompt, json_mode=False)
    if not success:
        if is_demo:
            return generate_demo_chat(message)
        demo_res = generate_demo_chat(message)
        demo_res["api_error"] = str(reply)
        return demo_res

    return {
        "reply": reply,
        "is_demo": False
    }
