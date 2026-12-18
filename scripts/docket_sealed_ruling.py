"""J-5580 (D-0859, D-1176): step 1 of the docket sealed-ruling experiment -- blind rulings on the 60-id sample, sealed.

  build     rebuild each sampled row's judge input (system, user) from logs; writes cases.jsonl. No model call.
            --replace (D-1523): a sampled row that cannot be rebuilt is replaced by another row of its stratum and frame.
  validate  run the same builders on captured rulings (data/judge_inputs_log.jsonl) and count exact matches. No model call.
  rule      ask a judge about each case, blind (system and user only), then seal. NEEDS THE LOCAL JUDGE HUBS.
            --judge panel = the sealed ruling S (falcon :11440 asked once, D-1453); --judge third = the blind judge T of
            another family (gemma :11442). T sees only the row, so sealing it before any talk cannot let the talk in.
  verify    recompute the hashes of a sealed file. No model call.

data/ is only read (memory db with mode=ro). `rule` sends the panel's own two logs to a temp directory.
The old verdicts are never written into cases.jsonl. An input comes from one of two places: `captured` = the whole user
text the panel logged at ruling time; `rebuilt` = put together again from other logs, WHOLE. Builders of the sample's
weeks cut some fields; where the captured text is a cut of the rebuilt one, the whole one is used (no text a model reads
is cut). A row that cannot be put together without a guess is `unrebuildable` with its reason (D-1176 names that as a
revisit condition)."""
import argparse
import ast
import asyncio
import hashlib
import json
import random
import re
import sqlite3
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "docs" / "lab" / "docket_sample_ids_J-5249.json"
OUT_DIR = ROOT / "docs" / "lab" / "J-5580_data"
FRAME = (1794787200.0, 1796083200.0)
SEED = 5249          # the sample's own seed (scripts/docket_sample_ids.py)

# stratum -> where its system prompt lives (read from source, never copied here)
SYSTEM_AT = {
    "evidence|bears": ("core/evidence_recall.py", "_JUDGE_SYSTEM"),
    "pursuit|advances": ("core/pursuits.py", "_sys"),
    "active_imagination_novelty|genuine": ("nodes/subconscious_node.py", "system", "_judge_active_imagination_novelty"),
    "self_interrogation|genuine": ("core/self_interrogation.py", "_GRADE_SYSTEM"),
    "goal_conflict|conflict": ("core/goal_conflict.py", "CONFLICT_JUDGE_SYS"),
}
FOLLOW_SYSTEM = {"cuts": "_JUDGE_C_SYS", "supported": "_JUDGE_A_SYS", "follows": "_JUDGE_B_SYS"}


class Unrebuildable(Exception):
    pass


def _sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:16]


def _sha256(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def source_string(rel: str, name: str, func: str = "") -> str:
    """The string constant assigned to `name` in a source file (inside `func` when given)."""
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    if func:
        tree = next(n for n in ast.walk(tree)
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == func)
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError(f"{name} not found in {rel}")


class Logs:
    def __init__(self, data: Path):
        self.data = Path(data)
        self._cache: dict = {}
        self._db = None

    def rows(self, rel: str) -> list:
        if rel not in self._cache:
            out, p = [], self.data / rel
            if p.exists():
                with open(p, encoding="utf-8", errors="replace") as f:
                    for line in f:
                        try:
                            out.append(json.loads(line))
                        except ValueError:
                            continue
            self._cache[rel] = out
        return self._cache[rel]

    def json(self, rel: str, default):
        p = self.data / rel
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default

    def db(self) -> sqlite3.Connection:
        if self._db is None:
            uri = (self.data / "memory" / "nascence.db").resolve().as_uri() + "?mode=ro"
            self._db = sqlite3.connect(uri, uri=True)
        return self._db

    def whole(self, clipped: str, cap: int, ts: float = None) -> str:
        """The whole idle thought behind a log field cut at `cap` chars. Shorter than the cap = already whole."""
        clipped = clipped or ""
        if len(clipped) < cap:
            return clipped
        hits = {r["thought"] for r in self.rows("monologue_log.jsonl")
                if str(r.get("thought") or "").strip().startswith(clipped.strip())}
        if len(hits) != 1:
            raise Unrebuildable(f"text cut at {cap} chars: {len(hits)} whole candidates in monologue_log")
        return hits.pop()


def _age_text(ts: float, at: float) -> str:
    """core.evidence_recall._age_text as it read at the ruling time `at`."""
    d = max(0.0, (at - ts) / 86400.0)
    if d < 1:
        return "earlier today"
    if d < 2:
        return "yesterday"
    if d < 30:
        return f"{int(d)} days ago"
    return "a month ago" if d < 60 else f"{int(d / 30)} months ago"


def _one(found: list, what: str):
    if len(found) != 1:
        raise Unrebuildable(f"{len(found)} {what}")
    return found[0]


# ── builders: (logs, panel row) -> user text ──────────────────────────────────────────────────────────────────
def build_evidence(logs: Logs, p: dict) -> str:
    head, ts = p["context"].split(":", 1)[1], p["ts"]
    want = (p.get("v1"), p.get("v2"), p.get("how"))
    hits = {}
    for r in logs.rows("evidence_log.jsonl"):
        q = str(r.get("question") or "")
        if q[:len(head)] != head or not (-900 <= r.get("ts", 0) - ts <= 1):   # its ts is the ask, before the ruling
            continue
        for j in r.get("judged") or []:
            if (j.get("v1"), j.get("v2"), j.get("how")) == want:
                hits[(q, j["fragment_id"])] = j
    (q, fid), j = _one(list(hits.items()), "judged fragments with these votes")
    if len(q) >= 200:       # the evidence row cuts the question; the panel's own captures hold it whole
        q = _one(list({c["user"][len("QUESTION: "):].split("\n\nEPISODE (")[0] for c in logs.rows("judge_inputs_log.jsonl")
                       if c.get("key") == "bears" and c.get("user_len") == len(c.get("user") or "")
                       and str(c.get("user", "")).startswith("QUESTION: " + q)}), "whole questions for a cut one")
    row = logs.db().execute("select content, timestamp from memory_fragments where fragment_id=?", (fid,)).fetchone()
    if not row:
        raise Unrebuildable("fragment no longer in the memory store")
    return f"QUESTION: {q}\n\nEPISODE ({j['origin']}, {_age_text(row[1], ts)}): {row[0]}"


def build_pursuit(logs: Logs, p: dict) -> str:
    pid, ts = p["context"].split(":")[1], p["ts"]
    r = _one([x for x in logs.rows("pursuits_judged.jsonl")
              if x.get("pursuit_id") == pid and -1 <= x.get("ruled_ts", 0) - ts <= 10
              and x.get("how") == p.get("how") and x.get("verdict") == p.get("verdict")], "judged rows at this ruling")
    reg = logs.json("pursuits_active.json", [])
    reg = reg if isinstance(reg, list) else reg.get("pursuits") or reg.get("items") or []
    live = next((x for x in reg if x.get("id") == pid), None)
    if live is not None:
        from_q = str(live.get("question") or "")
        asked = str(live.get("question_text") or "")
        kinds = source_string("core/pursuits.py", "_ASKED_KINDS")       # driving_question()'s own rule
        pq = (asked if live.get("question_kind") in kinds and asked.strip() else from_q).strip()
        born = from_q.strip()
    else:
        pq = born = logs.whole(r.get("question") or "", 100).strip()
    ps = logs.whole(r.get("prior_standing") or "", 200).strip()
    if not ps or ps in (pq, born):     # J-2999: the birth thought counts as the pursuit itself
        ps = "same as the pursuit itself"
    thought = logs.whole(r.get("thought") or "", 200)
    # C-008's earlier-steps block did not exist in the frame (added 2026-12-02), so it is not rebuilt.
    return (f"PURSUIT: {pq}\n\nITS PRIOR POSITION: {ps}\n\nNEW THOUGHT: {thought}\n\n"
            "Does the thought advance the pursuit?")


def build_imagination(logs: Logs, p: dict) -> str:
    ts = p["ts"]
    s = _one([x for x in logs.rows("active_imagination_judge_shadow.jsonl")
              if abs(x.get("ts", 0) - ts) <= 2 and x.get("v1") == p.get("v1") and x.get("v2") == p.get("v2")],
             "shadow rows at this ruling")
    if len(s.get("seed") or "") >= 120:
        raise Unrebuildable("seed cut at 120 chars in the shadow row")
    found = logs.db().execute(
        "select content from memory_fragments where timestamp between ? and ? and content like '[Active imagination]%'",
        (ts - 5, ts + 30)).fetchall()
    content = _one(found, "stored contemplations at this ruling")[0]
    return f"Seed ({s['kind']}): {s['seed']}\n\nEntry:\n{content}"


def build_interrogation(logs: Logs, p: dict) -> str:
    head, ts = p["context"].split(":")[1], p["ts"]
    r = _one([x for x in logs.rows("self_interrogation_shadow.jsonl")
              if x.get("kind") == "interrogate" and str(x.get("cycle_id", "")).startswith(head)
              and -900 <= x.get("ts", 0) - ts <= 5], "interrogation rows")
    thought = logs.whole(r.get("thought") or "", 300)
    return f"ORIGINAL THOUGHT: \"{thought}\"\n\nREFLECTION: \"{r['reflection']}\""


def build_conflict(logs: Logs, p: dict) -> str:
    a, b = p["context"].split(":", 1)[1].split("|", 1)
    ts = p["ts"]
    hits = {(r["text_a"], r["text_b"]) for r in logs.rows("logs/goal_conflict_shadow.jsonl")
            if r.get("kind") == "inherent" and -900 <= r.get("ts", 0) - ts <= 5
            and str(r.get("a", "")).startswith(a) and str(r.get("b", "")).startswith(b)}
    ta, tb = _one(list(hits), "conflict rows for this pair")
    return f"FIRST: {ta}\n\nSECOND: {tb}"


def follow_calls(cargo: dict, q: str, q_id: str) -> list:
    """(key, system, user) for every panel call core.follow_line._judge makes on this cargo. No model is asked."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from core import follow_line as fl
    from core import judge_panel
    assert Path(fl.__file__).resolve().is_relative_to(ROOT), fl.__file__
    calls = []

    async def capture(system, user, key, context="", **kw):
        calls.append((key, system, user))
        return {"verdict": False, "how": "agreed"}

    saved = judge_panel.rule_detail, fl._note_cuts
    judge_panel.rule_detail, fl._note_cuts = capture, lambda *a: None
    try:
        asyncio.run(fl._judge(q, cargo, q_id))
    finally:
        judge_panel.rule_detail, fl._note_cuts = saved
    return calls


def build_follow(logs: Logs, p: dict) -> str:
    qid, ts = p["context"].split(":")[2], p["ts"]
    rows = [x for x in logs.rows("logs/follow_line_shadow.jsonl")
            if x.get("kind") == "would_return" and str(x.get("q_id", "")).startswith(qid)
            and -1 <= x.get("ts", 0) - ts <= 900]
    if not rows:
        raise Unrebuildable("no would_return row for this line")
    r = min(rows, key=lambda x: x["ts"])
    q = r["q"]
    if len(q) >= 220:       # the row cuts the claim; the evidence log keeps the whole question the line asked
        q = _one(list({str(x["question"]).strip() for x in logs.rows("evidence_log.jsonl")
                       if str(x.get("question") or "").strip().startswith(r["q"].strip())}), "whole claims for this line")
    cargo = dict(r["cargo"])
    cargo["grounds"] = [whole_ground(logs, g) for g in cargo.get("grounds") or []]     # the row cuts grounds at 120
    users = [u for k, _, u in follow_calls(cargo, q, r["q_id"]) if k == p["key"]]
    return _one(users, f"'{p['key']}' panel calls on this line (grounds were sent in groups)")


def whole_ground(logs: Logs, g: dict) -> dict:
    text = g.get("text") or ""
    if len(text) < 120:
        return g
    row = logs.db().execute("select content from memory_fragments where fragment_id=?", (g.get("fragment_id"),)).fetchone()
    if not row or not row[0].startswith(text):
        raise Unrebuildable("a ground is cut at 120 chars and its fragment is gone or changed")
    return g | {"text": row[0]}


BUILDERS = {"evidence|bears": build_evidence, "pursuit|advances": build_pursuit, "follow_line": build_follow,
            "active_imagination_novelty|genuine": build_imagination,
            "self_interrogation|genuine": build_interrogation, "goal_conflict|conflict": build_conflict}


def system_for(stratum: str, key: str) -> str:
    if stratum == "follow_line":
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from core import follow_line as fl
        return getattr(fl, FOLLOW_SYSTEM[key])
    return source_string(*SYSTEM_AT[stratum])


def stratum_of(row: dict) -> "str | None":
    fam = str(row.get("context") or "").split(":")[0]
    if fam == "follow_line" and row.get("key") in FOLLOW_SYSTEM:
        return "follow_line"
    s = f"{fam}|{row.get('key')}"
    return s if s in BUILDERS else None


def captured(logs: Logs, p: dict) -> "dict | None":
    """The panel's own input row for this ruling, only when it holds the whole user text."""
    near = [c for c in logs.rows("judge_inputs_log.jsonl")
            if c.get("key") == p["key"] and abs(c.get("ts", 0) - p["ts"]) <= 1.0
            and str(c.get("context", ""))[:40] == str(p.get("context", ""))[:40]
            and c.get("v1") == p.get("v1") and c.get("v2") == p.get("v2")
            and c.get("user_len") == len(c.get("user") or "")]
    return near[0] if len(near) == 1 else None


_LABELS = re.compile(r"(?=\n\n(?:ITS PRIOR POSITION: |NEW THOUGHT: |Does the thought advance|EPISODE \())")


def is_cut_of(logged: str, whole: str) -> bool:
    """True when `logged` is `whole` with nothing but field ends missing (the old builders' length cuts)."""
    a, b = _LABELS.split(logged), _LABELS.split(whole)
    return len(a) == len(b) and all(y.startswith(x.rstrip().rstrip(".\u2026").rstrip()) for x, y in zip(a, b))


def case_input(logs: Logs, stratum: str, p: dict) -> "tuple[str, str]":
    """(source, user text) for one ruling."""
    cap = captured(logs, p)
    try:
        built = BUILDERS[stratum](logs, p)
    except Unrebuildable:
        if cap:
            return "captured", cap["user"]
        raise
    if cap is None:
        return "rebuilt", built
    if cap["user"] == built:
        return "captured", built
    return ("rebuilt_whole", built) if is_cut_of(cap["user"], built) else ("captured", cap["user"])


def build_case(logs: Logs, panel: dict, sha_seen: dict, stratum: str, cid: str) -> dict:
    ts, key = cid.split("|")
    case = {"id": cid, "stratum": stratum, "key": key}
    try:
        p = panel.get((float(ts), key))
        if p is None:
            raise Unrebuildable("ruling no longer in judge_panel_log")
        system = system_for(stratum, key)
        then = sha_seen.get((str(p["context"]).split(":")[0], key), set())
        if then and _sha(system) not in then:
            raise Unrebuildable("system prompt has changed since the ruling")
        source, user = case_input(logs, stratum, p)
        case.update(source=source, system=system, user=user, system_checked=bool(then))
    except Unrebuildable as exc:
        case.update(source="unrebuildable", reason=str(exc))
    return case


def replace_unrebuildable(logs: Logs, panel: dict, sha_seen: dict, cases: list, sampled: set, floor: int = 10) -> dict:
    """D-1523 (a): each unrebuildable case is swapped, in place, for a row of the same stratum and frame: the unsampled
    rows shuffled with seed 5249, the first ones that rebuild. The walk goes on until `floor` rebuildable rows are
    found, so the ruling's own defeater (a pool under 10) is checked. Returns what was drawn, per stratum."""
    report = {}
    for stratum in dict.fromkeys(c["stratum"] for c in cases if c["source"] == "unrebuildable"):
        slots = [i for i, c in enumerate(cases) if c["stratum"] == stratum and c["source"] == "unrebuildable"]
        pool = sorted({f"{ts}|{key}" for (ts, key), r in panel.items()
                       if isinstance(ts, (int, float)) and FRAME[0] <= ts < FRAME[1]
                       and r.get("how") != "unavailable" and stratum_of(r) == stratum} - sampled)
        random.Random(SEED).shuffle(pool)
        found, tried = [], 0
        for cid in pool:
            if len(found) >= max(floor, len(slots)):
                break
            tried += 1
            case = build_case(logs, panel, sha_seen, stratum, cid)
            if case["source"] != "unrebuildable":
                found.append(case)
        done = []
        for i, new in zip(slots, found):
            new.update(replaces=cases[i]["id"], replaces_reason=cases[i]["reason"])
            cases[i] = new
            done.append({"old": new["replaces"], "new": new["id"]})
        report[stratum] = {"needed": len(slots), "pool": len(pool), "tried": tried, "rebuildable_found": len(found),
                           "replaced": done}
    return report


def build_cases(data: Path, sample: dict, replace: bool = False, report: "dict | None" = None) -> list:
    logs = Logs(data)
    panel = {(r.get("ts"), r.get("key")): r for r in logs.rows("judge_panel_log.jsonl")}
    sha_seen: dict = {}
    for c in logs.rows("judge_inputs_log.jsonl"):
        if FRAME[0] <= c.get("ts", 0) < FRAME[1]:
            sha_seen.setdefault((str(c.get("context", "")).split(":")[0], c.get("key")), set()).add(c.get("sys_sha"))
    out = [build_case(logs, panel, sha_seen, stratum, cid)
           for stratum, ids in sample["ids"].items() for cid in ids]
    if replace:
        got = replace_unrebuildable(logs, panel, sha_seen, out, {c["id"] for c in out})
        if report is not None:
            report.update(got)
    return out


def validate(data: Path, per_stratum: int = 200) -> dict:
    """Builder fidelity: on in-frame rulings whose input WAS captured, does the builder give the same text, or the whole text the logged one is a cut of?"""
    logs = Logs(data)
    panel: dict = {}
    for r in logs.rows("judge_panel_log.jsonl"):
        if FRAME[0] <= r.get("ts", 0) < FRAME[1] and r.get("how") != "unavailable" and stratum_of(r):
            panel.setdefault(stratum_of(r), []).append(r)
    res = {}
    for stratum, rows in panel.items():
        n = same = cut = diff = no = 0
        for p in reversed(rows):
            cap = captured(logs, p)
            if cap is None:
                continue
            n += 1
            try:
                built = BUILDERS[stratum](logs, p)
                if built == cap["user"]:
                    same += 1
                elif is_cut_of(cap["user"], built):
                    cut += 1
                else:
                    diff += 1
            except Unrebuildable:
                no += 1
            if n >= per_stratum:
                break
        res[stratum] = {"captured_checked": n, "exact": same, "logged_was_cut": cut, "different": diff, "unrebuildable": no}
    return res


# ── ruling and sealing ────────────────────────────────────────────────────────────────────────────────────────
async def _panel_ask(system: str, user: str, key: str) -> dict:
    from core import judge_panel
    d = await judge_panel.rule_detail(system, user, key, context="docket_sealed:J-5580",
                                      tiebreak_url=judge_panel.JUDGE_1)     # no call leaves the lab's lanes
    return {k: d.get(k) for k in ("v1", "v2", "verdict", "how")}


THIRD_URL = "http://127.0.0.1:11442"      # gemma-4-26B: another family than the panel's falcon


async def _third_ask(system: str, user: str, key: str) -> dict:
    import aiohttp
    from core import judge_panel
    async with aiohttp.ClientSession() as session:
        v, _why, err, _s = await judge_panel._ask(session, THIRD_URL, system, user, key, timeout=900)
    return {"verdict": v, "how": "single" if v is not None else "unavailable", **({"err": err} if err else {})}


def seal(cases: list, out: Path, ask, now: float = None, judge: str = "") -> dict:
    """One blind ruling per rebuildable case, then the seal. Refuses to overwrite an existing seal. Each ruling is
    written to <out>.partial.jsonl as it is made, so a stopped run goes on where it was (same cases, same judge)."""
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"{out} already sealed")
    todo = [c for c in cases if c["source"] != "unrebuildable"]

    part, stamp = out.with_suffix(".partial.jsonl"), [_sha256(cases), judge]
    kept = {}
    if part.exists():
        kept = {r["id"]: r["ruling"] for r in read_cases(part) if r["stamp"] == stamp}
    part.parent.mkdir(parents=True, exist_ok=True)

    async def run():
        got = {}
        for c in todo:
            d = kept.get(c["id"])
            if d is None:
                d = await ask(c["system"], c["user"], c["key"])
                if d.get("how") == "unavailable":
                    raise RuntimeError(f"judges unavailable at {c['id']} ({d.get('err')}); nothing sealed")
                with open(part, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"id": c["id"], "stamp": stamp, "ruling": d}) + "\n")
            got[c["id"]] = d
        return got

    rulings = asyncio.run(run())
    body = {"job": "J-5580", "sealed_utc": datetime.fromtimestamp(now or time.time(), timezone.utc).isoformat(),
            "cases_sha256": _sha256(cases), "n_rulings": len(rulings), "judge": judge,
            "unrulable": [c["id"] for c in cases if c["source"] == "unrebuildable"], "rulings": rulings}
    body["seal_sha256"] = _sha256(body)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "x", encoding="utf-8") as f:
        json.dump(body, f, indent=1, ensure_ascii=False)
    part.unlink(missing_ok=True)
    return body


def verify(cases: list, sealed: dict) -> bool:
    body = {k: v for k, v in sealed.items() if k != "seal_sha256"}
    return _sha256(body) == sealed.get("seal_sha256") and _sha256(cases) == sealed.get("cases_sha256")


def read_cases(path: Path) -> list:
    return [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["build", "validate", "rule", "verify"])
    ap.add_argument("--data-dir", type=Path, default=ROOT / "data")
    ap.add_argument("--cases", type=Path, default=OUT_DIR / "cases.jsonl")
    ap.add_argument("--sealed", type=Path, default=None, help="default: sealed.json (panel) / sealed_third.json")
    ap.add_argument("--judge", choices=["panel", "third"], default="panel")
    ap.add_argument("--replace", action="store_true", help="build: D-1523 (a) replacement rows")
    ap.add_argument("--run", action="store_true", help="rule: really call the judge hubs")
    ap.add_argument("--allow-missing", action="store_true", help="rule: seal although some rows are unrebuildable")
    a = ap.parse_args(argv)
    a.sealed = a.sealed or OUT_DIR / ("sealed.json" if a.judge == "panel" else "sealed_third.json")
    if a.cmd == "build":
        drawn: dict = {}
        cases = build_cases(a.data_dir, json.loads(SAMPLE.read_text(encoding="utf-8")), a.replace, drawn)
        a.cases.parent.mkdir(parents=True, exist_ok=True)
        with open(a.cases, "w", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps(c, ensure_ascii=False) + "\n" for c in cases)
        tally: dict = {}
        for c in cases:
            t = tally.setdefault(c["stratum"], {})
            label = c["source"] if c["source"] != "unrebuildable" else f"unrebuildable: {c['reason']}"
            t[label] = t.get(label, 0) + 1
        print(json.dumps(tally, indent=1))
        if drawn:
            (a.cases.parent / "replacements.json").write_text(json.dumps(
                {"decision": "D-1523", "seed": SEED, "strata": drawn}, indent=1), encoding="utf-8")
            print(json.dumps({k: {x: v[x] for x in ("needed", "pool", "tried", "rebuildable_found")}
                              for k, v in drawn.items()}))
        print(f"{sum(c['source'] != 'unrebuildable' for c in cases)}/{len(cases)} cases -> {a.cases}")
        return 0
    if a.cmd == "validate":
        print(json.dumps(validate(a.data_dir), indent=1))
        return 0
    cases = read_cases(a.cases)
    if a.cmd == "verify":
        ok = verify(cases, json.loads(a.sealed.read_text(encoding="utf-8")))
        print("seal OK" if ok else "seal BROKEN")
        return 0 if ok else 1
    missing = sum(c["source"] == "unrebuildable" for c in cases)
    if not a.run or (missing and not a.allow_missing):
        print(f"not run: {len(cases) - missing} cases ready, {missing} unrebuildable. "
              "Needs --run (local judge hubs); with unrebuildable rows also --allow-missing.")
        return 2
    sys.path.insert(0, str(ROOT))
    from core import judge_panel                                  # core before lab_env (path hijack)
    assert Path(judge_panel.__file__).resolve().is_relative_to(ROOT), judge_panel.__file__
    scratch = Path(tempfile.mkdtemp(prefix="J-5580_panel_"))
    judge_panel._LOG, judge_panel._INPUTS_LOG = scratch / "judge_panel_log.jsonl", scratch / "judge_inputs_log.jsonl"
    judge_panel._DATA = scratch
    sys.path.append(str(Path.home() / ".claude" / "skills" / "job-queue"))
    from lab_env import isolate                                   # an empty store: nothing here may reach his memory
    ask, judge = ((_panel_ask, f"panel {judge_panel.JUDGE_1_MODEL} {judge_panel.JUDGE_1}, asked once (D-1453)")
                  if a.judge == "panel" else (_third_ask, f"third gemma-4-26b-a4b {THIRD_URL}"))
    with isolate(db="empty", telemetry=True):
        body = seal(cases, a.sealed, ask, judge=judge)
    print(f"sealed {body['n_rulings']} rulings at {body['sealed_utc']} sha256={body['seal_sha256']}; panel logs: {scratch}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
