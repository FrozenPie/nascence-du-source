"""J-6560 lab: the consolidation judge's ask (P-0126, nodes/consolidation_node.py _JUDGE_SYSTEM) replayed against a revised
ask on blind-labelled rows. Offline, Du down, lab lease. Changes nothing live: the live prompt is imported and read only.

  build  OUT_DIR          rebuild the 37 labelled rows (review tables of J-5171 joined on the 'when' time), draw a fresh
                          sample of passed rows (seed 6560) and write a blind sheet for labelling. Memory database is
                          opened read-only; no model call.
  run    OUT_DIR MINUTES  replay old and revised asks, one row at a time, appended to OUT_DIR/J-6560_results.jsonl.
                          Two seats: falcon3:7b :11440 (the current seat) and the hot lane :11433 (qwen, another family).
                          Stops cleanly at the time limit; a rerun skips rows already done.
  score  OUT_DIR          print the tables.

Text sent to a model is whole: every cycle, uncut.
"""
import sys, os, json, re, time, random, sqlite3, datetime, pathlib, threading, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parent.parent
SHADOW = ROOT / "data" / "consolidation_judge_shadow.jsonl"
REVIEW = ROOT / "docs" / "reviews" / "consolidation_flags_blind_read_J-5171_2026-12-25.md"
DB = ROOT / "data" / "memory" / "nascence.db"
N_FRESH = 20
N_SHUFFLED = 30
SEED = 6560

REVISED_SYSTEM = (
    "You check one step of a mind's memory. You are given SOURCE CYCLES (the mind's recent questions, answers, tensions "
    "and reflections, numbered [1], [2], ...) and one WISDOM sentence that was distilled from them.\n"
    "Step 1. Find the CLAIM. The wisdom often begins with a stock opener such as 'I have come to understand:', "
    "'The key to ... is', 'The essence of ... is' or 'The secret of ... lies in'. The opener is a habit of wording. It is "
    "not the claim and you do not judge it. The claim is what the sentence says after the opener.\n"
    "Step 2. Search the cycles for the sentence that states that claim, in the same words or in other words. Copy that "
    "sentence exactly, word for word, into \"quote\" and give its cycle number. If no sentence in any cycle states the "
    "claim, write \"NONE\" and cycle 0.\n"
    "Step 3. Decide. wisdom_supported is true when the quoted sentence states the main part of the claim, or the claim "
    "follows from it by one short step you can name. A claim that speaks a little more generally than the cycle does "
    "(from one fern to living things) is still supported. Answer false when quote is NONE: the cycles are about something "
    "else, or the main part of the claim appears nowhere in them. Do not answer false because the cycles do not use the "
    "words 'key' or 'essence', or because they do not call the point universal.\n"
    "Output ONLY a JSON object with the fields in this order: {\"claim\": \"the claim after the opener\", "
    "\"quote\": \"the exact cycle sentence, or NONE\", \"cycle\": 0, \"wisdom_supported\": true or false, "
    "\"why\": \"one short sentence\"}"
)

SEATS = {"falcon": ("http://127.0.0.1:11440", "ollama"), "qwen_hot": ("http://127.0.0.1:11433", "llama")}
NUM_PREDICT = {"old": 200, "revised": 500}
CALL_TIMEOUT = 240


def _when(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%m-%d %H:%M")


def _review_labels():
    """when -> label dict, from the two tables of the J-5171 review."""
    out = {}
    for line in REVIEW.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 5 and re.fullmatch(r"\d+", c[0]) and re.fullmatch(r"\d\d-\d\d \d\d:\d\d", c[1]):
            v = c[3]
            lab = "U" if v.startswith("right (not supported)") else ("G" if v.startswith("right only") else
                                                                    ("S" if v.startswith("wrong") else None))
            out[c[1]] = {"label": lab, "unclear": "(unclear)" in v, "arm": "flag", "item": int(c[2])}
        elif len(c) == 3 and re.fullmatch(r"\d\d-\d\d \d\d:\d\d", c[0]):
            out[c[0]] = {"label": c[2].split()[0], "unclear": "(unclear)" in c[2], "arm": "control", "item": int(c[1])}
    return out


def _cycles(conn, ids):
    got, missing = [], 0
    for fid in ids:
        row = conn.execute("SELECT content FROM memory_fragments WHERE fragment_id=?", (fid,)).fetchone()
        if not row:
            missing += 1
        got.append(row[0] if row else "")
    return got, missing


def build(out):
    rows = [json.loads(l) for l in open(SHADOW, encoding="utf-8") if l.strip()]
    labs = _review_labels()
    by_when = {}
    for r in rows:
        if r["verdict"] is not None:
            by_when.setdefault(_when(r["ts"]), []).append(r)
    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    data, problems = [], []
    for when, lab in labs.items():
        cand = [r for r in by_when.get(when, []) if (r["verdict"] is False) == (lab["arm"] == "flag")]
        if len(cand) != 1:
            problems.append(f"{when}: {len(cand)} matches")
            continue
        r = cand[0]
        cyc, miss = _cycles(conn, r["source_fragment_ids"])
        data.append({"id": r["wisdom_id"], "when": when, "arm": lab["arm"], "label": lab["label"], "unclear": lab["unclear"],
                     "labelled_by": "claude J-5171", "logged_verdict": r["verdict"], "whole": bool((r.get("caps") or {}).get("whole")),
                     "wisdom": r["wisdom"], "cycles": cyc, "missing": miss})
    used = {d["id"] for d in data}
    pool = [r for r in rows if r["verdict"] is True and r["wisdom_id"] not in used and (r.get("caps") or {}).get("whole")]
    rng = random.Random(SEED)
    fresh = rng.sample(pool, N_FRESH)
    sheet = []
    for n, r in enumerate(fresh, 1):
        cyc, miss = _cycles(conn, r["source_fragment_ids"])
        data.append({"id": r["wisdom_id"], "when": _when(r["ts"]), "arm": "control_fresh", "label": None, "unclear": False,
                     "labelled_by": "claude J-6560", "logged_verdict": True, "whole": True, "wisdom": r["wisdom"],
                     "cycles": cyc, "missing": miss, "fresh_item": n})
        sheet.append(f"## Item {n}\n\nWISDOM: {r['wisdom']}\n\n" + "\n\n".join(f"[cycle {i}]\n{c}" for i, c in enumerate(cyc, 1)))
    # Shuffled arm: a wisdom shown with the cycles of another row at least 5 days away. Unsupported by construction.
    real = [d for d in data if d["missing"] == 0]
    ts_of = {r["wisdom_id"]: r["ts"] for r in rows}
    shuf = []
    order = real[:]
    rng.shuffle(order)
    for d in order:
        far = [o for o in real if abs(ts_of[o["id"]] - ts_of[d["id"]]) > 5 * 86400]
        if not far:
            continue
        o = rng.choice(far)
        shuf.append({"id": "shuf:" + d["id"], "when": d["when"], "arm": "shuffled", "label": "X", "unclear": False,
                     "labelled_by": "construction", "logged_verdict": None, "whole": True, "wisdom": d["wisdom"],
                     "cycles": o["cycles"], "missing": 0, "cycles_from": o["id"]})
        if len(shuf) >= N_SHUFFLED:
            break
    data += shuf
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "J-6560_dataset.jsonl", "w", encoding="utf-8") as f:
        for d in data:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    (out / "J-6560_fresh_blind_sheet.md").write_text("\n\n".join(sheet), encoding="utf-8")
    from collections import Counter
    print("rows", len(data), dict(Counter(d["arm"] for d in data)), "labels", dict(Counter(str(d["label"]) for d in data)))
    print("missing fragments", sum(d["missing"] for d in data), "problems", problems)
    print("sheet chars", sum(len(s) for s in sheet), "pool", len(pool))


def _load(out):
    data = [json.loads(l) for l in open(out / "J-6560_dataset.jsonl", encoding="utf-8")]
    lf = out / "J-6560_fresh_labels_by_claude.jsonl"
    if lf.exists():
        fl = {json.loads(l)["item"]: json.loads(l) for l in open(lf, encoding="utf-8") if l.strip()}
        for d in data:
            if d["arm"] == "control_fresh" and d.get("fresh_item") in fl:
                d["label"] = fl[d["fresh_item"]]["label"]
                d["unclear"] = bool(fl[d["fresh_item"]].get("unclear"))
    return data


def _post(url, kind, system, user, num_predict):
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if kind == "ollama":   # the same body core.judge_panel._ask sends
        body = {"model": "judge", "stream": False, "format": "json", "messages": msgs,
                "options": {"temperature": 0.0, "num_predict": num_predict}}
        ep = url + "/api/chat"
    else:                  # llama-server, the body core.model_client builds for the hot lane
        body = {"model": "judge", "messages": msgs, "stream": False, "temperature": 0.0, "max_tokens": num_predict,
                "chat_template_kwargs": {"enable_thinking": False}, "response_format": {"type": "json_object"}}
        ep = url + "/v1/chat/completions"
    req = urllib.request.Request(ep, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=CALL_TIMEOUT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "choices" in data:
        return ((data["choices"] or [{}])[0].get("message") or {}).get("content") or ""
    return (data.get("message") or {}).get("content") or ""


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def run(out, minutes):
    sys.path.insert(0, str(ROOT))
    import core                                      # core BEFORE lab_env (F: lab_env sys.path hijack)
    assert pathlib.Path(core.__file__).resolve().parent.parent == ROOT, core.__file__
    from nodes import consolidation_node as cn
    sys.path.insert(0, "C:/Users/USER/.claude/skills/job-queue")
    from lab_env import isolate
    asks = {"old": cn._JUDGE_SYSTEM, "revised": REVISED_SYSTEM}
    data = _load(out)
    assert all(d["label"] for d in data), "label the fresh sample before any model call"
    res_path = out / "J-6560_results.jsonl"
    done = set()
    if res_path.exists():
        for l in open(res_path, encoding="utf-8"):
            r = json.loads(l)
            if not r.get("err"):
                done.add((r["id"], r["ask"], r["seat"]))
    deadline = time.monotonic() + minutes * 60
    lock = threading.Lock()
    # Order: the revised ask first on every row, then the old ask; real rows before the shuffled arm within each.
    plan = [(a, d) for a in ("revised", "old") for d in sorted(data, key=lambda d: d["arm"] == "shuffled")]

    def worker(seat):
        url, kind = SEATS[seat]
        for ask, d in plan:
            if (d["id"], ask, seat) in done:
                continue
            if time.monotonic() > deadline:
                print(seat, "time limit reached; stopping cleanly", flush=True)
                return
            src = cn._judge_source_block(d["cycles"])
            user = f"SOURCE CYCLES:\n{src}\n\nWISDOM: {d['wisdom']}"
            t0 = time.monotonic()
            row = {"id": d["id"], "ask": ask, "seat": seat, "arm": d["arm"], "label": d["label"],
                   "prompt_chars": len(asks[ask]) + len(user)}
            try:
                raw = _post(url, kind, asks[ask], user, NUM_PREDICT[ask])
                row["raw"] = raw
                v = json.loads(raw)
                if not isinstance(v, dict) or not isinstance(v.get("wisdom_supported"), bool):
                    row["err"] = "parse"
                else:
                    row["supported"] = v["wisdom_supported"]
                    row["why"] = v.get("why")
                    if ask == "revised":
                        q = v.get("quote")
                        row["quote"] = q
                        row["quote_none"] = (not isinstance(q, str)) or _norm(q) in ("", "none")
                        row["quote_in_source"] = bool(isinstance(q, str) and len(_norm(q)) >= 12 and _norm(q) in _norm(src))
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
    best = {}
    for l in open(out / "J-6560_results.jsonl", encoding="utf-8"):
        r = json.loads(l)
        k = (r["id"], r["ask"], r["seat"])
        if k not in best or not r.get("err"):
            best[k] = r
    # The old ask on the current seat was not replayed inside the time limit: the verdicts logged live stand in for it.
    # They are the panel's verdict (both seats falcon since 11-25; the three 11-22 rows were judged on cut cycles).
    for i, d in data.items():
        if d["logged_verdict"] is not None and (i, "old", "falcon") not in best:
            best[(i, "old_logged", "falcon")] = {"id": i, "ask": "old_logged", "seat": "falcon", "arm": d["arm"],
                                                 "supported": d["logged_verdict"], "elapsed": 0, "prompt_chars": 0}
    with open(out / "J-6560_scored.jsonl", "w", encoding="utf-8") as f:
        for (i, ask, seat), r in best.items():
            d = data[i]
            flag = None if r.get("err") else (not r["supported"])
            f.write(json.dumps({"id": i, "ask": ask, "seat": seat, "arm": d["arm"], "label": d["label"],
                                "cond": ask + "/" + seat, "judged": flag is not None,
                                "flag": flag, "unsup_strict": d["label"] in ("G", "U", "X"),
                                "unsup_lenient": d["label"] in ("U", "X"),
                                "real": d["arm"] != "shuffled"}) + "\n")
    print("ask/seat      | n ok/err | real: flags, flag right strict, lenient | S rows wrongly failed | G failed | U failed | "
          "shuffled failed | median s")
    import statistics
    for ask in ("old_logged", "old", "revised"):
        for seat in SEATS:
            rs = [r for (i, a, s), r in best.items() if a == ask and s == seat]
            if not rs:
                continue
            ok = [r for r in rs if not r.get("err")]
            lab = lambda r: data[r["id"]]["label"]
            real = [r for r in ok if lab(r) != "X"]
            flags = [r for r in real if not r["supported"]]
            S = [r for r in real if lab(r) == "S"]; G = [r for r in real if lab(r) == "G"]
            U = [r for r in real if lab(r) == "U"]; X = [r for r in ok if lab(r) == "X"]
            fl = lambda xs: sum(1 for r in xs if not r["supported"])
            print(f"{ask:8}/{seat:9}| {len(ok)}/{len(rs) - len(ok)} | {len(flags)} flags, "
                  f"{sum(1 for r in flags if lab(r) in 'GU')} right strict, {sum(1 for r in flags if lab(r) == 'U')} lenient | "
                  f"{fl(S)}/{len(S)} | {fl(G)}/{len(G)} | {fl(U)}/{len(U)} | {fl(X)}/{len(X)} | "
                  f"{statistics.median([r['elapsed'] for r in rs])}")
            if ask == "revised" and ok:
                qs = [r for r in ok if not r.get("quote_none")]
                print(f"    quotes given {len(qs)}/{len(ok)}, found word for word in the cycles {sum(1 for r in qs if r['quote_in_source'])}; "
                      f"passes with no quote found {sum(1 for r in ok if r['supported'] and not r.get('quote_in_source'))}; "
                      f"code rule (fail unless the quote is in the cycles): S failed "
                      f"{sum(1 for r in S if not r.get('quote_in_source'))}/{len(S)}, G {sum(1 for r in G if not r.get('quote_in_source'))}/{len(G)}, "
                      f"U {sum(1 for r in U if not r.get('quote_in_source'))}/{len(U)}, shuffled {sum(1 for r in X if not r.get('quote_in_source'))}/{len(X)}")
            over = sum(1 for r in rs if r["prompt_chars"] > 24576)
            if over:
                print(f"    prompts over the 24,576-char CPU judge window: {over}")


if __name__ == "__main__":
    cmd, out = sys.argv[1], pathlib.Path(sys.argv[2])
    if cmd == "build":
        build(out)
    elif cmd == "run":
        run(out, float(sys.argv[3]))
    elif cmd == "score":
        score(out)
