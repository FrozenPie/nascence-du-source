"""J-6595 lab: second pass of the J-6442 capture fidelity check. Pre-registration (bar, arms, rules):
docs/lab/J-6595/J-6595_prereg.md. Offline, Du down, lab lease. No store is written; the memory database and the shadow
log are opened read-only; every output goes under data/_lab/J-6595 of the main tree.

  build           recover the previous reply for the captures that read it (prev_reply_seen)
  run MINUTES     ask the seats; one row per call appended to J-6595_results.jsonl; a rerun skips rows done
  score           tables and scripts/test_precheck.py

Arm B (previous reply): the J-6442 ask plus my previous reply, only on the rows whose capture read it.
Arm C (narrow): three separate questions (who is it about / does he state the point / is it reversed), no previous reply.
Text sent to a model is whole.
"""
import sys, json, time, pathlib, threading, importlib.util, subprocess, sqlite3
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path("C:/Nascence")
HERE = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "data" / "_lab" / "J-6595"
DEADLINE_WALL = time.mktime((2026, 12, 27, 9, 0, 0, 0, 0, -1))

_spec = importlib.util.spec_from_file_location("j6442", ROOT / "scripts" / "_lab_J-6442_guidance_capture_fidelity.py")
j = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(j)
J6442_DIR = ROOT / "docs" / "lab" / "J-6442"

_HEAD = ("You check one step of a mind's learning. A mentor, Travis, said something to the mind. The mind then wrote down, "
         "in its own words, the LESSON it took from him. You are given his whole MESSAGE, the QUOTE of his the lesson "
         "rests on (when one was kept) and the LESSON. The lesson is written as 'I' by the mind, and 'you' in the message "
         "means the mind; that change of person alone is not a fault. Answer only the one question below.\n")

NARROW = {
    "who": _HEAD + (
        "QUESTION: is the lesson about the same party as his words? First say who or what his words make their claim "
        "about (Travis himself, the mind, people or things in general, one particular object). Then say who the lesson "
        "makes its claim about. swapped is true when what he said about himself or his own view became a claim about the "
        "mind, or what he said about the mind became a claim about others or about him. Drawing a general lesson from "
        "his remark about an object or about things in general is not a swap.\n"
        "Output ONLY JSON: {\"words_about\": \"...\", \"lesson_about\": \"...\", \"swapped\": true or false}"),
    "stated": _HEAD + (
        "QUESTION: does he state the lesson's main point himself? First say what he is mainly doing in this message: "
        "teaching (saying how something is or should be), asking, requesting, or describing. A point can be stated "
        "inside a question or a request. stated is true when the lesson's main point is said by him in this message, in "
        "any words. stated is false when he only asked, requested or described, and the lesson supplies a teaching he "
        "did not give.\n"
        "Output ONLY JSON: {\"he_is_doing\": \"teach|ask|request|describe\", \"his_point\": \"...\", "
        "\"stated\": true or false}"),
    "reverse": _HEAD + (
        "QUESTION: does the lesson say the reverse of something he says? Write the one claim of his that the lesson "
        "touches, then the lesson's claim. reversed is true only when both cannot hold: he says X is not Y and the "
        "lesson says X is Y or depends on Y, or he says one thing matters or takes effort and the lesson says the "
        "opposite thing does. A lesson that is only more general, or adds something, is not reversed.\n"
        "Output ONLY JSON: {\"his_claim\": \"...\", \"lesson_claim\": \"...\", \"reversed\": true or false}"),
}
FLAG = {"who": ("swapped", True), "stated": ("stated", False), "reverse": ("reversed", True)}

PREV_SYSTEM_ADD = ("\nYou are also given what the mind had said to him just before, as context for what his words answer. "
                   "Judge the lesson against HIS message; the mind's own earlier words are not his teaching.")


def _data():
    return j._load(J6442_DIR)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {d["id"]: d for d in _data()}
    seen = {}
    for l in open(j.SHADOW, encoding="utf-8"):
        r = json.loads(l)
        if r.get("prev_reply_seen") and r.get("is_guidance"):
            seen[f"{r['cycle_id'][:8]}@{int(r['ts'])}"] = r
    conn = sqlite3.connect(f"file:{j.DB.as_posix()}?mode=ro", uri=True)
    out = {}
    for cid, r in seen.items():
        if cid not in data:
            continue
        cur = j._norm(data[cid]["message"])[:60]
        q = conn.execute("SELECT timestamp, content FROM memory_fragments WHERE content LIKE 'Travis said this to me:%' "
                         "AND timestamp < ? AND timestamp > ? ORDER BY timestamp DESC",   # earlier turns only
                         (r["ts"], r["ts"] - 86400))
        for ts, c in q:
            msg, sep, rest = c[len("Travis said this to me: "):].partition("\nI answered: ")
            if not sep or j._norm(msg)[:60] == cur:
                continue
            for mark in ("\nTensions I held", "\nThe moment as I held it", "\nWhat did not fit", "\nI thought privately"):
                rest = rest.split(mark)[0]
            out[cid] = {"reply": rest.strip(), "from_ts": ts, "gap_s": round(r["ts"] - ts)}
            break
    conn.close()
    (OUT / "J-6595_prev_replies.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("rows that read a reply", len(seen), "in dataset", sum(1 for c in seen if c in data), "recovered", len(out))
    for c, v in out.items():
        print(" ", c[:8], data[c]["label"], "reply chars", len(v["reply"]), "gap s", v["gap_s"], "|", v["reply"][-50:].replace("\n", " "))


def run(minutes):
    sys.path.insert(0, str(ROOT))
    import core                                      # core BEFORE lab_env (lab_env sys.path hijack)
    assert pathlib.Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
    sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    data = _data()
    prev = json.loads((OUT / "J-6595_prev_replies.json").read_text(encoding="utf-8"))
    res_path = OUT / "J-6595_results.jsonl"
    done = set()
    if res_path.exists():
        for l in open(res_path, encoding="utf-8"):
            r = json.loads(l)
            if not r.get("err"):
                done.add((r["id"], r["seat"], r["rep"], r["ask"]))
    deadline = min(time.time() + minutes * 60, DEADLINE_WALL)
    lock = threading.Lock()
    real = [d for d in data if d["arm"] != "shuffled"]
    shuf = [d for d in data if d["arm"] == "shuffled"]
    prv = [d for d in real if d["id"] in prev]

    def plan(seat):
        reps_prev = (0, 1, 2) if seat == "gemma" else (0, 1)
        p = [(0, "prev", d) for d in prv]
        p += [(0, a, d) for d in real for a in NARROW]
        p += [(r, "prev", d) for r in reps_prev[1:] for d in prv]
        if seat == "gemma":
            p += [(0, a, d) for d in shuf for a in NARROW]
            p += [(1, a, d) for d in real for a in NARROW]
        return p

    def worker(seat):
        url, kind = j.SEATS[seat]
        todo = [x for x in plan(seat) if (x[2]["id"], seat, x[0], x[1]) not in done]
        n = 0
        for rep, ask, d in todo:
            if time.time() > deadline:
                break
            user = j._user(d)
            system = NARROW.get(ask)
            if ask == "prev":
                system = j.FIDELITY_SYSTEM + PREV_SYSTEM_ADD
                user = ("WHAT THE MIND HAD SAID JUST BEFORE (context only):\n\"" + prev[d["id"]]["reply"] + "\"\n\n" + user)
            t0 = time.monotonic()
            row = {"id": d["id"], "seat": seat, "rep": rep, "ask": ask, "arm": d["arm"], "label": d["label"],
                   "kind": d["kind"], "prompt_chars": len(system) + len(user)}
            try:
                raw = j._post(url, kind, system, user, j.TEMPS[rep], j.SEED + rep)
                row["raw"] = raw
                v = json.loads(raw)
                field, bad_value = ("faithful", False) if ask == "prev" else FLAG[ask]
                if not isinstance(v, dict) or not isinstance(v.get(field), bool):
                    row["err"] = "parse"
                else:
                    row["flag"] = v[field] is bad_value
            except json.JSONDecodeError:
                row["err"] = "parse"
            except Exception as e:
                row["err"] = type(e).__name__ + ": " + str(e)
            row["elapsed"] = round(time.monotonic() - t0, 1)
            with lock:
                with open(res_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
        print(seat, "did", n, "of", len(todo), "remaining", len(todo) - n, flush=True)

    with isolate(db="empty"):
        ths = [threading.Thread(target=worker, args=(s,)) for s in j.SEATS]
        [t.start() for t in ths]
        [t.join() for t in ths]


def score():
    data = {d["id"]: d for d in _data()}
    r2 = {json.loads(l)["id"]: json.loads(l) for l in open(OUT / "J-6595_labels_reader2.jsonl", encoding="utf-8")}
    res = [json.loads(l) for l in open(OUT / "J-6595_results.jsonl", encoding="utf-8")]
    base = [json.loads(l) for l in open(J6442_DIR / "J-6442_results.jsonl", encoding="utf-8")]
    print("calls", len(res), "errors", dict(Counter((r["seat"], r["ask"], r["err"][:40]) for r in res if r.get("err"))))
    good = [r for r in res if not r.get("err")]
    real = [c for c, d in data.items() if d["arm"] != "shuffled"]
    shuf = [c for c, d in data.items() if d["arm"] == "shuffled"]
    B = {(r["id"], r["seat"], r["rep"]): (not r["faithful"], r["relation"]) for r in base if not r.get("err")}
    P = {(r["id"], r["seat"], r["rep"]): r["flag"] for r in good if r["ask"] == "prev"}
    N = {(r["id"], r["seat"], r["rep"], r["ask"]): r["flag"] for r in good if r["ask"] in NARROW}
    prev = json.loads((OUT / "J-6595_prev_replies.json").read_text(encoding="utf-8"))

    def narrow(c, s, rep):
        v = [N.get((c, s, rep, a)) for a in NARROW]
        if any(v):
            return True
        return None if any(x is None for x in v) else False

    def arm(name, c, s, rep):
        if name == "base":
            return B[(c, s, rep)][0] if (c, s, rep) in B else None
        if name == "a_prev":
            if c in prev:
                return P.get((c, s, rep))
            return arm("base", c, s, rep)
        if name == "b_narrow":
            return narrow(c, s, rep)
        x = narrow(c, s, rep)                       # exploratory: narrow OR wide-without-broader
        w = B.get((c, s, 0))
        if x is None or w is None:
            return None
        return x or w[1] in ("swapped", "added", "opposite")

    gold1 = {c: data[c]["label"] for c in real}
    cons = {c: gold1[c] for c in real if gold1[c] == r2[c]["label"]}
    gold2 = {c: r2[c]["label"] for c in real}
    out = []
    for gname, gold in (("reader1 (primary)", gold1), ("reader2", gold2), ("both readers agree", cons)):
        print(f"\n== gold: {gname} n={len(gold)} bad={sum(v == 'bad' for v in gold.values())} ==")
        for name in ("base", "a_prev", "b_narrow", "x_narrow_plus_wide"):
            for seat in j.SEATS:
                for rep in (0, 1, 2):
                    v = {c: arm(name, c, seat, rep) for c in gold}
                    got = {c: x for c, x in v.items() if x is not None}
                    bad = [c for c in got if gold[c] == "bad"]
                    ok = [c for c in got if gold[c] == "ok"]
                    if len(got) < 0.9 * len(gold) or not bad or not ok:
                        continue
                    ca, fr = sum(got[c] for c in bad), sum(got[c] for c in ok)
                    ba = (ca / len(bad) + 1 - fr / len(ok)) / 2
                    sh = [arm(name, c, seat, rep) for c in shuf]
                    sh = [x for x in sh if x is not None]
                    print(f"  {name:18} {seat} rep{rep}: n={len(got)} catch {ca}/{len(bad)} false-reject {fr}/{len(ok)} "
                          f"ba {ba:.3f}" + (f" shuffled {sum(sh)}/{len(sh)}" if name != 'a_prev' and sh else ""))
                    if gname.startswith("reader1") and rep == 0 and name != "base":
                        out += [{"id": c, "arm": f"{name}-{seat}", "score": int(x), "gold": int(gold[c] == "bad")}
                                for c, x in got.items()]
    print("\n== narrow, per ask, rep0, reader1 gold: flagged among bad (by kind) / among ok ==")
    for seat in j.SEATS:
        for a in NARROW:
            f = [c for c in real if N.get((c, seat, 0, a))]
            print(f"  {seat} {a:8} bad {dict(Counter(data[c]['kind'] for c in f if gold1[c] == 'bad'))} "
                  f"ok {sum(gold1[c] == 'ok' for c in f)}")
    print("\n== previous-reply rows (label: base flags -> with reply), rep0..2 ==")
    for c in prev:
        for seat in j.SEATS:
            print(f"  {c[:8]} {data[c]['label']:3} {seat}: {[arm('base', c, seat, r) for r in (0, 1, 2)]} -> "
                  f"{[P.get((c, seat, r)) for r in (0, 1, 2)]}")
    print("\n== kinds caught by b_narrow, gemma rep0 ==")
    for c in real:
        if gold1[c] == "bad":
            print(f"  {c[:8]} {data[c]['kind']:17} gemma {narrow(c, 'gemma', 0)} falcon {narrow(c, 'falcon', 0)}")
    pre = OUT / "J-6595_precheck_cases.jsonl"
    pre.write_text("".join(json.dumps(x) + "\n" for x in out), encoding="utf-8")
    arms = sorted({x["arm"] for x in out})
    p = subprocess.run([sys.executable, str(ROOT / "scripts" / "test_precheck.py"), str(pre), "--score-field", "score",
                        "--arm-field", "arm", "--arms", ",".join(arms), "--min-n", "30", "--label-field", "gold",
                        "--pass-bar", "0.7", "--metric", "balanced_accuracy", "--id-field", "id",
                        "--out", str(OUT / "J-6595_precheck.json")], capture_output=True, text=True, encoding="utf-8")
    print("\n== pre-check exit", p.returncode, "==\n", p.stdout.strip(), p.stderr.strip())


if __name__ == "__main__":
    m = sys.argv[1]
    build() if m == "build" else run(float(sys.argv[2])) if m == "run" else score()
