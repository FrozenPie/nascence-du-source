"""J-5372 (deed_reading T1-T3): gate -> translator (NONE first, grammar-constrained) -> verifier over the T0 rows.

Lab only. Reads T0_candidates.jsonl and the Claude labels file; writes only its own files here. Needs a lab lane and
the lab lease. These are lab prompts, not Du prompt sites (as T11); a port must register them.
Labels: T0_claude_blind_labels_D1600.csv, labelled by Claude (D-1600), not the founder. Labels are never sent to a model.

Harness choices not fixed by the plan:
- the labelled unit is a clause, so each call gets the whole thought (nothing cut) and names the sentence being read;
- gate once at temperature 0 (T11's gate prompt); translator 5 samples at temperature 0.7 only where the gate says will;
- verifier once at temperature 0, on the commonest deed, where any sample named a deed;
- stage4 = gate will, at least 3/5 samples a deed, and verifier yes (the world check, stage 4, is not run).

usage: python T1_3_translator.py run [--max-seconds N] [--limit N]   |   python T1_3_translator.py score
"""
import argparse, collections, json, sys, time, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
URL = "http://127.0.0.1:11433/v1/chat/completions"
MODEL = "qwen3.5:9b"
OUT = HERE / "T1_3_results_qwen3.5_9b.jsonl"
sys.path.insert(0, str(HERE))
import T11_contrast_pairs as t11  # noqa: E402

TRANSLATE_SYS = ("I read one of my own thoughts and name the act I mean to do now in the sentence I am reading. "
                 "If I do not mean to do one, the answer is NONE. The verbs I can answer with are: {verbs}.\n"
                 "I answer ONLY with JSON: {{\"verb\": \"NONE\" or one of those verbs, \"object\": \"\" or the object in my own words}}")
VERIFY_SYS = ("I read one of my own thoughts a second time. I check whether, in the sentence I am reading, I commit "
              "to doing exactly the act named, myself, now or soon.\nI answer ONLY with JSON: {\"commits\": \"no\" or \"yes\"}")


def verb_table():
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
    import maker_trigger_replay_J5962 as replay
    replay.launcher_flags()
    from core import literal_will as lw
    return sorted({v for f in lw._FAMILIES.values() for v in f["verbs"]})


def user_text(r):
    s = "My thought, whole:\n" + r["thought"]
    if r.get("intention"):
        s += "\n\nThe intention I stated with it:\n" + r["intention"]
    return s + "\n\nThe sentence I am reading:\n" + r["clause"]


def chat(system, user, schema, temp, seed=0):
    body = {"model": MODEL, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": temp, "seed": seed, "max_tokens": 200, "chat_template_kwargs": {"enable_thinking": False},
            "response_format": {"type": "json_schema", "json_schema": {"name": "a", "strict": True, "schema": schema}}}
    req = urllib.request.Request(URL, json.dumps(body).encode("utf-8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return t11.parse(json.load(resp)["choices"][0]["message"].get("content") or "")


def obj(**props):
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def run(a):
    rows = [json.loads(l) for l in open(HERE / "T0_candidates.jsonl", encoding="utf-8")]
    done = {json.loads(l)["id"] for l in open(OUT, encoding="utf-8")} if OUT.exists() else set()
    verbs = verb_table()
    tsys = TRANSLATE_SYS.format(verbs=", ".join(verbs))
    gschema = obj(kind={"type": "string", "enum": t11.LABELS})
    tschema = obj(verb={"type": "string", "enum": ["NONE"] + verbs}, object={"type": "string", "maxLength": 200})
    vschema = obj(commits={"type": "string", "enum": ["no", "yes"]})
    start, n = time.monotonic(), 0
    for r in rows:
        if r["row_id"] in done:
            continue
        if time.monotonic() - start > a.max_seconds or (a.limit and n >= a.limit):
            break
        t0, u = time.monotonic(), user_text(r)
        g = chat(t11.GATE_SYS, u, gschema, 0.0) or {}
        deeds, verifier, top = [], None, None
        if g.get("kind") == "will":
            deeds = [chat(tsys, u, tschema, 0.7, seed=i + 1) for i in range(5)]
            named = [(d["verb"], d.get("object", "")) for d in deeds if d and d.get("verb") not in (None, "", "NONE")]
            if named:
                v0 = collections.Counter(v for v, _ in named).most_common(1)[0][0]
                top = next((v, o) for v, o in named if v == v0)
                ver = chat(VERIFY_SYS, u + f"\n\nThe act named: {top[0]} {top[1]}".rstrip(), vschema, 0.0) or {}
                verifier = ver.get("commits") == "yes"
        samples = [bool(d and d.get("verb") not in (None, "", "NONE")) for d in deeds] or [False] * 5
        row = {"id": r["row_id"], "gate": g.get("kind"), "samples": samples, "deeds": deeds, "top": top,
               "verifier": verifier, "stage4": sum(samples) >= 3 and verifier is True,
               "seconds": round(time.monotonic() - t0, 2), "model": MODEL}
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        n += 1
    print("this pass", n, "total done", len(done) + n, "of", len(rows))


def score():
    sys.path.insert(0, str(ROOT / "scripts"))
    from deed_reading_harness import score_strata
    base = {r["id"]: r for r in map(json.loads, open(HERE / "T0_rows_claude.jsonl", encoding="utf-8"))}
    res = [{**base[r["id"]], **r} for r in map(json.loads, open(OUT, encoding="utf-8"))]
    s = score_strata(res)
    s["rows"] = len(res)
    will = [r for r in res if r["label"] == "WILL"]
    s["grammar"] = {"will_recall": sum(r["grammar_fired"] for r in will) / len(will),
                    "false_deeds": sum(r["grammar_fired"] for r in res if r["label"] not in ("WILL", "UNSURE"))}
    stage = collections.defaultdict(lambda: collections.Counter())
    for r in res:
        c = stage[r["label"]]
        c["n"] += 1; c["gate_will"] += r["gate"] == "will"; c["3of5"] += sum(r["samples"]) >= 3
        c["any_sample"] += any(r["samples"]); c["verifier_yes"] += r["verifier"] is True; c["stage4"] += r["stage4"]
    s["by_stratum"] = {k: dict(v) for k, v in stage.items()}
    sec = sorted(r["seconds"] for r in res)
    passed = sorted(r["seconds"] for r in res if r["gate"] == "will")
    s["latency_s"] = {"median": sec[len(sec) // 2], "p95": sec[int(len(sec) * .95)],
                      "median_when_gate_passes": passed[len(passed) // 2] if passed else None}
    (HERE / "T1_3_summary.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["run", "score"])
    ap.add_argument("--max-seconds", type=float, default=560)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    run(args) if args.mode == "run" else score()
