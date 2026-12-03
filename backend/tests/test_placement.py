import itertools
import json
import math
import re

import pytest

from conftest import FakeResponse, gemini_ok
from services import aptitude, coding, placement, ai_service


# ---------------------------------------------------------------- aptitude

@pytest.mark.parametrize("category", ["quant", "logical", "verbal", "mixed"])
def test_aptitude_questions_are_well_formed(category):
    for seed in range(60):
        for q in aptitude.generate(category, 10, seed):
            assert len(q["options"]) == 4 and len(set(q["options"])) == 4
            assert 0 <= q["correct_index"] <= 3
            assert q["question"] and q["explanation"]


def test_aptitude_is_deterministic_for_a_seed_and_unique_within_a_set():
    a, b = aptitude.generate("mixed", 8, 42), aptitude.generate("mixed", 8, 42)
    assert a == b
    assert len({q["question"] for q in a}) == 8


def test_aptitude_answers_match_independent_calculation():
    """Re-derive answers from the question text with separate code."""
    checked = 0
    for seed in range(300):
        for q in aptitude.generate("quant", 14, seed):
            answer = q["options"][q["correct_index"]]
            text = q["question"]
            if m := re.fullmatch(r"What is (\d+)% of (\d+)\?", text):
                assert float(answer) == int(m[1]) * int(m[2]) / 100
                checked += 1
            elif m := re.search(r"A can finish a job in (\d+) days and B can finish it in (\d+) days", text):
                x, y = int(m[1]), int(m[2])
                assert math.isclose(1 / (1 / x + 1 / y), int(answer.split()[0]))
                checked += 1
            elif m := re.search(r"Two fair dice .* sum is (\d+)\?", text):
                s = int(m[1])
                fav = sum(1 for a, b in itertools.product(range(1, 7), repeat=2) if a + b == s)
                assert eval(answer.replace("/", "/")) == pytest.approx(fav / 36) if "/" in answer else fav / 36 == int(answer)
                checked += 1
            elif m := re.search(r"compound interest on ₹(\d+) for 2 years at (\d+)%", text):
                p, r = int(m[1]), int(m[2])
                assert float(answer.strip("₹")) == pytest.approx(p * (1 + r / 100) ** 2 - p)
                checked += 1
            elif m := re.search(r"arranged\?|letters of the word (\w+)", text):
                word = m[1]
                if len(word) <= 7:  # brute-force count of distinct arrangements
                    assert len(set(itertools.permutations(word))) == int(answer)
                    checked += 1
    assert checked > 200


def test_calendar_answers_are_real_weekdays():
    import datetime
    for seed in range(100):
        for q in aptitude.generate("logical", 10, seed):
            m = re.fullmatch(r"What day of the week was (\d+) (\w+) (\d+)\?", q["question"])
            if m:
                d = datetime.datetime.strptime(f"{m[1]} {m[2]} {m[3]}", "%d %B %Y")
                assert q["options"][q["correct_index"]] == d.strftime("%A")


def test_aptitude_endpoint(client):
    data = client.get("/api/aptitude?category=logical&count=4&seed=3").get_json()
    assert len(data["questions"]) == 4 and data["generated_by"] == "code"
    assert client.get("/api/aptitude?category=maths").status_code == 400
    assert client.get("/api/aptitude?count=abc").status_code == 400
    assert len(client.get("/api/aptitude?count=500").get_json()["questions"]) == 20


# ---------------------------------------------------------------- coding

def test_coding_problem_list_and_hidden_tests(client):
    assert len(client.get("/api/coding/problems").get_json()["problems"]) >= 10
    p = client.get("/api/coding/problems/two-sum").get_json()
    assert len(p["examples"]) == 2 and p["total_tests"] > 2
    assert "reference" not in p and "tests" not in p
    assert client.get("/api/coding/problems/nope").status_code == 404


def test_every_reference_solution_passes_its_own_tests():
    refs = {p["id"]: p["reference"] for p in coding.PROBLEMS}
    for p in coding.PROBLEMS:
        for t in p["tests"]:
            assert json.loads(json.dumps(refs[p["id"]](*json.loads(json.dumps(t["args"]))))) == t["expected"]


def test_runner_accepts_correct_solution():
    code = "def solve(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n"
    r = coding.run_code("fibonacci", code)
    assert r["status"] == "accepted" and r["passed"] == r["total"]


def test_runner_reports_wrong_answer_without_leaking_hidden_tests():
    r = coding.run_code("fibonacci", "def solve(n):\n    return n\n")
    assert r["status"] == "wrong_answer" and 0 < r["passed"] < r["total"]
    hidden = [x for x in r["results"] if not x["visible"]]
    assert hidden and all("input" not in x and "expected" not in x and "output" not in x for x in hidden)


def test_runner_compile_runtime_and_missing_function():
    assert coding.run_code("fibonacci", "def solve(n)\n    pass")["status"] == "compile_error"
    assert coding.run_code("fibonacci", "x = 1\n")["status"] == "compile_error"
    assert coding.run_code("fibonacci", "def solve(n):\n    return 1 / 0\n")["status"] == "runtime_error"


def test_runner_stops_infinite_loops(monkeypatch):
    monkeypatch.setattr(coding, "TIME_LIMIT_SECONDS", 1)
    r = coding.run_code("fibonacci", "def solve(n):\n    while True:\n        pass\n")
    assert r["status"] == "time_limit_exceeded"


def test_runner_does_not_expose_api_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "super-secret")
    code = "import os\ndef solve(n):\n    return os.environ.get('GEMINI_API_KEY', 'absent')\n"
    r = coding.run_code("fibonacci", code)
    assert "super-secret" not in json.dumps(r)


def test_runner_ignores_prints_in_student_code():
    code = "def solve(n):\n    print('debug @@RESULT@@ {}')\n    return 0 if n == 0 else 1 if n < 3 else 55 if n == 10 else 832040 if n == 30 else 12586269025\n"
    assert coding.run_code("fibonacci", code)["status"] == "accepted"


def test_coding_endpoints_validate(client):
    assert client.post("/api/coding/run", json={"problem_id": "fibonacci", "code": "  "}).status_code == 400
    assert client.post("/api/coding/run", json={"problem_id": "zzz", "code": "x"}).status_code == 404
    assert client.post("/api/coding/hint", json={"problem_id": "zzz"}).status_code == 404


def test_hint_uses_curated_when_no_key_and_ai_when_available(client, live, monkeypatch):
    h = client.post("/api/coding/hint", json={"problem_id": "two-sum", "level": 9}).get_json()
    assert h["source"] == "curated" and h["level"] == 3
    live(text="Check what happens when the same number appears twice.")
    h = client.post("/api/coding/hint", json={"problem_id": "two-sum", "level": 1, "code": "def solve(a,b): pass"}).get_json()
    assert h["source"] == "ai"


# ---------------------------------------------------------------- interview

def test_interview_question_endpoint(client):
    q = client.get("/api/interview/question?category=hr").get_json()
    assert q["category"] == "hr" and q["look_for"]
    assert client.get("/api/interview/question?category=x").status_code == 400
    only = {x["question"] for x in placement.INTERVIEW_BANK if x["category"] == "hr"}
    seen = set()
    for _ in range(40):
        seen.add(client.get("/api/interview/question?category=hr&" + "&".join(f"exclude={e}" for e in seen)).get_json()["question"])
    assert seen <= only


def test_keyword_rubric_demo_scoring(client):
    q = "What are the ACID properties of a database transaction?"
    strong = client.post("/api/interview/evaluate", json={"question": q, "answer": "Atomicity means all or nothing, consistency keeps data valid, isolation separates concurrent transactions and durability keeps committed data."}).get_json()
    weak = client.post("/api/interview/evaluate", json={"question": q, "answer": "It is about databases and being safe and good."}).get_json()
    assert strong["is_demo"] and strong["score"] == 10
    assert weak["score"] < strong["score"] and weak["improvements"]


def test_interview_validation(client):
    assert client.post("/api/interview/evaluate", json={"question": "Q?", "answer": "short"}).status_code == 400
    assert client.post("/api/interview/evaluate", json={"question": "", "answer": "x" * 50}).status_code == 400


def test_live_interview_evaluation(client, live):
    live(text=json.dumps({"score": 8.4, "verdict": "Good.", "strengths": ["clear"], "improvements": ["add example"], "model_answer": "..."}))
    r = client.post("/api/interview/evaluate", json={"question": "Tell me about yourself.", "answer": "I am a third year student who built a chatbot."}).get_json()
    assert r["score"] == 8 and r["is_demo"] is False and r["strengths"] == ["clear"]


def test_live_interview_score_is_clamped_and_validated(client, live):
    live(text=json.dumps({"score": 99, "verdict": "x", "strengths": [], "improvements": [], "model_answer": ""}))
    assert client.post("/api/interview/evaluate", json={"question": "Q?", "answer": "a" * 30}).get_json()["score"] == 10
    live(text=json.dumps({"verdict": "no score"}))
    assert client.post("/api/interview/evaluate", json={"question": "Q?", "answer": "a" * 30}).status_code == 502


# ---------------------------------------------------------------- project and resume

def test_project_questions_demo_and_live(client, live):
    body = {"title": "StudyMate AI", "description": "A study assistant web app built with Flask and React.", "tech": "Flask, React"}
    demo = client.post("/api/project/questions", json=body).get_json()
    assert demo["is_demo"] and len(demo["questions"]) == 8 and "StudyMate AI" in demo["questions"][0]["question"]
    live(text=json.dumps({"questions": [{"question": f"Q{i}?", "why_asked": "w", "answer_tips": "t"} for i in range(5)]}))
    assert len(client.post("/api/project/questions", json=body).get_json()["questions"]) == 5
    live(text=json.dumps({"questions": [{"question": "only one"}]}))
    assert client.post("/api/project/questions", json=body).status_code == 502


def test_project_validation(client):
    assert client.post("/api/project/questions", json={"title": "", "description": "x" * 30}).status_code == 400
    assert client.post("/api/project/questions", json={"title": "T", "description": "short"}).status_code == 400


def test_resume_bullet_rules():
    _, weak = placement.check_bullet("Worked on a website")
    _, good = placement.check_bullet("Built a REST API using Flask that cut report generation time by 40%")
    assert len(weak) >= 3 and good == []


def test_resume_review_demo_and_live(client, live):
    text = "Worked on a website\nBuilt a Flask API using Python that cut report time by 40%"
    demo = client.post("/api/resume/review", json={"bullets": text}).get_json()
    assert demo["is_demo"] and demo["bullets"][0]["issues"] and demo["bullets"][1]["issues"] == []
    live(text=json.dumps({"bullets": [{"improved": "Built a website using [tech] for [N users]", "reason": "action verb"},
                                       {"improved": "same", "reason": "ok"}]}))
    r = client.post("/api/resume/review", json={"bullets": text, "role": "SDE"}).get_json()
    assert r["is_demo"] is False and r["bullets"][0]["improved"].startswith("Built")
    live(text=json.dumps({"bullets": [{"improved": "one only", "reason": ""}]}))
    assert client.post("/api/resume/review", json={"bullets": text}).status_code == 502


# ---------------------------------------------------------------- speed features

def test_response_time_header(client):
    assert int(client.get("/api/health").headers["X-Response-Time-ms"]) >= 0


def test_explain_is_cached_when_live(client, live):
    fake = live(text=json.dumps({"definition": "d", "step_by_step": ["s"], "practical_example": "p", "recap": "r"}))
    calls = []
    original = ai_service.call_gemini_api
    def counting(*a, **k):
        calls.append(1)
        return original(*a, **k)
    import pytest as _p
    mp = _p.MonkeyPatch()
    mp.setattr(ai_service, "call_gemini_api", counting)
    try:
        first = client.post("/api/explain", json={"topic": "Stacks", "level": "beginner"}).get_json()
        second = client.post("/api/explain", json={"topic": "stacks", "level": "beginner"}).get_json()
    finally:
        mp.undo()
    assert len(calls) == 1 and second.get("cached") is True and "cached" not in first


class FakeStream:
    def __init__(self, status, chunks=()):
        self.status_code, self.chunks = status, chunks

    def iter_lines(self, decode_unicode=True):
        for c in self.chunks:
            yield "data: " + json.dumps({"candidates": [{"content": {"parts": [{"text": c}]}}]})
            yield ""

    def close(self):
        pass


def parse_sse(body):
    return [json.loads(line[6:]) for line in body.splitlines() if line.startswith("data: ")]


def test_stream_demo_mode(client):
    events = parse_sse(client.post("/api/chat/stream", json={"message": "explain recursion"}).get_data(as_text=True))
    assert "".join(e.get("text", "") for e in events).startswith("### What is Recursion")
    assert events[-1] == {"done": True, "is_demo": True}


def test_stream_live_sends_chunks_and_key_in_header(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k-stream")
    seen = {}

    def fake_post(url, headers=None, json=None, timeout=None, stream=False):
        seen.update(url=url, headers=headers, stream=stream)
        return FakeStream(200, ["Hel", "lo ", "there"])
    monkeypatch.setattr(ai_service.requests, "post", fake_post)
    events = parse_sse(client.post("/api/chat/stream", json={"message": "hi"}).get_data(as_text=True))
    assert [e["text"] for e in events if "text" in e] == ["Hel", "lo ", "there"]
    assert events[-1] == {"done": True, "is_demo": False}
    assert "streamGenerateContent" in seen["url"] and "k-stream" not in seen["url"]
    assert seen["headers"]["x-goog-api-key"] == "k-stream" and seen["stream"] is True


def test_stream_falls_back_on_429_then_reports_errors(client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    answers = iter([FakeStream(429), FakeStream(200, ["ok"])])
    monkeypatch.setattr(ai_service.requests, "post", lambda *a, **kw: next(answers))
    events = parse_sse(client.post("/api/chat/stream", json={"message": "hi"}).get_data(as_text=True))
    assert events[0] == {"text": "ok"}
    monkeypatch.setattr(ai_service.requests, "post", lambda *a, **kw: FakeStream(403))
    events = parse_sse(client.post("/api/chat/stream", json={"message": "hi"}).get_data(as_text=True))
    assert "error" in events[0]


def test_stream_validates_input(client):
    assert client.post("/api/chat/stream", json={"message": " "}).status_code == 400


def test_demo_rubric_ignores_points_it_cannot_check(client):
    """'Why do you want to join' has a point with no keywords; it must not count against the answer."""
    q = "Why do you want to join our company?"
    answer = "I like your products and technology, my skills and project experience fit, and I want to learn and grow in my career."
    r = client.post("/api/interview/evaluate", json={"question": q, "answer": answer}).get_json()
    assert r["score"] >= 7
    assert not any("Genuine" in x for x in r["improvements"])
