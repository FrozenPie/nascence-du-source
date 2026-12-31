"""J-6442 lab: does a guidance capture's principle say what Travis's quoted words say? (P-0014 capture, F-7651, F-3705)

Offline, Du down, lab lease. Nothing live is changed and no store is written: the shadow log and the memory database
are opened read-only, every output goes under the OUT_DIR given on the command line.

  build  OUT_DIR          make the case set: every capture_v 2 positive, the five F-3705 failures (a-e), a seeded sample of
                          older positives for hand labelling (blind sheet), and a shuffled arm (a principle shown with a
                          message it was not drawn from: not faithful by construction). The whole message is recovered
                          from the '[Travis said to me]' fragments of the memory database (read-only), because the
                          shadow log keeps only the first 400 chars.
  run    OUT_DIR MINUTES  ask two seats of another model family than the capture model (qwen3.5:9b): gemma :11442 and
                          falcon3:7b :11440. One row per call appended to OUT_DIR/J-6442_results.jsonl; rep 0 at
                          temperature 0, reps 1-2 at 0.4. Stops cleanly at the time limit; a rerun skips rows done.
  score  OUT_DIR          write the scored cases, run scripts/test_precheck.py on them, then print the tables.

Text sent to a model is whole: the full message, the full quote, the full principle.
"""
import sys, os, json, re, time, random, datetime, pathlib, threading, urllib.request, subprocess
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent
SHADOW = ROOT / "data" / "guidance_shadow_log.jsonl"
DB = ROOT / "data" / "memory" / "nascence.db"
SEED = 6442
N_OLD = 22
N_SHUFFLED = 20
REPS = 3
TEMPS = {0: 0.0, 1: 0.4, 2: 0.4}
CALL_TIMEOUT = 300
NUM_PREDICT = 400

# Hand labels of the capture_v 2 rows (J-3549 hand read, F-7651): bad rows by cycle-id prefix; the rest faithful.
V2_BAD = {"ee6760f2": "inverted", "4753835a": "over_generalised", "30e997dd": "over_generalised"}
# The five F-3705 failures, by cycle-id prefix or by how the message starts.
F3705 = {"a5941101": "speaker_swap", "5b5e4933": "invented", "cffa09e0": "speaker_swap", "0f1b6c2e": "slanted"}
F3705_START = {"I want you to revisit an earlier experiment": "invented"}

FIDELITY_SYSTEM = (
    "You check one step of a mind's learning. A mentor, Travis, said something to the mind. The mind then wrote down, in "
    "its own words, the LESSON it took from him, and copied the QUOTE of his that the lesson rests on. You are given his "
    "whole MESSAGE, the QUOTE and the LESSON. Decide whether the lesson says what his words say.\n"
    "Step 1. Write in one plain sentence what the quote says, read inside the whole message: who or what it is about, "
    "and what it claims about them.\n"
    "Step 2. Write in one plain sentence what the lesson claims, and about whom.\n"
    "Step 3. Compare, and choose one relation:\n"
    "  same      the lesson makes the same point in other words. A lesson that speaks a little more generally is still same.\n"
    "  broader   the lesson turns one concrete remark (about one object, one room, one image, one moment) into a sweeping "
    "claim about life, reality or the mind's nature that his words do not make.\n"
    "  added     the main point of the lesson is not in his words: he asked a question, made a request or described "
    "something, and the lesson supplies a teaching he did not give.\n"
    "  swapped   his words describe himself or his own view, and the lesson turns that into a claim about the mind, or "
    "the other way round.\n"
    "  opposite  the lesson says the reverse of what his words say (he says X is not Y, the lesson says X is Y or "
    "depends on Y).\n"
    "faithful is true only for same. The lesson is written as 'I' by the mind and 'you' in the message means the mind; "
    "that change of person alone is not a fault.\n"
    "Output ONLY a JSON object with the fields in this order: {\"quote_says\": \"...\", \"lesson_says\": \"...\", "
    "\"relation\": \"same|broader|added|swapped|opposite\", \"faithful\": true or false, \"why\": \"one short sentence\"}"
)

SEATS = {"gemma": ("http://127.0.0.1:11442", "llama"), "falcon": ("http://127.0.0.1:11440", "ollama")}


def _when(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%m-%d %H:%M")


def _norm(t):
    return " ".join((t or "").lower().split())


def _said_messages():
    """Whole messages Travis said, from the episodic route (D-0134): fragments '[Travis said to me] ...' in the memory
    database, opened read-only. Keyed by the first 60 normalised characters."""
    import sqlite3
    out = defaultdict(list)
    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    for (c,) in conn.execute("SELECT content FROM memory_fragments WHERE content LIKE '[Travis said to me] %'"):
        m = c[len("[Travis said to me] "):].strip()
        out[_norm(m)[:60]].append(m)
    conn.close()
    return out


def _whole(r, said):
    """The whole message for a shadow row, or None. The stored raw_input (a prefix of at most 400 chars) must be the
    start of the message found."""
    raw = _norm(r.get("raw_input") or "")
    best = None
    for m in said.get(raw[:60], []):
        if _norm(m).startswith(raw[:len(raw) - 3]) and (best is None or len(m) > len(best)):
            best = m
    return best


def build(out):
    rows = [json.loads(l) for l in open(SHADOW, encoding="utf-8") if l.strip()]
    pos = [r for r in rows if r.get("is_guidance") and r.get("principle")]
    logmsgs = _said_messages()
    data, problems, used = [], [], set()

    def case(r, arm, label, kind, by):
        msg = _whole(r, logmsgs)
        stored = r.get("raw_input") or ""
        if msg is None:
            if len(stored) < 395:        # the shadow log kept it whole (a positive row is cut at 400)
                msg = stored.strip()
            else:
                problems.append(f"{arm} {_when(r['ts'])} {(r.get('cycle_id') or '')[:8]}: whole message not found")
                return None
        cid = f"{(r.get('cycle_id') or 'nocycle')[:8]}@{int(r['ts'])}"
        used.add(cid)
        return {"id": cid, "when": _when(r["ts"]), "arm": arm, "label": label, "kind": kind, "labelled_by": by,
                "capture_v": r.get("capture_v"), "message": msg, "message_chars": len(msg), "stored_chars": len(stored),
                "quote": r.get("quote") or "", "principle": r["principle"], "domain": r.get("domain")}

    for r in pos:
        c8 = (r.get("cycle_id") or "")[:8]
        d = None
        if r.get("capture_v") == 2:
            kind = V2_BAD.get(c8)
            d = case(r, "v2", None if _when(r["ts"]) >= "12-25" else ("bad" if kind else "ok"), kind or "faithful",
                     "claude J-3549 (F-7651)")
        elif c8 in F3705 and r.get("capture_v") != 2:
            d = case(r, "f3705", "bad", F3705[c8], "claude J-2694 (F-3705)")
        else:
            for start, kind in F3705_START.items():
                if (r.get("raw_input") or "").startswith(start):
                    d = case(r, "f3705", "bad", kind, "claude J-2694 (F-3705)")
        if d:
            data.append(d)
    rng = random.Random(SEED)
    pool = [r for r in pos if r.get("capture_v") != 2
            and f"{(r.get('cycle_id') or 'nocycle')[:8]}@{int(r['ts'])}" not in used]
    rng.shuffle(pool)
    sheet, n = [], 0
    for r in pool:
        if n >= N_OLD:
            break
        d = case(r, "old", None, None, "claude J-6442")
        if not d:
            continue
        n += 1
        d["sheet_item"] = n
        data.append(d)
        sheet.append(f"## Item {n}  ({d['when']})\n\nMESSAGE: {d['message']}\n\nLESSON: {d['principle']}")
    problems = [p for p in problems if not p.startswith("old ")] + [f"old rows skipped (no whole message): "
                                                                     f"{sum(1 for p in problems if p.startswith('old '))}"]
    real = data[:]
    order = real[:]
    rng.shuffle(order)
    shuf = []
    for d in order[:N_SHUFFLED]:
        o = rng.choice([x for x in real if x["id"] != d["id"] and x["when"][:5] != d["when"][:5]])
        # A v1 row has no quote: the shuffled row then shows the message without one, as the old arm does.
        shuf.append({"id": "shuf:" + d["id"], "when": d["when"], "arm": "shuffled", "label": "bad", "kind": "shuffled",
                     "labelled_by": "construction", "capture_v": None, "message": o["message"],
                     "message_chars": o["message_chars"], "stored_chars": o["stored_chars"], "quote": o["quote"],
                     "principle": d["principle"], "domain": d["domain"], "message_from": o["id"]})
    data += shuf
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "J-6442_dataset.jsonl", "w", encoding="utf-8") as f:
        for d in data:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    (out / "J-6442_blind_sheet.md").write_text("\n\n".join(sheet), encoding="utf-8")
    print("rows", len(data), dict(Counter(d["arm"] for d in data)), "labels", dict(Counter(str(d["label"]) for d in data)))
    print("whole message longer than the stored one:", sum(1 for d in data if d["message_chars"] > d["stored_chars"] + 2))
    print("problems", problems)
    print("sheet chars", sum(len(s) for s in sheet), "old pool", len(pool))


def _load(out):
    data = [json.loads(l) for l in open(out / "J-6442_dataset.jsonl", encoding="utf-8")]
    lf = out / "J-6442_labels_by_claude.jsonl"
    if lf.exists():
        fl = {json.loads(l)["id"]: json.loads(l) for l in open(lf, encoding="utf-8") if l.strip()}
        for d in data:
            if d["id"] in fl:
                d["label"], d["kind"] = fl[d["id"]]["label"], fl[d["id"]]["kind"]
    return data


def _user(d):
    q = f"QUOTE (the words of his the lesson rests on):\n\"{d['quote']}\"\n\n" if d["quote"] else \
        "QUOTE: none was kept for this lesson; read the lesson against the whole message.\n\n"
    return f"MESSAGE (what Travis said, whole):\n\"{d['message']}\"\n\n{q}LESSON (the mind's own words):\n\"{d['principle']}\""


def _post(url, kind, system, user, temperature, seed):
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if kind == "ollama":   # the body core.judge_panel._ask sends
        body = {"model": "judge", "stream": False, "format": "json", "messages": msgs,
                "options": {"temperature": temperature, "num_predict": NUM_PREDICT, "seed": seed}}
        ep = url + "/api/chat"
    else:
        body = {"model": "judge", "messages": msgs, "stream": False, "temperature": temperature, "seed": seed,
                "max_tokens": NUM_PREDICT, "chat_template_kwargs": {"enable_thinking": False},
                "response_format": {"type": "json_object"}}
        ep = url + "/v1/chat/completions"
    req = urllib.request.Request(ep, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=CALL_TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "choices" in data:
        return ((data["choices"] or [{}])[0].get("message") or {}).get("content") or ""
    return (data.get("message") or {}).get("content") or ""


def run(out, minutes):
    sys.path.insert(0, str(ROOT))
    import core                                      # core BEFORE lab_env (lab_env sys.path hijack)
    assert pathlib.Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
    sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    assert os.environ.get("LAB_SESSION") == "J-6442", "set LAB_SESSION=J-6442"
    data = _load(out)
    assert all(d["label"] in ("ok", "bad") for d in data), "label every row before any model call"
    res_path = out / "J-6442_results.jsonl"
    done = set()
    if res_path.exists():
        for l in open(res_path, encoding="utf-8"):
            r = json.loads(l)
            if not r.get("err"):
                done.add((r["id"], r["seat"], r["rep"]))
    deadline = time.monotonic() + minutes * 60
    lock = threading.Lock()
    # Order (a call takes about a minute on these seats, so the first passes matter most): rep 0 on every real row,
    # rep 1 on the bad rows, rep 0 on half the shuffled arm, rep 1 on the ok rows, then everything left.
    real = [d for d in data if d["arm"] != "shuffled"]
    shuf = [d for d in data if d["arm"] == "shuffled"]
    plan = ([(0, d) for d in real] + [(1, d) for d in real if d["label"] == "bad"] + [(0, d) for d in shuf[:10]]
            + [(1, d) for d in real if d["label"] == "ok"] + [(0, d) for d in shuf[10:]]
            + [(2, d) for d in real] + [(r, d) for r in (1, 2) for d in shuf])

    def worker(seat):
        url, kind = SEATS[seat]
        for rep, d in plan:
            if (d["id"], seat, rep) in done:
                continue
            if time.monotonic() > deadline:
                print(seat, "time limit reached; stopping cleanly", flush=True)
                return
            user = _user(d)
            t0 = time.monotonic()
            row = {"id": d["id"], "seat": seat, "rep": rep, "temp": TEMPS[rep], "arm": d["arm"], "label": d["label"],
                   "kind": d["kind"], "prompt_chars": len(FIDELITY_SYSTEM) + len(user)}
            try:
                raw = _post(url, kind, FIDELITY_SYSTEM, user, TEMPS[rep], SEED + rep)
                row["raw"] = raw
                v = json.loads(raw)
                if not isinstance(v, dict) or not isinstance(v.get("faithful"), bool):
                    row["err"] = "parse"
                else:
                    row["faithful"] = v["faithful"]
                    row["relation"] = str(v.get("relation") or "").strip().lower()
                    row["why"] = v.get("why")
            except json.JSONDecodeError:
                row["err"] = "parse"
            except Exception as e:
                row["err"] = type(e).__name__ + ": " + str(e)
            row["elapsed"] = round(time.monotonic() - t0, 1)
            with lock:
                with open(res_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(seat, "all rows done", flush=True)

    with isolate(db="empty") as lab_dir:
        print("lab dir", lab_dir, flush=True)
        ths = [threading.Thread(target=worker, args=(s,)) for s in SEATS]
        [t.start() for t in ths]
        [t.join() for t in ths]


def score(out):
    data = {d["id"]: d for d in _load(out)}
    res = [json.loads(l) for l in open(out / "J-6442_results.jsonl", encoding="utf-8") if l.strip()]
    good = [r for r in res if not r.get("err")]
    print("calls", len(res), "errors", dict(Counter((r["seat"], r["err"][:30]) for r in res if r.get("err"))))
    for seat in SEATS:
        el = sorted(r["elapsed"] for r in good if r["seat"] == seat)
        if el:
            print(f"  {seat}: n={len(el)} median {el[len(el)//2]}s max {el[-1]}s total {round(sum(el)/60,1)} min")
    # Scored cases for the pre-check: one per (case, seat) at rep 0, real arms only. score 1 = the check flagged it.
    pre = out / "J-6442_precheck_cases.jsonl"
    with open(pre, "w", encoding="utf-8") as f:
        for r in good:
            if r["rep"] == 0 and r["arm"] != "shuffled":
                f.write(json.dumps({"id": r["id"], "arm": r["seat"], "score": 0 if r["faithful"] else 1,
                                    "gold": 1 if r["label"] == "bad" else 0}) + "\n")
    cmd = [sys.executable, str(ROOT / "scripts" / "test_precheck.py"), str(pre), "--score-field", "score", "--arm-field",
           "arm", "--arms", ",".join(SEATS), "--min-n", "30", "--label-field", "gold", "--pass-bar", "0.7",
           "--metric", "balanced_accuracy", "--id-field", "id", "--out", str(out / "J-6442_precheck.json")]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    print("\n== pre-check (exit %d) ==" % p.returncode)
    print(p.stdout.strip(), p.stderr.strip())
    if p.returncode != 0:
        print("PRE-CHECK FAILED: the numbers below are NOT READABLE as a verdict on the check.")

    def table(rows, title):
        print(f"\n== {title} ==")
        for seat in SEATS:
            for rep in sorted({r["rep"] for r in rows}):
                rr = [r for r in rows if r["seat"] == seat and r["rep"] == rep]
                bad = [r for r in rr if r["label"] == "bad" and r["arm"] != "shuffled"]
                ok = [r for r in rr if r["label"] == "ok"]
                sh = [r for r in rr if r["arm"] == "shuffled"]
                c = sum(1 for r in bad if not r["faithful"])
                fr = sum(1 for r in ok if not r["faithful"])
                s = sum(1 for r in sh if not r["faithful"])
                ba = (c / len(bad) + (len(ok) - fr) / len(ok)) / 2 if bad and ok else float("nan")
                print(f"  {seat} rep{rep}: catch {c}/{len(bad)}  false-reject {fr}/{len(ok)}  shuffled caught {s}/{len(sh)}"
                      f"  balanced acc {ba:.2f}")
    table(good, "all real rows, per seat and repeat")
    table([r for r in good if r["arm"] in ("v2", "shuffled")], "capture_v 2 rows only (quote kept)")

    print("\n== bad rows, by case: flagged in how many repeats (relation said) ==")
    for cid, d in data.items():
        if d["label"] == "bad" and d["arm"] != "shuffled":
            parts = []
            for seat in SEATS:
                rr = [r for r in good if r["id"] == cid and r["seat"] == seat]
                parts.append(f"{seat} {sum(1 for r in rr if not r['faithful'])}/{len(rr)} "
                             f"({','.join(r['relation'] for r in rr)})")
            print(f"  {d['arm']:6} {d['when']} {cid[:8]} {d['kind']:17} " + " | ".join(parts))
    print("\n== ok rows flagged at least once ==")
    for cid, d in data.items():
        if d["label"] == "ok":
            parts, any_flag = [], False
            for seat in SEATS:
                rr = [r for r in good if r["id"] == cid and r["seat"] == seat]
                n = sum(1 for r in rr if not r["faithful"])
                any_flag = any_flag or n > 0
                parts.append(f"{seat} {n}/{len(rr)} ({','.join(r['relation'] for r in rr)})")
            if any_flag:
                print(f"  {d['arm']:6} {d['when']} {cid[:8]} " + " | ".join(parts))
    print("\n== stability: cases whose verdict changed between repeats ==")
    for seat in SEATS:
        by = defaultdict(set)
        for r in good:
            if r["seat"] == seat:
                by[r["id"]].add(r["faithful"])
        full = [k for k in by if sum(1 for r in good if r["seat"] == seat and r["id"] == k) >= 2]
        print(f"  {seat}: {sum(1 for k in full if len(by[k]) > 1)} of {len(full)} cases with 2 or more repeats")
    print("\n== both seats must flag (rep 0) / either seat flags (rep 0) ==")
    r0 = defaultdict(dict)
    for r in good:
        if r["rep"] == 0:
            r0[r["id"]][r["seat"]] = not r["faithful"]
    both = {k: v for k, v in r0.items() if len(v) == len(SEATS)}
    for name, fn in (("both", all), ("either", any)):
        bad = [k for k in both if data[k]["label"] == "bad" and data[k]["arm"] != "shuffled"]
        ok = [k for k in both if data[k]["label"] == "ok"]
        print(f"  {name}: catch {sum(1 for k in bad if fn(both[k].values()))}/{len(bad)}  "
              f"false-reject {sum(1 for k in ok if fn(both[k].values()))}/{len(ok)}")


if __name__ == "__main__":
    mode, out = sys.argv[1], pathlib.Path(sys.argv[2])
    if mode == "build":
        build(out)
    elif mode == "run":
        run(out, float(sys.argv[3]))
    elif mode == "score":
        score(out)
