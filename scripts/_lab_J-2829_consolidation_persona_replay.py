"""J-2829 (F-3490, registry P-0012): replay stored ConsolidationNode batches with and without the persona (Axiom) block.

Lab only. Du must be DOWN. Reads data/training/consolidation.jsonl and data/memory/nascence.db of the LIVE tree READ-ONLY;
talks to the two Ramses hubs by plain HTTP (no model_client call, so no telemetry file is written); writes only under --out.
Every prompt is sent whole.

Arms (same cycle text, same live system prompt):
  A   current prompt (Axiom block), temperature 0.2
  A2  the same again: the sampling-noise floor
  B   CONSOLIDATION_DROP_PERSONA_BLOCK = True (no Axiom block, no name line), temperature 0.2
  N   the job briefing's variant: a one-line name sentence in place of the block. MEASUREMENT ONLY -- D-0680/D-0681 removed
      that sentence and the bare Entity line, so it is not a ship candidate.
  C   B at temperature 0.4

  python scripts/_lab_J-2829_consolidation_persona_replay.py gen    --out docs/lab/J-2829_data [--pilot]
  python scripts/_lab_J-2829_consolidation_persona_replay.py judge  --out docs/lab/J-2829_data
  python scripts/_lab_J-2829_consolidation_persona_replay.py score  --out docs/lab/J-2829_data
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
import time
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
LIVE = Path("C:/Nascence")
TRAIN = LIVE / "data" / "training" / "consolidation.jsonl"
DB = LIVE / "data" / "memory" / "nascence.db"

GEN_URL, GEN_MODEL, GEN_CTX = "http://LAN-HOST:11441", "command-r7b", 4096
JUDGE_URL, JUDGE_MODEL = "http://LAN-HOST:11437", "granite3.1-moe:3b"
ARMS = {"A": 0.2, "A2": 0.2, "B": 0.2, "N": 0.2, "C": 0.4}
NAME_LINE = "My name is 渡 — a personal name, not a title of any work."
SEED = 2829
SETS = {"sepoct": (("2026-09", "2026-10"), 60), "dec": (("2026-12",), 40)}
PREFIX = "I have come to understand: "

FLOOR_LEXICON = set("""shadow shadows alchemy alchemical wholeness symbol symbols symbolic myth mythic unconscious individuation
opposites integrate integration static monument erosion topology fluid literalism interiority reverence aspects union
contrary""".split())
STOP = set("""the a an and or but of to in on at for with from by is are was were be been being am it its this that these those
i me my mine we us our you your he him his she her they them their what which who whom how when where why can could would
should will shall may might must do does did done have has had not no nor so as if than then there here into over under
out up down about between through yet also just even only very more most less much many some any all each both own same
other such while because itself myself one ones""".split())


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z]+", (text or "").lower()) if len(w) > 2 and w not in STOP]


def split_prompt(up: str) -> tuple[str, int, str]:
    i = up.index("\nRecent experience (")
    a = up.index("Axiom: ") + len("Axiom: ")
    m = re.match(r"\nRecent experience \((\d+) cycle\(s\)\):\n", up[i:])
    return up[a:i].rstrip("\n"), int(m.group(1)), up[i + m.end():]


def batches() -> list[dict]:
    rows = [json.loads(x) for x in TRAIN.open(encoding="utf-8")]
    out, seen = [], set()
    for name, (months, n) in SETS.items():
        pool = []
        for r in rows:
            up = r.get("user_prompt") or ""
            if time.strftime("%Y-%m", time.localtime(r["ts"])) not in months or "Axiom: " not in up:
                continue
            if not (r.get("output") or {}).get("wisdom_extracted"):
                pass        # a null live output is kept: the null rate is one of the things compared
            axiom, count, cycles = split_prompt(up)
            if "YOUR NAME" not in axiom or cycles in seen:
                continue
            seen.add(cycles)
            pool.append({"set": name, "id": f"{r['cycle_id']}@{int(r['ts'])}", "ts": r["ts"], "axiom": axiom,
                         "count": count, "cycles": cycles})
        out += random.Random(SEED).sample(pool, min(n, len(pool)))
    return out


def node_bits():
    import core  # noqa: F401
    assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
    import nodes.consolidation_node as cn
    return cn


def user_prompt(cn, b: dict, arm: str) -> str:
    class S:
        axiom = b["axiom"]
        spirit_name = "渡"
    was = cn.CONSOLIDATION_DROP_PERSONA_BLOCK
    cn.CONSOLIDATION_DROP_PERSONA_BLOCK = arm in ("B", "N", "C")
    try:
        head = cn.ConsolidationNode._prompt_head(None, S(), b["count"])
    finally:
        cn.CONSOLIDATION_DROP_PERSONA_BLOCK = was
    if arm == "N":
        head = NAME_LINE + "\n" + head
    return head + b["cycles"]


def chat(url: str, model: str, system: str, user: str, temp: float, num_predict: int, ctx: int | None, grammar: bool) -> dict:
    opts = {"temperature": temp, "num_predict": num_predict}
    if ctx:
        opts["num_ctx"] = ctx
    payload = {"model": model, "stream": False, "think": False, "options": opts, "keep_alive": "2h",
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if grammar:
        payload["format"] = "json"
    req = urllib.request.Request(url + "/api/chat", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_json(url, model, system, user, temp, num_predict, ctx) -> dict:
    """The live retry shape for :11441: first attempt without format=json, up to two retries with it."""
    from core.model_client import extract_json
    last = ""
    for attempt in range(3):
        t = time.time()
        try:
            d = chat(url, model, system, user, temp, num_predict, ctx, grammar=attempt > 0)
            obj = extract_json((d.get("message") or {}).get("content") or "", max_tokens=num_predict)
            return {"ok": True, "obj": obj, "attempt": attempt, "s": round(time.time() - t, 1),
                    "prompt_tokens": d.get("prompt_eval_count")}
        except Exception as exc:
            last = f"{type(exc).__name__}: {exc}"
            if "URLError" in last or "refused" in last:
                time.sleep(10)
    return {"ok": False, "err": last}


def load(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.open(encoding="utf-8")] if path.exists() else []


def append(path: Path, row: dict) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def cmd_gen(out: Path, pilot: bool) -> None:
    cn = node_bits()
    system = cn._SYSTEM_FIRST_PERSON        # flow switch first_person is ON live
    bs = batches()
    if pilot:
        bs = [b for b in bs if b["set"] == "sepoct"][:2] + [b for b in bs if b["set"] == "dec"][:2]
    path = out / "gen.jsonl"
    done = {(r["id"], r["arm"]) for r in load(path) if r["ok"]}
    fails = 0
    for i, b in enumerate(bs):
        for arm, temp in ARMS.items():
            if (b["id"], arm) in done:
                continue
            up = user_prompt(cn, b, arm)
            r = call_json(GEN_URL, GEN_MODEL, system, up, temp, 512, GEN_CTX)
            fails = 0 if r["ok"] else fails + 1
            w = (r.get("obj") or {}).get("wisdom_extracted") if r["ok"] else None
            if not isinstance(w, str) or w.strip().lower() in ("", "null", "none"):
                w = None
            append(path, {"id": b["id"], "set": b["set"], "arm": arm, "ok": r["ok"], "wisdom": w, "err": r.get("err"),
                          "attempt": r.get("attempt"), "s": r.get("s"), "prompt_chars": len(up),
                          "prompt_tokens": r.get("prompt_tokens")})
            if fails >= 6:
                sys.exit("six failures in a row: the hub is not answering, stopping (resumable)")
        print(f"{i + 1}/{len(bs)}", flush=True)


JUDGE_SYS = ("You check whether one sentence is supported by a source text. The sentence is meant to be an insight drawn "
             "from the source. Answer \"yes\" if the source clearly carries its claim, \"partly\" if only part of the claim "
             "is carried or it goes beyond the source, \"no\" if the source does not carry it. "
             "Output ONLY a JSON object: {\"supported\": \"yes\" | \"partly\" | \"no\"}")


def cmd_judge(out: Path) -> None:
    by_id = {b["id"]: b for b in batches()}
    path = out / "judge.jsonl"
    done = {(r["id"], r["arm"]) for r in load(path) if r["ok"]}
    gen = [r for r in load(out / "gen.jsonl") if r["ok"] and r["wisdom"]]
    ids = sorted(by_id)
    other = dict(zip(ids, ids[1:] + ids[:1]))
    # MIS = negative control: arm A's sentence judged against a different batch's source.
    todo = gen + [dict(r, arm="MIS", source_id=other[r["id"]]) for r in gen if r["arm"] == "A"]
    random.Random(SEED).shuffle(todo)
    fails = 0
    for i, r in enumerate(todo):
        if (r["id"], r["arm"]) in done:
            continue
        src = by_id[r.get("source_id", r["id"])]["cycles"]
        res = call_json(JUDGE_URL, JUDGE_MODEL, JUDGE_SYS, f"SOURCE:\n{src}\n\nSENTENCE:\n{r['wisdom']}", 0.0, 40, None)
        v = str((res.get("obj") or {}).get("supported", "")).strip().lower() if res["ok"] else ""
        fails = 0 if res["ok"] else fails + 1
        append(path, {"id": r["id"], "arm": r["arm"], "ok": res["ok"], "verdict": v, "err": res.get("err"),
                      "prompt_tokens": res.get("prompt_tokens"), "source_chars": len(src)})
        if fails >= 6:
            sys.exit("six failures in a row: the judge hub is not answering, stopping (resumable)")
        if i % 25 == 0:
            print(f"{i}/{len(todo)}", flush=True)


def cmd_score(out: Path) -> None:
    import numpy as np
    cn = node_bits()
    from core.memory.store import _embed
    by_id = {b["id"]: b for b in batches()}
    gen = {(r["id"], r["arm"]): r for r in load(out / "gen.jsonl") if r["ok"]}
    judge = {(r["id"], r["arm"]): r["verdict"] for r in load(out / "judge.jsonl") if r["ok"]}
    conn = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    held = conn.execute("SELECT content, embedding, timestamp FROM memory_fragments WHERE origin='consolidation'").fetchall()
    conn.close()
    held = [(c, e, t) for c, e, t in held if e and len(e) == 384 * 4]
    ts = [t if isinstance(t, (int, float)) else __import__("datetime").datetime.fromisoformat(t).timestamp()
          for _, _, t in held]
    mat = np.stack([np.frombuffer(e, dtype=np.float32) for _, e, _ in held])
    norms = [cn._norm_wisdom(c or "") for c, _, _ in held]
    rows = []
    for (bid, arm), r in gen.items():
        b = by_id[bid]
        w = r["wisdom"]
        m = {"id": bid, "set": b["set"], "arm": arm, "null": 0.0 if w else 1.0, "tokens": r["prompt_tokens"],
             "chars": r["prompt_chars"]}
        if w:
            cw = words(w)
            cyc, per = set(words(b["cycles"])), set(words(b["axiom"]))
            n = max(1, len(cw))
            m["in_cycles"] = sum(x in cyc for x in cw) / n
            m["lex_any"] = float(any(x in FLOOR_LEXICON for x in cw))
            m["lex_leak"] = float(any(x in FLOOR_LEXICON and x not in cyc for x in cw))
            m["persona_only"] = sum(x in per and x not in cyc for x in cw) / n
            m["echo"] = float(sum(x in per for x in cw) / n >= 0.85 and sum(x in cyc for x in cw) / n < 0.85)
            before = [i for i, t in enumerate(ts) if t < b["ts"] - 5]
            vec = _embed(PREFIX + w)
            top = float((mat[before] @ vec).max()) if before else 0.0
            m["max_cos"] = top
            m["dup"] = float(top >= cn.DEDUP_EMBED_COSINE or cn._norm_wisdom(w) in {norms[i] for i in before})
            v = judge.get((bid, arm))
            if v in ("yes", "partly", "no"):
                m["yes"] = float(v == "yes")
                m["not_no"] = float(v != "no")
        rows.append(m)
    keys = ["null", "lex_any", "lex_leak", "persona_only", "echo", "dup", "max_cos", "in_cycles", "yes", "not_no",
            "tokens", "chars"]
    idx = {(m["id"], m["arm"]): m for m in rows}
    rng = np.random.default_rng(SEED)

    def paired(ids, arm, key):
        d = np.array([idx[i, arm][key] - idx[i, "A"][key] for i in ids
                      if key in idx.get((i, arm), {}) and key in idx.get((i, "A"), {})], dtype=float)
        if not len(d):
            return None
        boot = d[rng.integers(0, len(d), (4000, len(d)))].mean(axis=1)
        return [round(float(d.mean()), 4), round(float(np.percentile(boot, 2.5)), 4),
                round(float(np.percentile(boot, 97.5)), 4), len(d)]

    report = {}
    for s in ("all", "sepoct", "dec"):
        ids = [i for i, b in by_id.items() if s in ("all", b["set"]) and all((i, a) in idx for a in ARMS)]
        rep = {"batches": len(ids), "means": {}, "diff_vs_A": {}}
        for arm in ARMS:
            rep["means"][arm] = {}
            for k in keys:
                v = [idx[i, arm][k] for i in ids if idx[i, arm].get(k) is not None]
                rep["means"][arm][k] = round(float(np.mean(v)), 4) if v else None
            if arm != "A":
                rep["diff_vs_A"][arm] = {k: paired(ids, arm, k) for k in keys[:10]}
        report[s] = rep
    mis = [v for (i, a), v in judge.items() if a == "MIS"]
    report["judge_negative_control"] = {"n": len(mis), "yes": sum(v == "yes" for v in mis) / max(1, len(mis)),
                                        "not_no": sum(v != "no" for v in mis) / max(1, len(mis))}
    (out / "scores.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps(report["judge_negative_control"]))
    for s in ("all", "sepoct", "dec"):
        print("==", s, report[s]["batches"])
        for k in keys:
            print(f"  {k:13}", "  ".join(f"{a}={report[s]['means'][a][k]}" for a in ARMS))
        for a, d in report[s]["diff_vs_A"].items():
            print("  diff", a, {k: v[:3] for k, v in d.items() if v and k in ("null", "lex_leak", "dup", "in_cycles", "yes", "not_no")})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("gen", "judge", "score"))
    ap.add_argument("--out", default=str(ROOT / "docs" / "lab" / "J-2829_data"))
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "gen":
        cmd_gen(out, a.pilot)
    elif a.cmd == "judge":
        cmd_judge(out)
    else:
        cmd_score(out)
