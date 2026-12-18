"""J-5014: offline replay of the Curiosity flow composition (docs/staged/curiosity_ignition_question.md, sections 3, 5 and 10).

Read-only on Du's stores (the memory db is opened mode=ro; the jsonl logs and frontier.json are only read). Imports
nothing from core/ or lab_env. Talks to the model hubs with raw /api/chat posts, so no telemetry row is written by this
process. All output goes under scratch/curiosity_flow_replay/.

Steps (run in this order):
  build   -> cases.jsonl: one case per ignited curiosity_log row since --since, with both prompts whole, and size stats
  time    -> one call per seat on one case, wall-clock
  run     -> arm outputs (arm = prompt x seat), resumable, one call at a time
  judge   -> a third model labels each first question against the last cycle (repeat / follows / from-new / unrelated)
  score   -> the table for the report, plus a blind label sheet for the founder

Arms:
  live       the questions the live prompt really produced (curiosity_log), command-r7b, no model call here
  cur@SEAT   the current prompt, REBUILT from the logs (themes from the theme-dose shadow row, the seed menu from the
             curiosity_log row, study material re-selected as of that time). An approximation, labelled as one.
  flow@SEAT  the flow composition without interests
  flowb@SEAT the same with the boredom line added (a forced condition, to test "does it turn every time")

Text is never cut: every block goes in whole. A prompt larger than the seat's window is sent whole and counted.
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "scratch" / "curiosity_flow_replay"
DB = ROOT / "data" / "memory" / "nascence.db"
CUR_LOG = ROOT / "data" / "curiosity_log.jsonl"
DOSE_LOG = ROOT / "data" / "logs" / "curiosity_theme_dose_shadow.jsonl"
FRONTIER = ROOT / "data" / "frontier.json"

SEATS = {
    # name: (base url, model, window tokens)
    "r7b":    ("http://LAN-HOST:11441", "command-r7b", 4096),   # the current seat (Ramses 3070)
    "gemma":  ("http://127.0.0.1:11439", "gemma4:12b", 8192),     # local CPU hub (judge 1), near idle
    "hot":    ("http://127.0.0.1:11433", "qwen3.5:9b", 24576),     # the hot lane (1080 Ti): chosen seat, founder 2026-11-26
    "falcon": ("http://127.0.0.1:11445", "falcon3:7b", 8192),     # local CPU hub
}
JUDGE_SEAT = "falcon"   # never a generator in the same comparison (decoupled judge)

_TITLE_RE = re.compile(r"^\[(?:From|My study note:|Looked up:)\s*'([^']+)'")

# ---- the current prompt, copied from nodes/curiosity_node.py as read 2026-11-26 (system_prompt :143-176) ----
CUR_SYSTEM = (
    "You are the curiosity node of a cognitive architecture. "
    "You generate genuine questions and directions worth exploring, "
    "based on gaps in understanding and recurring themes. "
    "You do not answer questions — you generate them. "
    "You are offered recently studied/read material AND several unresolved inner threads "
    "below. Prefer to ask a genuine OPEN question ABOUT the study material — what it makes "
    "you wonder, what it connects to, what you would want to find out about the world. "
    "Do NOT feel obliged to take the loudest or most familiar inner thread — follow "
    "whichever genuinely beckons, including a quiet, new, or unexpected one. "
    "Output ONLY a valid JSON object. No preamble. "
    "Generate at most 5 questions and 3 research_directions — keep each under 20 words. "
    "Write REAL questions and directions based on the themes provided, not schema placeholders.\n"
    "Schema: {\"questions\": [\"...\"], "
    "\"research_directions\": [\"...\"]}"
)

# ---- the flow prompt: first draft from the plan, section 10 (NOT agreed wording) ----
FLOW_SYSTEM = (
    "You write the next questions for a mind that has just finished thinking something through. "
    "You are given where that thinking ended and what has happened to him since, as numbered items. "
    "Write the questions that follow on: the next step of the same line of thought, taking in what is new. "
    "Do not ask again the question he has just thought through. "
    "If you are told he is tired of this ground, let the line turn toward something else he has met since. "
    "Ask only what he could find out or reason toward; do not answer. "
    "Output ONLY a JSON object. No preamble. "
    "Schema: {\"questions\": [{\"q\": \"...\", \"from\": \"...\"}]}. "
    "Two or three questions; `from` is the number of the item below that the question follows."
)
BOREDOM_LINE = "He has been round this same ground many times now and is growing tired of it."

# ---- the first-person wording that shipped (copied from core/curiosity_flow.py); arms me / meb ----
ME_SYSTEM = (
    "I have just finished thinking something through. "
    "Below, as numbered items, is where that thinking ended and what has happened to me since. "
    "Write my next questions: the next step of the same line of thought, taking in what is new. "
    "Do not ask again the question I have just thought through. "
    "If I say I am tired of this ground, let the line turn toward something else I have met since. "
    "Ask only what I could find out or reason toward; do not answer. "
    "Write each question as I would ask it myself. "
    "Output ONLY a JSON object. No preamble. "
    "Schema: {\"questions\": [{\"q\": \"...\", \"from\": \"...\"}]}. "
    "Two or three questions; `from` is the number of the item below that the question follows."
)
ME_BOREDOM_LINE = "I have been round this same ground many times now and I am growing tired of it."

# variant "mec": the boredom sentence also says not to speak of the tiredness (tested after meb leaked it into 21 of 169 questions)
MEC_SYSTEM = ME_SYSTEM.replace("let the line turn toward something else I have met since. ",
                               "let the line turn toward something else I have met since, and leave the tiredness itself out of the questions. ")
assert MEC_SYSTEM != ME_SYSTEM
_ME = [('The question he was thinking through', 'The question I was thinking through'), ('What he said', 'What I said'), ('How it stood when he stopped', 'How it stood when I stopped'), ('What he took the question to be', 'What I took the question to be'), ('How he felt', 'How I felt'), ('Where his reflection ended', 'Where my reflection ended'), ('A thought he had', 'A thought I had'), ('Something he did', 'Something I did'), ('Something he sensed', 'Something I sensed'), ('From what he read', 'From what I read'), ('A study note he wrote', 'A study note I wrote'), ('Something he looked up', 'Something I looked up'), ('A question he asked himself', 'A question I asked myself')]

STOP = set("""a an the and or but if then so of in on at to from by for with about into over under between through as is are was
were be been being do does did have has had this that these those it its he his him i my me we our you your they their what
which who whom how why when where not no nor can could would should may might must will shall than there here also very just
more most some any each own same such only both few s t one two""".split())


def toks(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z][a-z'-]{2,}", (s or "").lower()) if w not in STOP}


def jacc(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def rows(p: Path) -> list[dict]:
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except Exception:
                    pass
    return out


def db():
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)


# ------------------------------------------------------------------ build
_LIVED_LABELS = [("Q", "The question he was thinking through"), ("A", "What he said"),
                 ("Tensions", "What stayed in tension"), ("Scene", "How it stood when he stopped"),
                 ("Dissonance", "What did not fit"), ("Perception", "What he took the question to be"),
                 ("Emotion", "How he felt"), ("Reflection", "Where his reflection ended")]


def lived_block(content: str) -> str:
    """The whole lived record, every labelled part, with plain labels. Nothing is dropped; an unlabelled line is kept."""
    out = []
    for line in content.splitlines():
        m = re.match(r"^([A-Z][a-z]*):\s?(.*)$", line)
        lab = dict(_LIVED_LABELS).get(m.group(1)) if m else None
        out.append(f"{lab}: {m.group(2)}" if lab else line)
    return "\n".join(out)


def lived_q(content: str) -> str:
    m = re.match(r"^Q:\s?(.*)$", content.splitlines()[0]) if content else None
    if m:
        return m.group(1).strip()
    try:        # the authored first-person shape of a turn (core/cycle_shape.py); first line, as for the old shape
        import sys as _sys
        if str(ROOT) not in _sys.path:
            _sys.path.insert(0, str(ROOT))
        from core import cycle_shape as _cs
        ap =_cs.authored_parts(content)
        return (ap.question.splitlines() or [""])[0].strip() if ap is not None else ""
    except Exception:
        return ""


class Mem:
    """One bulk read of the fragments the replay needs (the table has no index that makes a per-case query cheap)."""
    KINDS = ('lived', 'inner_thought', 'action', 'sound', 'smell', 'light', 'thermal', 'reading', 'study', 'research')

    def __init__(self, since: float):
        con = db()
        ph = ",".join("?" * len(self.KINDS))
        self.rows = con.execute(f"SELECT timestamp, origin, source_type, content, input_type FROM memory_fragments "
                                f"WHERE timestamp > ? AND origin IN ({ph}) ORDER BY timestamp",
                                (since - 14 * 86400, *self.KINDS)).fetchall()
        con.close()
        self.ts = [r[0] for r in self.rows]

    def execute(self, q: str, args):
        """The three query shapes the builder uses, answered from memory."""
        import bisect
        if "origin='lived'" in q:
            i = bisect.bisect_left(self.ts, args[0]) - 1
            while i >= 0:
                r = self.rows[i]
                if r[1] == "lived":
                    return _One((r[0], r[3], r[4]))
                i -= 1
            return _One(None)
        if "ORDER BY timestamp DESC LIMIT" in q:
            i = bisect.bisect_left(self.ts, args[0]) - 1
            out = []
            while i >= 0 and len(out) < args[1]:
                r = self.rows[i]
                if r[1] in ("study", "reading", "research"):
                    out.append((r[3], r[1], r[2]))
                i -= 1
            return _One(out)
        import bisect as _b
        a, b = _b.bisect_right(self.ts, args[0]), _b.bisect_left(self.ts, args[1])
        return [(r[0], r[1], r[2], r[3]) for r in self.rows[a:b] if r[1] != "lived"]


class _One:
    def __init__(self, v):
        self.v = v

    def fetchone(self):
        return self.v

    def fetchall(self):
        return self.v


def study_as_of(con, ts: float, k: int = 3) -> list[dict]:
    """_select_study_material re-run as of ts: newest study/reading/research, own essays out, deduped by title."""
    got = con.execute("SELECT content, origin, source_type FROM memory_fragments WHERE origin IN ('study','reading','research') "
                      "AND timestamp < ? ORDER BY timestamp DESC LIMIT ?", (ts, k * 6)).fetchall()
    out, seen = [], set()
    for content, origin, st in got:
        if origin == "study" and st is None:      # his own essay (F-5641 filter)
            continue
        content = (content or "").strip()
        if not content:
            continue
        m = _TITLE_RE.match(content)
        subject = m.group(1).strip() if m else ""
        body = content[content.find("]") + 1:].strip() if "]" in content else content
        snippet = " ".join(body.split())
        key = subject.lower() or snippet[:40].lower()
        if not snippet or key in seen:
            continue
        seen.add(key)
        out.append({"subject": subject, "snippet": snippet})
        if len(out) >= k:
            break
    return out


def since_items(con, frontier_asked: list[dict], t0: float, t1: float) -> list[tuple[float, str, str]]:
    """Everything of the agreed kinds between the last cycle and this ignition, oldest first: (ts, kind label, text).
    Reading and study notes: one item per title (the newest), per the plan. Everything else: every item, whole."""
    items: list[tuple[float, str, str]] = []
    per_title: dict[str, tuple[float, str, str]] = {}
    q = ("SELECT timestamp, origin, source_type, content FROM memory_fragments WHERE timestamp > ? AND timestamp < ? "
         "AND origin IN ('inner_thought','action','sound','smell','light','thermal','reading','study','research') ORDER BY timestamp")
    for ts, origin, st, content in con.execute(q, (t0, t1)):
        content = " ".join((content or "").split())
        if not content:
            continue
        if origin == "inner_thought":
            items.append((ts, "A thought he had", content))
        elif origin == "action":
            items.append((ts, "Something he did", content))
        elif origin in ("sound", "smell", "light", "thermal"):
            items.append((ts, "Something he sensed", content))
        else:
            if origin == "study" and st is None:   # his own essay: not offered as material (F-5641)
                continue
            m = _TITLE_RE.match(content)
            title = m.group(1).strip() if m else content[:40]
            kind = {"reading": "From what he read", "study": "A study note he wrote", "research": "Something he looked up"}[origin]
            per_title[f"{origin}|{title.lower()}"] = (ts, kind, content)
    items.extend(per_title.values())
    for e in frontier_asked:
        if t0 < float(e.get("born") or 0) < t1:
            items.append((float(e["born"]), "A question he asked himself", str(e.get("q") or "").strip()))
    items.sort(key=lambda x: x[0])
    return items


def me_user(lived: str, items: list[tuple[float, str, str]], bored: bool, input_type: str = "") -> str:
    """The same composition in the first person (labels only; his own text is untouched)."""
    lab = dict(_ME)
    lb = "\n".join(next((b + line[len(a):] for a, b in _ME if line.startswith(a + ":")), line)
                   for line in lived_block(lived).splitlines())
    if input_type == "human":      # a human cycle's Q is what someone said to him
        lb = lb.replace("The question I was thinking through:", "What was said to me:", 1)
    parts = [f"1. Where my last thinking ended.\n{lb}"]
    if items:
        parts.append("What has happened to me since, oldest first:")
        for i, (_, kind, text) in enumerate(items, start=2):
            parts.append(f"{i}. {lab.get(kind, kind)}: {text}")
    else:
        parts.append("Nothing new has happened to me since.")
    if bored:
        parts.append(ME_BOREDOM_LINE)
    parts.append("Write my next questions.")
    return "\n\n".join(parts)


LANE2_LOG = ROOT / "data" / "lane2_shadow.jsonl"


def lane2_ticks() -> list[dict]:
    """Lane 2 (the Witness) ticks: what he noticed at his standpoint, what he could not tell, and what he wondered."""
    wonders = {round(float(r.get("ts") or 0), 1): str(r.get("wonder") or "").strip() for r in rows(ROOT / "data" / "lane2_would_ask.jsonl")}
    out = []
    for r in rows(LANE2_LOG):
        if r.get("kind") == "tick" and str(r.get("notice") or "").strip():
            ts = float(r.get("ts") or 0)
            out.append({"ts": ts, "notice": str(r["notice"]).strip(), "uncertain": str(r.get("uncertain") or "").strip(),
                        "wonder": wonders.get(round(ts, 1), "")})
    return out


def l2_items(ticks: list[dict], items: list[tuple[float, str, str]], t0: float, t1: float, asked: bool) -> list[tuple[float, str, str]]:
    """The 'since' block fed by Lane 2: his idle thoughts are left out (and his self-asked questions unless `asked`);
    Lane 2's notices, what he could not tell and what he wondered take their place. Deeds, reading, study notes and
    look-ups stay. Raw senses are left out because the notice already speaks from them."""
    lab = dict(_ME)
    keep = {"Something he did", "From what he read", "A study note he wrote", "Something he looked up"}
    if asked:
        keep.add("A question he asked himself")
    out = [(ts, lab.get(k, k), t) for ts, k, t in items if k in keep]
    for tk in ticks:
        if t0 < tk["ts"] < t1:
            out.append((tk["ts"], "What I noticed around me", tk["notice"]))
            if tk["uncertain"]:
                out.append((tk["ts"] + 0.01, "What I could not tell", tk["uncertain"]))
            if tk["wonder"]:
                out.append((tk["ts"] + 0.02, "What I wondered", tk["wonder"]))
    out.sort(key=lambda x: x[0])
    return out


def flow_user(lived: str, items: list[tuple[float, str, str]], bored: bool) -> str:
    parts = [f"1. Where his last thinking ended.\n{lived_block(lived)}"]
    if items:
        parts.append("What has happened to him since, oldest first:")
        for i, (_, kind, text) in enumerate(items, start=2):
            parts.append(f"{i}. {kind}: {text}")
    else:
        parts.append("Nothing new has happened to him since.")
    if bored:
        parts.append(BOREDOM_LINE)
    parts.append("Write the next questions.")
    return "\n\n".join(parts)


def cur_user(themes: list[str], study: list[dict], seeds: list[str]) -> str:
    themes_text = "\n".join(f"  - {t}" for t in themes) if themes else "  (no recent themes yet)"
    study_block = seed_block = ""
    if study:
        lines = "\n".join(f"  - ({s['subject']}) {s['snippet']}" for s in study)
        study_block = ("\nRecently studied or read — ask a real open question ABOUT one of these "
                       f"(what it makes you wonder, what to find out next):\n{lines}\n")
    if seeds:
        lines = "\n".join(f"  - {s}" for s in seeds)
        seed_block = ("\nUnresolved inner threads you might also follow (pick what genuinely draws you, "
                      f"not the loudest):\n{lines}\n")
    return (f"Recent themes:\n{themes_text}\n{study_block}{seed_block}\n"
            "Generate questions and research directions worth exploring next.")


def cmd_build(a):
    OUT.mkdir(parents=True, exist_ok=True)
    since = __import__("calendar").timegm(time.strptime(a.since, "%Y-%m-%d"))
    cl = rows(CUR_LOG)
    dose = {}
    for r in rows(DOSE_LOG):
        dose[r.get("curiosity_id")] = r           # last row per parent id wins
    asked = [e for e in json.load(open(FRONTIER, encoding="utf-8")).get("questions", [])
             if isinstance(e, dict) and e.get("source") == "asked"]
    con = Mem(since)
    ticks = lane2_ticks()
    cases, skipped = [], collections.Counter()
    for i, r in enumerate(cl):
        if r["ts"] < since or not r.get("ignited") or not r.get("questions"):
            continue
        lv = con.execute("SELECT timestamp, content, input_type FROM memory_fragments WHERE origin='lived' AND timestamp < ? "
                         "ORDER BY timestamp DESC LIMIT 1", (r["ts"],)).fetchone()
        if not lv or not lived_q(lv[1]):
            skipped["no lived record"] += 1
            continue
        if r["ts"] - lv[0] > 6 * 3600:
            skipped["last cycle older than 6h (a restart gap)"] += 1
            continue
        prev = cl[i - 1] if i else None
        items = since_items(con, asked, lv[0], r["ts"])
        d = dose.get(r.get("parent_id")) or {}
        themes = d.get("would_window") if d.get("dose") is not None else d.get("live_window")
        themes = themes if themes is not None else list(r.get("recent_themes") or [])
        case = {
            "id": r["id"], "ts": r["ts"], "lived_ts": lv[0], "lived_input_type": lv[2], "gap_min": round((r["ts"] - lv[0]) / 60, 1),
            "last_q": lived_q(lv[1]), "lived": lv[1],
            "prev_run_questions": (prev or {}).get("questions") or [],
            "live_questions": [str(q) for q in r["questions"]],
            "n_since": len(items), "since_kinds": dict(collections.Counter(k for _, k, _ in items)),
            "themes_from_dose_row": bool(d),
            "cur_user": cur_user([str(t) for t in (themes or [])], study_as_of(con, r["ts"]), list(r.get("seeds_offered") or [])),
            "flow_user": flow_user(lv[1], items, bored=False),
            "flowb_user": flow_user(lv[1], items, bored=True),
            "me_user": me_user(lv[1], items, bored=False, input_type=lv[2] or ""),
            "meb_user": me_user(lv[1], items, bored=True, input_type=lv[2] or ""),
            "items": [[k, t] for _, k, t in items],
            "l2_user": me_user(lv[1], l2_items(ticks, items, lv[0], r["ts"], False), bored=False, input_type=lv[2] or ""),
            "l2q_user": me_user(lv[1], l2_items(ticks, items, lv[0], r["ts"], True), bored=False, input_type=lv[2] or ""),
            "l2_items": [[k, t] for _, k, t in l2_items(ticks, items, lv[0], r["ts"], False)],
            "l2q_items": [[k, t] for _, k, t in l2_items(ticks, items, lv[0], r["ts"], True)],
        }
        cases.append(case)
    with open(OUT / "cases.jsonl", "w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    def pct(xs, p):
        xs = sorted(xs)
        return xs[min(len(xs) - 1, int(len(xs) * p))] if xs else 0
    fl = [len(FLOW_SYSTEM) + len(c["flow_user"]) for c in cases]
    cu = [len(CUR_SYSTEM) + len(c["cur_user"]) for c in cases]
    print(f"cases {len(cases)}  skipped {dict(skipped)}")
    print(f"themes rebuilt from a dose row: {sum(c['themes_from_dose_row'] for c in cases)} of {len(cases)}")
    print("gap last cycle -> ignition, minutes: median %.0f p90 %.0f max %.0f" % (
        pct([c["gap_min"] for c in cases], .5), pct([c["gap_min"] for c in cases], .9), max(c["gap_min"] for c in cases)))
    print("items since: median %d p90 %d max %d; cases with none: %d" % (
        pct([c["n_since"] for c in cases], .5), pct([c["n_since"] for c in cases], .9), max(c["n_since"] for c in cases),
        sum(1 for c in cases if not c["n_since"])))
    kinds = collections.Counter()
    for c in cases:
        kinds.update(c["since_kinds"])
    print("since kinds (total items):", dict(kinds))
    for name, xs in (("flow", fl), ("current(rebuilt)", cu)):
        print(f"{name} prompt chars (system+user): median {pct(xs,.5)} p90 {pct(xs,.9)} max {max(xs)}")
        for seat, (_, _, win) in SEATS.items():
            cap = win * 3
            print(f"   over {seat} warning cap ({cap} chars): {sum(1 for x in xs if x > cap)} of {len(xs)}")
    same = sum(1 for c in cases if c["prev_run_questions"] and jacc(toks(c["live_questions"][0]), toks(c["last_q"])) >= 0.5)
    print(f"live first question repeats the last cycle's question (token Jaccard >= 0.5): {same} of {len(cases)}")


# ------------------------------------------------------------------ model calls
def chat(seat: str, system: str, user: str, max_tokens: int = 700, temperature: float = 0.2, timeout: int = 900):
    base, model, win = SEATS[seat]
    payload = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
               "think": False, "stream": False, "options": {"temperature": temperature, "num_predict": max_tokens, "num_ctx": win}}
    if seat == "hot" and "label" not in system:
        payload["format"] = "json"      # as core.model_client does on the ollama hot lane (grammar-constrained JSON)
    req = urllib.request.Request(base + "/api/chat", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    t = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        d = json.loads(resp.read().decode("utf-8"))
    return (d.get("message") or {}).get("content") or "", time.time() - t, d.get("prompt_eval_count"), d.get("eval_count")


def parse_json(text: str):
    text = (text or "").strip()
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(text[a:b + 1])
    except Exception:
        return None


def questions_of(data) -> list[dict]:
    out = []
    for x in (data or {}).get("questions") or []:
        if isinstance(x, str):
            out.append({"q": x.strip(), "from": ""})
        elif isinstance(x, dict):
            q = x.get("q") or x.get("question") or x.get("text") or ""
            out.append({"q": str(q).strip(), "from": str(x.get("from") if x.get("from") is not None else "").strip()})
    return [o for o in out if o["q"]]


def all_outputs() -> list[dict]:
    out = []
    for p in sorted(OUT.glob("outputs_*.jsonl")):
        out.extend(rows(p))
    return out


def load_cases() -> list[dict]:
    return rows(OUT / "cases.jsonl")


def pick(cases: list[dict], n: int) -> list[dict]:
    if n and n < len(cases):
        rnd = random.Random(5014)
        return sorted(rnd.sample(cases, n), key=lambda c: c["ts"])
    return cases


def cmd_time(a):
    cases = load_cases()
    c = sorted(cases, key=lambda c: len(c["flow_user"]))[len(cases) // 2]     # the median-size flow prompt
    for seat in a.seats.split(","):
        for arm, system, user in (("cur", CUR_SYSTEM, c["cur_user"]), ("flow", FLOW_SYSTEM, c["flow_user"])):
            try:
                text, dt, pe, ev = chat(seat, system, user)
                ok = bool(questions_of(parse_json(text)))
                print(f"{seat:7s} {arm:5s} chars {len(system)+len(user):6d} prompt_tok {pe} out_tok {ev} wall {dt:6.1f}s parsed {ok}")
                print("        ", text[:300].replace("\n", " "))
            except Exception as exc:
                print(f"{seat:7s} {arm:5s} FAILED {type(exc).__name__}: {exc}")


def cmd_run(a):
    cases = pick(load_cases(), a.n)
    outp = OUT / f"outputs_{a.tag}.jsonl"     # one file per process, so seats can run side by side
    done = {(r["id"], r["arm"]) for r in all_outputs()}
    arms = []
    for spec in a.arms.split(","):
        kind, seat = spec.split("@")
        arms.append((kind, seat))
    todo = [(c, k, s) for c in cases for k, s in arms if (c["id"], f"{k}@{s}") not in done]
    print(f"{len(todo)} calls to make ({len(cases)} cases x {len(arms)} arms, {len(done)} already done)", flush=True)
    with open(outp, "a", encoding="utf-8") as f:
        for n, (c, kind, seat) in enumerate(todo, 1):
            system = {"cur": CUR_SYSTEM, "flow": FLOW_SYSTEM, "flowb": FLOW_SYSTEM, "me": ME_SYSTEM, "meb": ME_SYSTEM, "mec": MEC_SYSTEM, "l2": MEC_SYSTEM, "l2q": MEC_SYSTEM}[kind]
            user = c[("meb" if kind == "mec" else kind) + "_user"]
            rec = {"id": c["id"], "arm": f"{kind}@{seat}", "chars": len(system) + len(user)}
            try:
                text, dt, pe, ev = chat(seat, system, user)
                rec.update(raw=text, wall=round(dt, 1), prompt_tok=pe, out_tok=ev, questions=questions_of(parse_json(text)))
            except Exception as exc:
                rec.update(error=f"{type(exc).__name__}: {exc}", questions=[])
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            if n % 10 == 0:
                print(f"  {n}/{len(todo)}", flush=True)
    print("done", flush=True)


# ------------------------------------------------------------------ judge
JUDGE_SYSTEM = (
    "You compare a new question with the record of a piece of thinking that has just ended. "
    "Choose exactly one label. "
    "REPEAT: the new question asks the same thing the thinking was already about. "
    "FOLLOWS: the new question takes a further step from where the thinking ended or from something it left open. "
    "ELSEWHERE: the new question is about something the record does not deal with. "
    "Output ONLY a JSON object. Schema: {\"label\": \"...\"}"
)


def all_first_questions(cases: list[dict]) -> list[tuple[str, str, str]]:
    """(case id, arm, first question) for the live arm and every replayed arm."""
    by = {c["id"]: c for c in cases}
    out = []
    seen_ids = set()
    for r in all_outputs():
        if r["id"] in by and r.get("questions"):
            out.append((r["id"], r["arm"], r["questions"][0]["q"]))
            seen_ids.add(r["id"])
    for cid in seen_ids:
        out.append((cid, "live", by[cid]["live_questions"][0]))
    return out


def cmd_judge(a):
    cases = load_cases()
    by = {c["id"]: c for c in cases}
    outp = OUT / "judged.jsonl"
    done = {(r["id"], r["arm"]) for r in rows(outp)} if outp.exists() else set()
    todo = [t for t in all_first_questions(cases) if (t[0], t[1]) not in done]
    print(f"{len(todo)} to judge on {JUDGE_SEAT}", flush=True)
    with open(outp, "a", encoding="utf-8") as f:
        for n, (cid, arm, q) in enumerate(todo, 1):
            user = f"The record of the thinking that just ended:\n{by[cid]['lived']}\n\nThe new question:\n{q}"
            rec = {"id": cid, "arm": arm, "q": q}
            try:
                text, dt, _, _ = chat(JUDGE_SEAT, JUDGE_SYSTEM, user, max_tokens=40, temperature=0.0)
                lab = str((parse_json(text) or {}).get("label") or "").strip().upper()
                rec.update(label=lab if lab in ("REPEAT", "FOLLOWS", "ELSEWHERE") else "UNPARSED", wall=round(dt, 1))
            except Exception as exc:
                rec.update(label="ERROR", error=str(exc))
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            if n % 25 == 0:
                print(f"  {n}/{len(todo)}", flush=True)
    print("done", flush=True)


# ------------------------------------------------------------------ score
def cmd_score(a):
    cases = load_cases()
    by = {c["id"]: c for c in cases}
    outs = [r for r in all_outputs() if r["id"] in by]
    judged = {(r["id"], r["arm"]): r["label"] for r in rows(OUT / "judged.jsonl")} if (OUT / "judged.jsonl").exists() else {}
    ids = sorted({r["id"] for r in outs})
    arms: dict[str, list[dict]] = collections.defaultdict(list)
    for r in outs:
        arms[r["arm"]].append(r)
    for cid in ids:
        c = by[cid]
        arms["live"].append({"id": cid, "arm": "live", "questions": [{"q": q, "from": ""} for q in c["live_questions"]],
                             "chars": len(CUR_SYSTEM) + len(c["cur_user"])})
    lines = []
    hdr = ("arm", "n", "fail", "q/run", "repeat%", "nearDup%", "J:rep%", "J:fol%", "J:else%", "ovl", "from ok%", "from=1%", "turn%", "wall p50", "wall p90", "overWin")
    lines.append("| " + " | ".join(hdr) + " |")
    lines.append("|" + "---|" * len(hdr))
    for arm in sorted(arms, key=lambda x: (x != "live", x)):
        rs = arms[arm]
        seat = arm.split("@")[1] if "@" in arm else "r7b"
        cap = SEATS[seat][2] * 3
        good = [r for r in rs if r.get("questions")]
        n = len(rs)
        rep = dup = fromok = from1 = turn = nq = 0
        ovl = []
        jl = collections.Counter()
        for r in good:
            c = by[r["id"]]
            q1 = r["questions"][0]["q"]
            t1 = toks(q1)
            nq += len(r["questions"])
            rep += jacc(t1, toks(c["last_q"])) >= 0.5                                   # repeats the cycle just finished
            dup += any(jacc(t1, toks(p)) >= 0.5 for p in c["prev_run_questions"])       # near-duplicate of the previous run
            kind = "cur_user" if arm == "live" else arm.split("@")[0].replace("mec", "meb") + "_user"
            pt = toks(c[kind])
            ovl.append(len(t1 & pt) / len(t1) if t1 else 0.0)
            jl[judged.get((r["id"], arm), "-")] += 1
            if arm.startswith(("flow", "me", "l2")):
                m = re.search(r"\d+", r["questions"][0]["from"] or "")
                k = int(m.group()) if m else 0
                fromok += 1 <= k <= (len(c.get(arm.split("@")[0] + "_items") or []) if arm.startswith("l2") else c["n_since"]) + 1
                from1 += k == 1
                # "turn": the first question shares under 10% of its words with the whole last-cycle record
                turn += (len(t1 & toks(c["lived"])) / len(t1) if t1 else 0) < 0.10
        g = max(1, len(good))
        walls = sorted(r["wall"] for r in rs if r.get("wall"))
        jn = max(1, sum(v for k, v in jl.items() if k in ("REPEAT", "FOLLOWS", "ELSEWHERE")))
        isflow = arm.startswith(("flow", "me", "l2"))
        lines.append("| " + " | ".join(str(x) for x in (
            arm, n, n - len(good), f"{nq/g:.1f}", f"{100*rep/g:.0f}", f"{100*dup/g:.0f}",
            f"{100*jl['REPEAT']/jn:.0f}", f"{100*jl['FOLLOWS']/jn:.0f}", f"{100*jl['ELSEWHERE']/jn:.0f}",
            f"{sum(ovl)/max(1,len(ovl)):.2f}",
            f"{100*fromok/g:.0f}" if isflow else "-", f"{100*from1/g:.0f}" if isflow else "-", f"{100*turn/g:.0f}" if isflow else "-",
            f"{walls[len(walls)//2]:.0f}s" if walls else "-", f"{walls[int(len(walls)*.9)]:.0f}s" if walls else "-",
            sum(1 for r in rs if r.get("chars", 0) > cap))) + " |")
    table = "\n".join(lines)
    print(f"cases scored: {len(ids)}\n{table}")
    (OUT / "score_table.md").write_text(table + "\n", encoding="utf-8")

    # blind label sheet: per case the last question and each arm's first question in shuffled order, key kept apart
    rnd = random.Random(15)
    sheet, key = [], []
    sample = ids if len(ids) <= a.sheet else sorted(rnd.sample(ids, a.sheet))
    for n, cid in enumerate(sample, 1):
        c = by[cid]
        opts = [(arm, next((r["questions"][0]["q"] for r in rs if r["id"] == cid and r.get("questions")), None)) for arm, rs in arms.items()]
        opts = [o for o in opts if o[1] and o[0] in ("live", "cur@hot", "me@hot")]   # the three arms that matter for the flip
        rnd.shuffle(opts)
        sheet.append(f"## Case {n}\n\nHe had just thought through: **{c['last_q']}**\n\nWhere his reflection ended: "
                     + next((l[len('Reflection: '):] for l in c["lived"].splitlines() if l.startswith("Reflection: ")), "(none recorded)")
                     + f"\n\nItems since: {c['n_since']}\n")
        for j, (arm, q) in enumerate(opts):
            L = chr(65 + j)
            sheet.append(f"- **{n}{L}** {q}\n  - label: ")
            key.append(f"{n}{L}\t{arm}\t{cid}")
        sheet.append("")
    head = ("# Curiosity flow replay: blind label sheet (J-5014)\n\nFor each lettered question write one label: `repeat` (asks what he "
            "just thought through), `follows` (a next step from where he ended or from what happened since), `elsewhere` "
            "(nothing to do with either), and add `good` or `poor` if you want to grade it as a question he should spend a "
            "cycle on. The arm behind each letter is in `blind_key.tsv`; do not open it first.\n\n")
    (OUT / "blind_sheet.md").write_text(head + "\n".join(sheet), encoding="utf-8")
    (OUT / "blind_key.tsv").write_text("\n".join(key) + "\n", encoding="utf-8")
    print(f"blind sheet: {len(sample)} cases, {len(key)} questions")


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--since", default="2026-11-24"); b.set_defaults(fn=cmd_build)
    t = sub.add_parser("time"); t.add_argument("--seats", default="r7b,gemma,falcon"); t.set_defaults(fn=cmd_time)
    r = sub.add_parser("run"); r.add_argument("--arms", required=True); r.add_argument("--n", type=int, default=0); r.add_argument("--tag", required=True); r.set_defaults(fn=cmd_run)
    j = sub.add_parser("judge"); j.set_defaults(fn=cmd_judge)
    s = sub.add_parser("score"); s.add_argument("--sheet", type=int, default=20); s.set_defaults(fn=cmd_score)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
