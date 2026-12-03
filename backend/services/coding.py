"""
Coding practice: a small bank of placement-style problems plus a test-case runner.

Correctness is decided by RUNNING the student's Python code against test cases, not by asking
an AI model. Expected outputs are produced by trusted reference solutions at start-up.

Security note: the runner executes student code in a separate Python process with a timeout,
a minimal environment (the API key is not passed on) and, on Linux/macOS, memory/CPU limits.
It is NOT a hardened sandbox. It is designed for a single user on their own laptop and must
not be exposed to the internet as it is.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

TIME_LIMIT_SECONDS = 5
MAX_CODE_CHARS = 20000


# ----------------------------------------------------------------------------
# reference solutions (trusted; used only to compute expected outputs)
# ----------------------------------------------------------------------------

def _two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return sorted([seen[target - n], i])
        seen[n] = i


def _valid_parentheses(s):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif not stack or stack.pop() != pairs[ch]:
            return False
    return not stack


def _max_subarray(nums):
    best = cur = nums[0]
    for n in nums[1:]:
        cur = max(n, cur + n)
        best = max(best, cur)
    return best


def _binary_search(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def _longest_unique(s):
    last, start, best = {}, 0, 0
    for i, ch in enumerate(s):
        if ch in last and last[ch] >= start:
            start = last[ch] + 1
        last[ch] = i
        best = max(best, i - start + 1)
    return best


def _merge_intervals(intervals):
    out = []
    for a, b in sorted(intervals):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _first_unique(s):
    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1
    for i, ch in enumerate(s):
        if counts[ch] == 1:
            return i
    return -1


def _count_primes(n):
    if n < 3:
        return 0
    sieve = [True] * n
    sieve[0] = sieve[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            for j in range(i * i, n, i):
                sieve[j] = False
    return sum(sieve)


def _fibonacci(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def _rotate(nums, k):
    if not nums:
        return []
    k %= len(nums)
    return nums[-k:] + nums[:-k] if k else list(nums)


# ----------------------------------------------------------------------------
# problem bank
# ----------------------------------------------------------------------------

def _p(pid, title, difficulty, topic, statement, signature, args_names, ref, cases, hints, sort_result=False):
    return {
        "id": pid, "title": title, "difficulty": difficulty, "topic": topic,
        "statement": statement,
        "starter_code": f"def solve({signature}):\n    # write your solution here\n    pass\n",
        "reference": ref, "cases": cases, "hints": hints, "sort_result": sort_result,
        "arg_names": args_names,
    }


PROBLEMS = [
    _p("two-sum", "Two Sum", "easy", "Arrays / Hashing",
       "Given a list of integers `nums` and an integer `target`, return the indices `[i, j]` (with i < j) of the two numbers that add up to `target`. Exactly one solution exists.",
       "nums, target", ["nums", "target"], _two_sum,
       [([2, 7, 11, 15], 9), ([3, 2, 4], 6), ([3, 3], 6), ([1, 5, 3, 8, 12], 20), ([-3, 4, 3, 90], 0),
        ([0, 4, 3, 0], 0), (list(range(1, 2001)), 3999)],
       ["Brute force checks every pair in O(n²). Can you do better?",
        "While scanning, store each number you have seen in a dictionary mapping value → index.",
        "For each number x, check whether (target − x) is already in the dictionary. That gives O(n)."]),
    _p("valid-parentheses", "Valid Parentheses", "easy", "Stack",
       "Given a string `s` containing only the characters ()[]{} , return True if the brackets are correctly matched and nested, otherwise False. An empty string is valid.",
       "s", ["s"], _valid_parentheses,
       [("()",), ("()[]{}",), ("(]",), ("([)]",), ("{[]}",), ("",), ("((",), ("))",), ("{[()()]}[]",)],
       ["Think about which bracket must be closed first: the most recently opened one.",
        "A stack stores opening brackets as you see them.",
        "On a closing bracket, the stack must be non-empty and its top must be the matching opener. At the end the stack must be empty."]),
    _p("max-subarray", "Maximum Subarray", "medium", "Dynamic Programming",
       "Given a list of integers `nums` (at least one element), return the largest possible sum of a contiguous subarray.",
       "nums", ["nums"], _max_subarray,
       [([-2, 1, -3, 4, -1, 2, 1, -5, 4],), ([1],), ([5, 4, -1, 7, 8],), ([-3, -1, -2],), ([0],), ([-1],),
        ([2, -1, 2, -1, 2, -1, 2],)],
       ["Trying every subarray is O(n²) or worse.",
        "At each position decide: extend the previous subarray, or start fresh at this number.",
        "cur = max(x, cur + x); best = max(best, cur). This is Kadane's algorithm, O(n) time and O(1) space."]),
    _p("binary-search", "Binary Search", "easy", "Searching",
       "Given a list `nums` sorted in ascending order and an integer `target`, return the index of `target`, or -1 if it is not present. Your solution should run in O(log n).",
       "nums, target", ["nums", "target"], _binary_search,
       [([-1, 0, 3, 5, 9, 12], 9), ([-1, 0, 3, 5, 9, 12], 2), ([5], 5), ([5], 3), ([], 1),
        (list(range(0, 100000, 3)), 99999), (list(range(0, 100000, 3)), 50000)],
       ["Because the list is sorted, one comparison can discard half of it.",
        "Keep two pointers lo and hi, and look at the middle element.",
        "If mid is too small move lo to mid + 1, otherwise move hi to mid − 1. Stop when lo > hi."]),
    _p("longest-unique-substring", "Longest Substring Without Repeating Characters", "medium", "Sliding Window",
       "Given a string `s`, return the length of the longest substring that contains no repeated character.",
       "s", ["s"], _longest_unique,
       [("abcabcbb",), ("bbbbb",), ("pwwkew",), ("",), ("au",), ("dvdf",), ("abba",)],
       ["Checking every substring is O(n²) or worse.",
        "Use a window [start, i] that always has unique characters, and remember the last index of each character.",
        "When s[i] was last seen at or after start, move start to last_seen + 1. Track the maximum window size."]),
    _p("merge-intervals", "Merge Intervals", "medium", "Sorting",
       "Given a list of intervals `[start, end]`, merge all overlapping intervals and return the result sorted by start. Intervals that touch (e.g. [1,4] and [4,5]) are merged.",
       "intervals", ["intervals"], _merge_intervals,
       [([[1, 3], [2, 6], [8, 10], [15, 18]],), ([[1, 4], [4, 5]],), ([[1, 4], [0, 4]],), ([[1, 4], [2, 3]],),
        ([],), ([[5, 6], [1, 2]],)],
       ["Overlaps are easy to see if the intervals are in order.",
        "Sort the intervals by their start value.",
        "Keep a result list. If the next start is <= the end of the last result interval, extend that end with max(); otherwise append a new interval."]),
    _p("first-unique-char", "First Unique Character", "easy", "Hashing / Strings",
       "Given a string `s`, return the index of the first character that appears exactly once, or -1 if there is none.",
       "s", ["s"], _first_unique,
       [("leetcode",), ("loveleetcode",), ("aabb",), ("",), ("z",), ("abcabcd",)],
       ["You need to know how many times each character occurs.",
        "First pass: count characters with a dictionary.",
        "Second pass: return the first index whose character has count 1."]),
    _p("count-primes", "Count Primes", "medium", "Math / Sieve",
       "Return the number of prime numbers strictly less than `n`.",
       "n", ["n"], _count_primes,
       [(10,), (0,), (1,), (2,), (3,), (100,), (1000,), (100000,)],
       ["Testing each number for primality separately gets slow for large n.",
        "The Sieve of Eratosthenes marks multiples of each prime as not prime.",
        "Start crossing out from p*p, and only loop p up to √n. Total time is about O(n log log n)."]),
    _p("fibonacci", "Nth Fibonacci Number", "easy", "Recursion / DP",
       "Return the n-th Fibonacci number where F(0) = 0 and F(1) = 1. Your solution must handle n up to 50 quickly.",
       "n", ["n"], _fibonacci,
       [(0,), (1,), (2,), (10,), (30,), (50,)],
       ["Plain recursion recomputes the same values again and again (exponential time).",
        "Either memoize the recursion, or build up from the bottom.",
        "You only need the previous two values: keep a, b and update them n times."]),
    _p("rotate-array", "Rotate Array", "medium", "Arrays",
       "Given a list `nums` and an integer `k`, return a new list rotated to the right by `k` steps. `k` can be larger than the length of the list.",
       "nums, k", ["nums", "k"], _rotate,
       [([1, 2, 3, 4, 5, 6, 7], 3), ([-1, -100, 3, 99], 2), ([1], 5), ([1, 2], 3), ([], 3), ([1, 2, 3], 0)],
       ["Rotating by the list length gives the same list back.",
        "Reduce k with k % len(nums) first (watch out for an empty list).",
        "The result is the last k items followed by the first len − k items."]),
]

_BY_ID = {p["id"]: p for p in PROBLEMS}

# Build expected outputs once from the trusted reference solutions.
for _prob in PROBLEMS:
    _tests = []
    for _i, _args in enumerate(_prob["cases"]):
        _expected = json.loads(json.dumps(_prob["reference"](*[json.loads(json.dumps(a)) for a in _args])))
        _tests.append({"args": list(_args), "expected": _expected, "visible": _i < 2})
    _prob["tests"] = _tests


# ----------------------------------------------------------------------------
# public helpers
# ----------------------------------------------------------------------------

def list_problems():
    return [{k: p[k] for k in ("id", "title", "difficulty", "topic")} for p in PROBLEMS]


def get_problem(problem_id):
    p = _BY_ID.get(problem_id)
    if not p:
        return None
    examples = [{"input": dict(zip(p["arg_names"], t["args"])), "expected": t["expected"]} for t in p["tests"] if t["visible"]]
    return {k: p[k] for k in ("id", "title", "difficulty", "topic", "statement", "starter_code")} | {
        "examples": examples, "total_tests": len(p["tests"])}


def curated_hint(problem_id, level):
    p = _BY_ID.get(problem_id)
    if not p:
        return None
    return p["hints"][max(1, min(int(level), len(p["hints"]))) - 1]


def get_reference_title(problem_id):
    p = _BY_ID.get(problem_id)
    return p["title"] if p else None


# ----------------------------------------------------------------------------
# runner
# ----------------------------------------------------------------------------

_HARNESS = r'''
import sys, json, io, contextlib, copy
payload = json.loads(sys.stdin.read())
real_out = sys.stdout
def finish(obj):
    real_out.write("\n@@RESULT@@" + json.dumps(obj))
    real_out.flush()
ns = {"__name__": "student_solution"}
sink = io.StringIO()
try:
    with contextlib.redirect_stdout(sink):
        exec(compile(payload["code"], "solution.py", "exec"), ns)
except SyntaxError as e:
    finish({"status": "compile_error", "error": "%s (line %s)" % (e.msg, e.lineno)}); sys.exit(0)
except BaseException as e:
    finish({"status": "runtime_error", "error": "%s: %s" % (type(e).__name__, e)}); sys.exit(0)
fn = ns.get("solve")
if not callable(fn):
    finish({"status": "compile_error", "error": "Define a function named solve."}); sys.exit(0)
results = []
for t in payload["tests"]:
    try:
        with contextlib.redirect_stdout(sink):
            got = fn(*copy.deepcopy(t["args"]))
        got = json.loads(json.dumps(got))
        if payload["sort_result"] and isinstance(got, list):
            got = sorted(got)
        results.append({"passed": got == t["expected"], "output": got})
    except BaseException as e:
        results.append({"passed": False, "error": "%s: %s" % (type(e).__name__, e)})
finish({"status": "ok", "results": results})
'''


def _limits():  # pragma: no cover - POSIX only
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (1024 * 1024 * 1024, 1024 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_CPU, (TIME_LIMIT_SECONDS + 1, TIME_LIMIT_SECONDS + 1))


def _short(value, limit=200):
    text = json.dumps(value) if not isinstance(value, str) else value
    return text if len(text) <= limit else text[:limit] + "…"


def run_code(problem_id, code):
    """
    Runs `code` (which must define solve(...)) against the problem's tests.
    Returns a dict with status: accepted | wrong_answer | runtime_error | compile_error | time_limit_exceeded.
    """
    p = _BY_ID.get(problem_id)
    if not p:
        raise KeyError(problem_id)
    if len(code) > MAX_CODE_CHARS:
        return {"status": "compile_error", "error": f"Code is too long (max {MAX_CODE_CHARS} characters).",
                "passed": 0, "total": len(p["tests"]), "results": []}

    payload = {"code": code, "sort_result": p["sort_result"],
               "tests": [{"args": t["args"], "expected": t["expected"]} for t in p["tests"]]}
    env = {k: v for k, v in os.environ.items() if k in ("SYSTEMROOT", "PATH")}  # no API key for student code
    started = time.perf_counter()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, "-I", "-c", _HARNESS], input=json.dumps(payload), capture_output=True,
                text=True, timeout=TIME_LIMIT_SECONDS, cwd=tmp, env=env,
                preexec_fn=_limits if os.name == "posix" else None)
    except subprocess.TimeoutExpired:
        return {"status": "time_limit_exceeded", "error": f"Your code took longer than {TIME_LIMIT_SECONDS} seconds. Look for an infinite loop or a slower algorithm.",
                "passed": 0, "total": len(p["tests"]), "results": [], "runtime_ms": TIME_LIMIT_SECONDS * 1000}
    runtime_ms = round((time.perf_counter() - started) * 1000)

    marker = proc.stdout.rfind("@@RESULT@@")
    if marker == -1:
        msg = (proc.stderr or "The program stopped unexpectedly.").strip().splitlines()
        return {"status": "runtime_error", "error": msg[-1][:300] if msg else "The program stopped unexpectedly.",
                "passed": 0, "total": len(p["tests"]), "results": [], "runtime_ms": runtime_ms}
    out = json.loads(proc.stdout[marker + len("@@RESULT@@"):])
    if out["status"] != "ok":
        return {"status": out["status"], "error": out.get("error", ""), "passed": 0,
                "total": len(p["tests"]), "results": [], "runtime_ms": runtime_ms}

    results, passed = [], 0
    for i, (t, r) in enumerate(zip(p["tests"], out["results"])):
        passed += bool(r["passed"])
        item = {"test": i + 1, "passed": bool(r["passed"]), "visible": t["visible"]}
        if t["visible"]:
            item["input"] = _short(dict(zip(p["arg_names"], t["args"])))
            item["expected"] = _short(t["expected"])
        if "output" in r and t["visible"]:
            item["output"] = _short(r["output"])
        if "error" in r:
            item["error"] = r["error"][:200]
        results.append(item)
    any_error = any("error" in r for r in out["results"])
    status = "accepted" if passed == len(results) else ("runtime_error" if any_error and passed == 0 else "wrong_answer")
    return {"status": status, "passed": passed, "total": len(results), "results": results, "runtime_ms": runtime_ms}
