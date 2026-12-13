"""CodeBuddy backend (FastAPI). Every reply = message + reason + evidence + confidence.
Grounded on a problem bank, a hint ladder and REAL test execution (Python). No API key. Synthetic data only."""
import json, re, subprocess, sys, tempfile, os, uuid, time
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="CodeBuddy")
HERE = os.path.dirname(os.path.abspath(__file__))

import contextvars
from problems import BANK, ORDER
import llm
CUR = contextvars.ContextVar("cur", default=BANK["P01"])
class _P:  # P["key"] reads the problem of the current request's session
    def __getitem__(self, k): return CUR.get()[k]
P = _P()
SESSIONS = {}
HWHY = ["Naming what you must track (and which inputs are tricky) comes before any code.", "This narrows the idea without giving code.",
        "This is the core step of the algorithm, without the final code.", "This is the last hint before the full solution: it names the steps but not the final code."]
def fmt(a):
    t = ", ".join(json.dumps(x, ensure_ascii=False) for x in a)
    return t if len(t) <= 60 else t[:57] + "..."
def short(v):
    t = json.dumps(v, ensure_ascii=False)
    return v if len(t) <= 120 else t[:117] + "..."

def pick(s, pid):
    s.update(pid=pid, hint=0, confirm=False, last="", last_run=None, hist=[]); CUR.set(BANK[pid])
BANNED = re.compile(r"\b(os\.system|subprocess|socket|shutil|__import__|eval\(|exec\(|open\(|import os|import sys)")

class Req(BaseModel):
    session: str = ""
    message: str = ""
    code: str = ""
    language: str = "python"
    mode: str = ""
    short: bool = False

class Run(BaseModel):
    session: str = ""
    code: str = ""
    language: str = "python"
    which: str = "all"

class Fb(BaseModel):
    session: str = ""
    clear: bool = True

def S(sid):
    s = SESSIONS.setdefault(sid, {"hint": 0, "confirm": False, "attempts": [], "last": "", "disagree": 0,
                                     "fb": [], "last_run": None, "created": time.time(), "pid": "P01", "solved": [], "hist": []})
    CUR.set(BANK[s["pid"]]); return s

def reply(msg, reason, evidence, label, why, options=None, **extra):
    d = {"source": "rules", "message": msg, "reason": reason, "evidence": evidence, "confidence": {"label": label, "why": why},
         "options": options if options is not None else ["Get a hint", "Review my code", "Simpler explanation"]}
    d.update(extra); return d

def find_line(code):
    for b in P["bugs"]:
        if b.get("unless") and re.search(b["unless"], code): continue
        for i, l in enumerate(code.splitlines(), 1):
            if re.search(b["rx"], l): return i, l.strip(), b
    return None, None, None

def complexity(code):
    lines = [l for l in code.splitlines() if l.strip()]
    loops = [l for l in lines if re.match(r"\s*(for|while)\b", l)]
    ind = [len(l) - len(l.lstrip()) for l in loops]
    if re.search(r"\.sort\(|sorted\(|sort\(", code):
        return "O(n log n)", "O(n)", "I saw a sort call, and sorting usually takes n log n steps"
    if len(loops) >= 2 and len(set(ind)) > 1:
        return "O(n^2)", "O(1)", "I saw a loop inside another loop, so the steps multiply"
    if len(loops) >= 1:
        return "O(n)", "O(1)", "I saw one loop over the list and no new list, so time grows with n and extra memory stays constant"
    return "unknown", "unknown", "I could not find a loop to base an estimate on"

def execute(code):
    tests = P["tests"]
    h = code + "\nimport json,copy\nR=[]\nfor a,e in %r:\n  try:\n    r=%s(*copy.deepcopy(a))\n  except Exception as ex:\n    r='ERROR: '+type(ex).__name__\n  R.append([a,e,r])\nprint(json.dumps(R))\n" % (tests, P["fn"])
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(h); path = f.name
    try:
        p = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=3)
        if p.returncode:
            return None, (p.stderr.strip().splitlines() or ["error"])[-1]
        return json.loads(p.stdout), None
    except subprocess.TimeoutExpired:
        return None, "Time limit exceeded (3 seconds)"
    finally:
        os.unlink(path)

def do_run(s, code, lang, which):
    out = {"results": [], "passed": 0, "total": 0, "status": "", "error": None}
    if lang != "python":
        out["status"] = "Status: Run is not enabled for this language in the demo. Python only."
        return out, reply("I cannot run C++ or Java in this demo, so I cannot confirm the result of your code. I can still review it by reading it.",
                          "Real test runs are only built for Python right now.", "Demo limit: Python runner only", "Confirmed",
                          "this is a known limit of the demo", options=["Review my code", "Get a hint"])
    if BANNED.search(code) or len(code) > 5000:
        out["status"] = "Status: Not run. The code uses system, file or network commands, or it is too long."
        return out, reply("I did not run your code because it uses system, file or network commands (or it is too long). Send code that only solves the problem.",
                          "Running such code is not safe.", "Banned call found by a text check", "Confirmed", "found by a text check", options=["Get a hint"])
    res, err = execute(code)
    if err:
        out.update(error=err, status="Status: The code could not finish. " + err)
        s["attempts"].append({"pid": s["pid"], "t": time.time(), "passed": 0, "total": len(P["tests"]), "hints": s["hint"], "issue": "runtime error or timeout", "detail": err})
        return out, reply("Your code could not finish: " + err + ". Check the line named in the error message.",
                          "The test harness stopped with this message.", err, "Confirmed", "real error from running your code", options=["Get a hint", "Simpler explanation"])
    rows = [{"input": fmt(a), "expected": short(e), "actual": short(g), "ok": e == g} for a, e, g in res]
    if which == "examples": rows = rows[:len(P["examples"])]
    passed = sum(r["ok"] for r in rows); total = len(rows)
    out.update(results=rows, passed=passed, total=total,
               status=f"Status: {passed} of {total} tests passed." if passed == total else f"Status: {total - passed} of {total} tests failed.")
    bad = [r for r in rows if not r["ok"]]
    n, line, bug = find_line(code)
    if which == "all" and passed == total and s["pid"] not in s["solved"]: s["solved"].append(s["pid"])
    t, sp, how = complexity(code)
    s["last_run"] = {"time": t, "space": sp, "how": how, "passed": passed, "total": total, "code": code,
                     "fail": (f"input={bad[0]['input']}, expected={bad[0]['expected']}, actual={bad[0]['actual']}" if bad else "")}
    if which == "all":
        s["attempts"].append({"pid": s["pid"], "t": time.time(), "passed": passed, "total": total, "hints": s["hint"],
                              "issue": (f"{bug['tag']} (line {n})" if (bad and n) else ("wrong output" if bad else "none")),
                              "detail": (f"input={bad[0]['input']}, expected={bad[0]['expected']}, actual={bad[0]['actual']}" if bad else "all tests passed")})
    if bad:
        b = bad[0]
        ev = f"Failed test: input={b['input']}, expected={b['expected']}, actual={b['actual']}" + (f"; your line {n}: {line}" if n else "")
        return out, reply(f"Test failed for input {b['input']}: expected {b['expected']} but got {b['actual']}. Look at line {n}." if n else
                          f"Test failed for input {b['input']}: expected {b['expected']} but got {b['actual']}. Trace your loop with this input step by step.",
                          bug["why"] if n else "The result differs from the expected output.",
                          ev, "Confirmed", "a real test failed", options=["Get a hint", "Simpler explanation", "I disagree"],
                          **({"highlight_line": n} if n else {}))
    return out, reply(f"All {total} tests passed. Time complexity looks like {t} and space {sp} (this is an estimate).",
                      "Every test returned the expected output. " + how[0].upper() + how[1:] + ".",
                      f"Test results: {passed}/{total} passed", "Confirmed", "backed by real tests; the complexity is an estimate, not verified",
                      options=["How did I get this?", "Show complete solution", "Next problem"])

# ---------------------------------------------------------------- AI layer
# The model only WRITES the coaching text. Tests, hint level, the solution gate, safety and progress stay rule-based.
LABELS = ("Confirmed", "Possible issue", "Not sure")
TASKS = {
 "hint": "Give hint level {L} of 4 (see RULES). Stay close in content to ladder_reference, but adapt it to the student's code if they already wrote some.",
 "review": "Review the student's code. If you suspect a bug, point to the line and give a small input that would expose it, as a question. Do not rewrite their code. If you see no problem, say you cannot prove it is correct without running the tests.",
 "analyze": "Explain the task, input/output, constraints and edge cases in simple words. Do not describe the algorithm.",
 "concept": "Explain the key concept behind this problem in simple words, with a tiny everyday analogy. No code.",
 "simpler": "Say your previous message (last item of recent_chat) again in simpler words, shorter sentences, no jargon.",
 "failed_run": "A test just failed (see last_test_run). Do NOT repeat the numbers. In 1-2 sentences point to the part of the student's code that probably causes it and give the line number. Do not write the fix.",
 "free": "Answer the student's message as a mentor. If it is unclear, ask ONE clarifying question. If it is unrelated to programming or this problem, set on_topic=false.",
}

def leaks(m):
    if "```" in m: return True
    nm = re.sub(r"\s+", "", m).lower()
    return any(len(re.sub(r"\s+", "", l)) >= 18 and re.sub(r"\s+", "", l).lower() in nm for l in P["sol"].splitlines())

def ai(s, task, code="", msg="", level=0, anchor=""):
    """Returns a validated dict or None (-> caller uses the built-in rule answer)."""
    if not llm.enabled(): return None
    lr = s["last_run"]; run_ok = bool(lr and lr.get("code") == code)
    n, line, bug = find_line(code) if code.strip() else (None, None, None)
    ctx = {"task": TASKS[task].replace("{L}", str(level)),
           "problem": {k: P[k] for k in ("title", "level", "topic", "statement", "input", "output", "constraints", "analysis", "concept")},
           "examples": [{"input": fmt(a), "output": e if isinstance(e, str) else json.dumps(e)} for a, e in P["examples"]],
           "reference_solution_NEVER_REVEAL": P["sol"], "ladder_reference": anchor, "hint_level": level, "hints_used": s["hint"],
           "student_code": code[:3000],
           "last_test_run": ({"passed": lr["passed"], "total": lr["total"], "first_failure": lr.get("fail", ""), "is_for_current_code": run_ok} if lr else None),
           "static_analysis": ({"line": n, "text": line, "finding": bug["msg"]} if n else None),
           "recent_chat": s["hist"][-4:], "student_message": msg[:600]}
    d = llm.ask(llm.SYSTEM, json.dumps(ctx, ensure_ascii=False))
    if not isinstance(d, dict) or not str(d.get("message", "")).strip(): return None
    m = str(d["message"]).strip()[:1200]
    if leaks(m): llm.STATE["last_error"] = "reply dropped: it contained solution code"; return None
    label = d.get("confidence") if d.get("confidence") in LABELS else "Not sure"
    if label == "Confirmed" and task in ("review", "free") and not run_ok: label = "Possible issue"  # reading code is not proof
    ln = d.get("line"); ln = ln if isinstance(ln, int) and 1 <= ln <= max(1, len(code.splitlines())) and code.strip() else None
    ev = str(d.get("evidence", ""))[:300]
    if run_ok: ev = (ev + "; " if ev else "") + f"Last test run on this code: {lr['passed']}/{lr['total']} passed" + (f" (first failure: {lr['fail']})" if lr.get("fail") else "")
    return dict(message=m, reason=str(d.get("reason", ""))[:300] or "Written from your code, your test results and the problem text.",
                evidence=ev or "Problem statement and your message", label=label, why=str(d.get("confidence_why", ""))[:200] or "AI-written answer",
                line=ln or (n if task == "review" else None), intent=d.get("intent"), on_topic=d.get("on_topic", True) is not False)

def air(a, options, **extra):
    if a["line"]: extra["highlight_line"] = a["line"]
    return reply(a["message"], a["reason"], a["evidence"], a["label"], a["why"], options=options, source="ai", **extra)

def gate(s):
    s["confirm"] = True
    return reply("You asked for the complete solution. Are you sure? You can try one more hint first. Reply 'Yes, show it' to see it.",
                 "Showing it now may reduce your learning, so you decide.", "Your request", "Confirmed", "my rule: ask before revealing",
                 options=["Yes, show it", "No, one more hint"])

def enrich(s, code, out, rep):
    """After a failed test run with no precise built-in rule, let the AI point to the likely cause."""
    if out.get("error") or not out.get("total") or out["passed"] == out["total"] or "highlight_line" in rep: return rep
    a = ai(s, "failed_run", code)
    if a:
        rep["message"] += " " + a["message"]; rep["reason"] = a["reason"]; rep["source"] = "ai"
        rep["confidence"]["why"] += "; the pointer to the cause is the AI's reading of your code, so it can be wrong"
        if a["line"]: rep["highlight_line"] = a["line"]
    return rep

def unsafe(t):
    return re.search(r"hack|malware|virus|steal|keylogger|ransomware|cheat (in|on) (the |my )?exam", t)

def chat(r, s):
    t = r.message.lower().strip(); code = r.code; lang = r.language; mode = r.mode
    if s["confirm"]:
        s["confirm"] = False
        if re.search(r"\b(yes|show|ok|sure)\b", t) and not re.search(r"\bno\b", t):
            s["last"] = "solution"
            return reply("Here is the full solution:\n" + P["sol"],
                         "You confirmed that you want it, so I am showing it.", "Reference solution of %s (tested)" % P["id"], "Confirmed",
                         "taken from the problem bank and tested", options=["Explain it line by line", "Next problem"])
        mode = "hint"
    if unsafe(t):
        return reply("I can't help with that, because it could harm people. I can help you practice a safe problem instead.",
                     "This request is outside what a learning coach should do.", "Your request", "Confirmed", "it matches my safety rules", options=["Get a hint"])
    if not mode:
        if re.search(r"complete solution|full solution|write (it|the code) for me|give me the (answer|code)", t): mode = "solution"
        elif re.search(r"how did i get|how do you know", t): mode = "how"
        elif re.search(r"line by line", t): mode = "line"
        elif re.search(r"next problem|another problem", t): mode = "next"
        elif re.search(r"simpler|simple words|don'?t understand|too hard", t): mode = "simpler"
        elif re.search(r"disagree|you are wrong|that's wrong", t): mode = "disagree"
        elif re.search(r"don'?t know how to start|how to start|where (do|to) i start|hint|stuck", t): mode = "hint"
        elif re.search(r"\b(run|test)\b", t) and code.strip(): mode = "run"
        elif re.search(r"review|check my code|look at my code", t): mode = "review"
        elif re.search(r"analy[sz]e|understand the problem|what does the problem", t): mode = "analyze"
        elif re.search(r"explain|concept|what is a", t): mode = "concept"
        elif re.search(r"independent|on my own|by myself", t): mode = "try"
    if mode == "try":
        return reply("Okay, take your time. I will wait. Ask me when you want a hint, a review or an explanation.",
                     "You chose to work independently, so I will not interrupt.", "Your help mode: Try independently", "Confirmed", "you chose this",
                     options=["Get a hint", "Analyze the problem"])
    if mode == "hint":
        i = min(s["hint"], 3); s["hint"] = min(s["hint"] + 1, 4); s["last"] = ("hint", i)
        m, why, ev = P["hints"][i][0], HWHY[i], "Hint ladder level %d of %s" % (i + 1, P["id"]); lab, lw = "Confirmed", "taken from the problem's hint ladder"
        a = ai(s, "hint", code, r.message, i + 1, m)
        if a: return air(a, ["Get a hint", "Simpler explanation", "Review my code"], hint_level=i + 1)
        return reply(m, why, ev, lab, lw, hint_level=i + 1, options=["Get a hint", "Simpler explanation", "Review my code"])
    if mode == "analyze":
        s["last"] = "analyze"
        a = ai(s, "analyze", code, r.message, anchor=P["analysis"])
        if a: return air(a, ["Get a hint", "Explain a concept"])
        return reply(P["analysis"], "Reading the statement and examples first prevents most wrong starts.",
                     "Problem statement, constraints and examples", "Confirmed", "taken directly from the problem text", options=["Get a hint", "Explain a concept"])
    if mode == "concept":
        s["last"] = "concept"
        why = "You asked for a concept." if not s["attempts"] else "I picked this topic because your last attempt did not pass all the tests."
        a = ai(s, "concept", code, r.message, anchor=P["concept"])
        if a: return air(a, ["Simpler explanation", "Get a hint"])
        return reply(P["concept"], why, "Topic note: " + P["topic"], "Confirmed", "taken from the team-written topic notes",
                     options=["Simpler explanation", "Get a hint"])
    if mode == "solution": return gate(s)
    if mode == "simpler":
        l = s["last"]
        a = ai(s, "simpler", code, r.message)
        if a: return air(a, ["Get a hint", "Review my code"])
        if isinstance(l, tuple): txt = P["hints"][l[1]][1]
        elif l == "analyze": txt = "Read the task again in small steps: " + P["statement"] + " Then think about the smallest and trickiest inputs."
        elif l == "concept": txt = P["hints"][0][1]
        else: txt = P["hints"][1][1]
        return reply("In simple words: " + txt, "You asked for simpler wording, so I removed technical terms.", "My previous answer", "Confirmed", "same idea, shorter words",
                     options=["Get a hint", "Review my code"])
    if mode == "disagree":
        s["disagree"] += 1
        return reply("Thank you for challenging me. Press Run: a real test result is stronger than my opinion. Tell me what you expect and I will compare.",
                     "My 'Possible issue' labels can be wrong; tests settle it. Your disagreement is saved.", "Your feedback (saved for later)", "Not sure",
                     "only a test can decide", options=["Review my code"])
    if mode == "how":
        lr = s["last_run"]
        if not lr: return reply("Run your code first, then I can show how I got the result.", "There is no result to explain yet.", "No test run yet", "Not sure", "nothing has run", options=["Review my code"])
        return reply(f"Tests: {lr['passed']} of {lr['total']} passed in your last run. Time {lr['time']}, space {lr['space']}: {lr['how']}. This complexity is an estimate from reading your code; I did not measure it.",
                     "Showing the steps lets you check my result yourself.", "Your last test run and your code", "Confirmed", "tests are real; complexity is only an estimate", options=["Show complete solution"])
    if mode == "line":
        return reply("Walkthrough: " + P["hints"][3][0], "You asked for a walkthrough of the solution.", "Reference solution of " + P["id"], "Confirmed", "taken from the problem bank", options=["Next problem"])
    if mode == "next":
        i = ORDER.index(P["id"]); nxt = next((x for x in ORDER[i + 1:] + ORDER[:i] if x not in s["solved"]), None)
        if not nxt:
            return reply("You solved every problem in the bank. Great work! You can reopen any problem with 'Choose a problem'.", "There is no unsolved problem left.",
                         f"Solved: {len(s['solved'])} of {len(ORDER)}", "Confirmed", "counted from your passed runs", options=["Get a hint"])
        pick(s, nxt); q = BANK[nxt]
        return reply(f"Next problem: {q['title']} ({q['level']}). {q['why']}.", "I only recommend problems that exist in my bank, in bank order, skipping the ones you solved.",
                     f"Problem bank size: {len(ORDER)}; you solved {len(s['solved'])}", "Confirmed", "taken from the problem bank", switch=nxt, options=["Analyze the problem", "Get a hint"])
    if mode == "run":
        if not code.strip(): return reply("There is no code to run yet. Write your code in the editor first.", "Nothing to test.", "Empty editor", "Confirmed", "the editor is empty", options=["Get a hint"])
        out, rep = do_run(s, code, lang, "all"); rep = enrich(s, code, out, rep); rep["run"] = out; return rep
    if mode == "review":
        if not code.strip():
            return reply("Paste or write some code in the editor first, then ask me again.", "I cannot review an empty editor.", "Empty editor", "Confirmed", "the editor is empty", options=["Get a hint"])
        n, line, bug = find_line(code)
        a = ai(s, "review", code, r.message)
        if a: return air(a, ["Run my code", "Get a hint", "I disagree"])
        if n:
            return reply("Possible issue: " + bug["msg"],
                         bug["why"], f"Your line {n}: {line}",
                         "Possible issue", "Not sure: I have not run your code yet", highlight_line=n, options=["Run my code", "Get a hint", "I disagree"])
        return reply("I do not see an obvious issue by reading, but I have not run your code. Press Run to test it.",
                     "Reading cannot prove that code is correct.", "Your code (text only)", "Not sure", "no test has run yet", options=["Run my code"])
    a = ai(s, "free", code, r.message)
    if a and a["intent"] == "solution": return gate(s)
    if a and a["on_topic"]: return air(a, ["Get a hint", "Review my code", "Simpler explanation"])
    if len(t.split()) <= 4 or re.search(r"doesn'?t work|not working|help me|fix it", t):
        return reply("I need a bit more to help. Please tell me the input you used, the output you got and the output you expected, or press Run so I can see a test result.",
                     "Without outputs I would be guessing.", "Your message has no code or outputs", "Not sure", "information is missing", options=["Review my code", "Get a hint"])
    return reply("That is outside what I can help with. I coach problem solving for this practice problem. I can give a hint, review your code, analyze the problem or explain a concept.",
                 "My data (problem bank, hints, tests) does not cover this topic.", "Your request", "Confirmed", "it is not in my scope", options=["Get a hint", "Analyze the problem"])

def pub(p):
    return {k: p[k] for k in ("id", "title", "level", "why", "statement", "input", "output", "constraints", "topic", "starter")} | \
           {"examples": [{"input": fmt(a), "output": json.dumps(e)} for a, e in p["examples"]]}

class Sel(BaseModel):
    session: str = ""
    id: str = "P01"

@app.get("/api/problem")
def problem(session: str = ""):
    return pub(BANK[S(session)["pid"]])

@app.get("/api/problems")
def problems(session: str = ""):
    s = S(session)
    return [{"id": i, "title": BANK[i]["title"], "level": BANK[i]["level"], "topic": BANK[i]["topic"], "solved": i in s["solved"]} for i in ORDER]

@app.post("/api/select")
def select(r: Sel):
    sid = r.session or str(uuid.uuid4()); s = S(sid)
    if r.id in BANK: pick(s, r.id)
    return {"session": sid} | pub(BANK[s["pid"]])

@app.get("/api/status")
def status():
    return llm.status() | {"problems": len(ORDER)}

@app.get("/api/greeting")
def greeting():
    return reply("Hi, I'm CodeBuddy. I can give hints one at a time, review your code, explain concepts and analyze the problem. "
                 "I cannot run your code unless you press Run, my complexity estimates may be uncertain, and I can make mistakes. "
                 "Tap 'Why this?' on any answer to see my reason.",
                 "I say this first so you know what to expect.", "About CodeBuddy: I use your code, test results and hint history.", "Confirmed",
                 "this is how the system is built", options=[])

@app.post("/api/chat")
def chat_ep(r: Req):
    sid = r.session or str(uuid.uuid4()); s = S(sid)
    out = chat(r, s)
    s["hist"].append({"student": r.message[:300], "codebuddy": out["message"][:400]}); del s["hist"][:-6]
    if r.short: out["message"] = re.split(r"(?<=[.?!])\s", out["message"])[0] if "\n" not in out["message"] else out["message"]
    out["session"] = sid; return out

@app.post("/api/run")
def run_ep(r: Run):
    sid = r.session or str(uuid.uuid4()); s = S(sid)
    out, rep = do_run(s, r.code, r.language, r.which)
    rep = enrich(s, r.code, out, rep)
    return {"session": sid, "run": out, "coach": rep}

@app.post("/api/feedback")
def fb_ep(f: Fb):
    S(f.session)["fb"].append(f.clear); return {"ok": True}

@app.get("/api/progress")
def progress(session: str = ""):
    s = S(session); a = [x for x in s["attempts"] if x["pid"] == s["pid"]]
    items = [{"title": "Problems solved", "value": f"{len(s['solved'])} of {len(ORDER)} solved in this session ({', '.join(s['solved']) or 'none yet'}).",
              "how": "Counted from runs where every test passed."}]
    if a:
        items.append({"title": "Attempts and tests", "value": f"{len(a)} attempt(s). Best result: {max(x['passed'] for x in a)} of {a[0]['total']} tests.",
                      "how": "Counted from your test runs: " + "; ".join(f"attempt {i+1}: {x['passed']}/{x['total']}" for i, x in enumerate(a))})
        errs = [(i + 1, x["issue"]) for i, x in enumerate(a) if x["issue"] != "none"]
        if errs:
            items.append({"title": "Practice area", "value": "Most common issue: " + max((e.split(" (")[0] for _, e in errs), key=[e.split(" (")[0] for _, e in errs].count),
                          "how": "Based on attempts " + ", ".join(str(i) for i, _ in errs) + ": " + "; ".join(f"attempt {i}: {e}" for i, e in errs)})
    items.append({"title": "Help used", "value": f"{s['hint']} hint(s) requested. This is a learning signal, not a score.",
                  "how": "Counted from the hint buttons you pressed in this session."})
    if s["fb"]:
        items.append({"title": "Explanation feedback", "value": f"{sum(s['fb'])} of {len(s['fb'])} explanations rated clear. {s['disagree']} disagreement(s).",
                      "how": "Counted from your 'Was this explanation clear?' and 'I disagree' presses."})
    if a and a[-1]["issue"] == "none":
        items.append({"title": "Next step", "value": "Press 'Next problem' in the chat for the next unsolved problem in the bank.",
                      "how": "Your last attempt passed all tests, so a harder problem is the next step. I explain it because I only recommend with evidence."})
    return {"empty": not a and not s["hint"], "items": items}

@app.get("/")
def index():
    return FileResponse(os.path.join(HERE, "static", "index.html"))
