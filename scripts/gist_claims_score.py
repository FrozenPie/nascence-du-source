"""J-4552: score the gist claims verifier (core/gist_claims_verifier.py) on the J-4411 labelled sample.
SHADOW LAB TOOL. Never touches live data/. Two modes:
  --replay FILE   FILE = jsonl of {"idx": int, "claims": [{claim, quote, tag}]} (judge output saved earlier)
  --run URL       call the judge at URL (must NOT be the hot hub :11433; use Ramses/spare seat only when Du is down
                  or the seat is free) and write replayable output to --save FILE
Prints counts only. Pass bar (J-4411 section 6): recall on bad >= 80%, false reject on good <= 15%.
Only the 72 J-4411 items are pooled here; the 15 J-3083/J-4038/J-4123 known-bad gists need their own item files."""
import argparse, asyncio, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  (import core BEFORE any lab_env)
from core import gist_claims_verifier as g  # noqa: E402

D = ROOT / "docs" / "lab" / "J-4411_data"


def load():
    items = json.loads((D / "J-4411_items.json").read_text(encoding="utf-8"))
    labels = {x["idx"]: x for x in json.loads((D / "J-4411_labels.json").read_text(encoding="utf-8"))}
    return items, labels


def score(items, labels, claims_by_idx):
    rows = []
    for x in items:
        i = int(x["idx"]); segs = g.segment_sources(x["sources"])
        routed = g.should_route(x["kind"], x["gist"], segs)
        v = g.gist_verdict(x["gist"], claims_by_idx.get(i), segs) if routed else {"flag": False, "reason": "NOT_ROUTED"}
        rows.append((i, labels[i]["label"], labels[i].get("type", ""), v["flag"], v["reason"], x["kind"]))
    out = {}
    for lab in ("bad", "wf", "borderline", "good"):
        sub = [r for r in rows if r[1] == lab]
        out[lab] = {"n": len(sub), "flagged": sum(1 for r in sub if r[3])}
    bad = [r for r in rows if r[1] == "bad"]
    out["recall_bad"] = round(out["bad"]["flagged"] / max(1, len(bad)), 3)
    out["false_reject_good"] = round(out["good"]["flagged"] / max(1, out["good"]["n"]), 3)
    out["misattrib_caught"] = sum(1 for r in bad if r[2] == "M" and r[3])
    out["reasons_on_bad"] = {}
    for r in bad:
        out["reasons_on_bad"][r[4]] = out["reasons_on_bad"].get(r[4], 0) + 1
    out["pass_bar"] = out["recall_bad"] >= 0.8 and out["false_reject_good"] <= 0.15
    return out


async def run(url, items, save):
    from core.model_client import call_node_json
    claims = {}
    with open(save, "w", encoding="utf-8") as fh:
        for x in items:
            segs = g.segment_sources(x["sources"])
            if not g.should_route(x["kind"], x["gist"], segs):
                continue
            c = await g.run_judge(call_node_json, [url], x["gist"], segs)
            claims[int(x["idx"])] = c
            fh.write(json.dumps({"idx": int(x["idx"]), "claims": c}, ensure_ascii=False) + "\n")
    return claims


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--replay"); ap.add_argument("--run"); ap.add_argument("--save", default="J-4552_judge_out.jsonl")
    a = ap.parse_args()
    items, labels = load()
    if a.replay:
        claims = {}
        for ln in open(a.replay, encoding="utf-8"):
            if ln.strip():
                r = json.loads(ln); claims[int(r["idx"])] = r["claims"]
    elif a.run:
        claims = asyncio.run(run(a.run, items, a.save))
    else:
        ap.error("need --replay or --run")
    print(json.dumps(score(items, labels, claims), indent=1))
