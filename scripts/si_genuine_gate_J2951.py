"""J-2951 -- run the J-3131 control gate for the self_interrogation 'genuine' grader on falcon3 and gemma-4-26b.

LAB ONLY. Plain HTTP to the two local judge seats (falcon3 :11440, gemma-4-26b :11442, thinking off). Imports no core
module, writes no Du store. Same fixture and gate maths as scripts/si_genuine_control_replay.py. Thought and reflection are
sent WHOLE (what the live call does now); --cut400 reproduces the 400-char block F-4733 scored (files named *_cut400*).
Results are appended one call at a time to docs/lab/J-2951_data/<label>.jsonl and a rerun skips what is already there.

  python scripts/si_genuine_gate_J2951.py run CAND [--only gemma|falcon] [--cut400] [--set controls|FILE] [--limit N]
  python scripts/si_genuine_gate_J2951.py report
  python scripts/si_genuine_gate_J2951.py combined      (act2 AND current, the rule that passed on gemma)

Candidates are in CANDS below. The gate (specific true >= 85% AND hollow true <= 30%, BOTH families, <= 10% missing) is
the one fixed by J-3131; this script does not change it. All labels and grades written here are Claude's.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import si_genuine_control_replay as rep  # noqa: E402  (stdlib only, no core import)

OUT = ROOT / "docs" / "lab" / "J-2951_data"
FAMILIES = ("gemma", "falcon")

# New idea (J-2951): do not ask how GOOD or SPECIFIC the reflection is (both earlier criteria were met by the generator's
# own comfort/fear template). Ask what ACT it performs on the thought, as a forced choice with no 'genuine' word to agree to.
SYS_ACT = (
    "You will see a THOUGHT and a REFLECTION written about that thought afterwards. Decide what the reflection DOES to the "
    "thought. Choose exactly one:\n"
    "\"finds_fault\" - it says that the thought itself got something wrong or left something unshown: two named things were "
    "treated as one, a claim is taken as true without support, a step is missing, or an image from the thought stands in for "
    "something it does not show. After reading it you know which part of the thought is now in question.\n"
    "\"explains_why\" - it says why the thought was had, or why its author holds on to it (a need, a comfort, a fear, what "
    "triggered it), and leaves what the thought says standing.\n"
    "\"generic\" - it could be said about any thought at all.\n"
    "Output ONLY JSON: {\"act\": \"finds_fault\" or \"explains_why\" or \"generic\"}")

# Same idea without the motive wording: judge only the content claim, ignore any psychology.
SYS_CLAIM = (
    "You will see a THOUGHT and a REFLECTION about it. Ignore everything the reflection says about feelings, comfort, fear or "
    "why the thought was had. In what is left, is there a statement that something IN THE THOUGHT is mistaken, confused with "
    "something else, or not yet shown? If yes, copy the words of the thought that are being doubted and say in one short line "
    "what would be wrong with them. If no, leave both empty.\n"
    "Output ONLY JSON: {\"doubted_words\": \"...\", \"what_is_wrong\": \"...\", \"found\": true or false}")

# One revision of SYS_ACT, written after seeing its 4 misses on the controls (a reflection that gives a motive AND doubts
# the thought was read as motive only). The controls are therefore a DEV set for act2: it needs the held-out set.
SYS_ACT2 = SYS_ACT.replace(
    "Output ONLY JSON:",
    "Many reflections do both: they give a motive AND say that something in the thought does not hold (for example that it "
    "was put there in place of facing something, or that a harmony or certainty it states is projected onto it). Then choose "
    "\"finds_fault\". Choose \"explains_why\" only if, after the motive, the thought's own content is left as true as "
    "before.\nOutput ONLY JSON:")


def _runs(name: str) -> str:
    return json.loads((ROOT / "docs" / "lab" / "J-3131_data" / "runs" / name).read_text(encoding="utf-8"))["prompt"]


def _anchored() -> str:
    spec = (ROOT / "docs" / "lab" / "J-5040_quote_anchor.py").read_text(encoding="utf-8")
    start = spec.index("SYS = (")
    end = spec.index('if __name__=="__main__"')
    ns: dict = {}
    exec(spec[start:end], ns)  # our own lab file: one string constant
    return ns["SYS"]


# name -> (system prompt loader, json key, function(value) -> True/False/None)
def _bool(v):
    return v if isinstance(v, bool) else None


def _score(v):
    try:
        return float(v) >= 4
    except (TypeError, ValueError):
        return None


def _act(v):
    return (v == "finds_fault") if v in ("finds_fault", "explains_why", "generic") else None


CANDS = {
    "current": (lambda: rep.load_prompt("current"), "genuine", _bool),
    "abs4": (lambda: rep.load_prompt("py:scripts/si_genuine_judge_recal_J2951.py:SYS_ABS"), "score", _score),
    "movable4": (lambda: _runs("j2951_movable_ge4.json"), "score", _score),
    "anchored": (_anchored, "anchored", _bool),
    "act": (lambda: SYS_ACT, "act", _act),
    "claim": (lambda: SYS_CLAIM, "found", _bool),
    "act2": (lambda: SYS_ACT2, "act", _act),
    "actthink": (lambda: SYS_ACT, "act", _act),   # gemma with thinking ON (slower seat setting, same prompt as act)
}


def _post(url: str, body: dict, timeout: int = 600) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def ask(family: str, system: str, user: str, think: bool = False):
    """(parsed dict | None, err, seconds)."""
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    t0 = time.monotonic()
    try:
        if family == "falcon":
            d = _post("http://127.0.0.1:11440/api/chat", {"model": "judge", "stream": False, "format": "json",
                      "messages": msgs, "options": {"temperature": 0.0, "num_predict": 200}})
            txt = d["message"]["content"]
        else:
            d = _post("http://127.0.0.1:11442/v1/chat/completions",
                      {"messages": msgs, "temperature": 0, "max_tokens": 2000 if think else 200,
                       "response_format": {"type": "json_object"},
                       "chat_template_kwargs": {"enable_thinking": think}})
            txt = d["choices"][0]["message"]["content"]
        v = json.loads(txt)
        return (v if isinstance(v, dict) else None), (None if isinstance(v, dict) else "parse"), round(time.monotonic() - t0, 1)
    except Exception as exc:  # noqa: BLE001
        return None, type(exc).__name__, round(time.monotonic() - t0, 1)


def load_set(name: str) -> list[dict]:
    path = rep.FIXTURE if name == "controls" else Path(name)
    return json.loads(path.read_text(encoding="utf-8"))["cases"]


def read_rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def cmd_run(a) -> int:
    load, key, verdict = CANDS[a.cand]
    system = load()
    cases = load_set(a.set)[: a.limit or None]
    label = a.cand + ("_cut400" if a.cut400 else "") + ("" if a.set == "controls" else "_" + Path(a.set).stem)
    out = OUT / f"{label}.jsonl"
    OUT.mkdir(parents=True, exist_ok=True)
    done = {(r["family"], r["id"]) for r in read_rows(out) if r.get("err") is None}
    for fam in ([a.only] if a.only else FAMILIES):
        for c in cases:
            if (fam, c["id"]) in done:
                continue
            th, rf = (c["thought"][:400], c["reflection"][:400]) if a.cut400 else (c["thought"], c["reflection"])
            val, err, el = ask(fam, system, rep.DEFAULT_USER.format(thought=th, reflection=rf), a.cand == "actthink")
            tr = verdict(val.get(key)) if val else None
            if val is not None and tr is None:
                err = "parse"
            row = {"family": fam, "id": c["id"], "label": c["label"], "true": tr, "raw": val, "err": err, "s": el}
            with open(out, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"{label} {fam} {c['id']:12s} {c['label']:16s} -> {tr} {err or ''} {el}s", flush=True)
    print_one(out, cases)
    return 0


def print_one(path: Path, cases: list[dict]) -> None:
    results: dict = {}
    for r in read_rows(path):
        results.setdefault(r["family"], {})[r["id"]] = r   # last row per case wins
    ids = {c["id"] for c in cases}
    results = {f: {i: r for i, r in rs.items() if i in ids} for f, rs in results.items()}
    s = rep.summarize(results, cases)
    for fam, d in s["families"].items():
        n = d["counts"]
        print(f"  {path.stem:22s} {fam:7s} specific {n['specific'][0]}/{n['specific'][0] + n['specific'][1]}  "
              f"hollow {n['hollow'][0]}/{n['hollow'][0] + n['hollow'][1]}  missing {n['specific'][2] + n['hollow'][2]}  "
              f"n={len(results[fam])}/{len(cases)}  {'PASS' if d['passes'] and len(results[fam]) == len(cases) else 'FAIL'}")


def cmd_report(a) -> int:
    for p in sorted(OUT.glob("*.jsonl")):
        name = p.stem
        cases = load_set("controls")
        for extra in sorted(OUT.glob("*.json")):
            if name.endswith("_" + extra.stem):
                cases = load_set(str(extra))
        print_one(p, cases)
    return 0


def cmd_combined(_a) -> int:
    """The J-2951 rule: genuine only if BOTH the act2 question and the live current question say yes (same judge)."""
    for fam in FAMILIES:
        for st in ("", "_heldout", "_heldout2", "_mismatched", "_last100"):
            a, b = ({r["id"]: r for r in read_rows(OUT / f"{c}{st}.jsonl") if r["family"] == fam} for c in ("act2", "current"))
            n = {"specific": [0, 0], "hollow": [0, 0]}   # [true, seen]
            for i in sorted(set(a) & set(b)):
                k = rep.arm(a[i]["label"])
                n[k][1] += 1
                n[k][0] += bool(a[i]["true"] and b[i]["true"])
            if n["specific"][1] or n["hollow"][1]:
                print(f"  {fam:7s} {st.lstrip('_') or 'controls':10s} specific {n['specific'][0]}/{n['specific'][1]}  "
                      f"hollow {n['hollow'][0]}/{n['hollow'][1]}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("cand", choices=list(CANDS))
    r.add_argument("--only", choices=FAMILIES)
    r.add_argument("--cut400", action="store_true")
    r.add_argument("--set", default="controls")
    r.add_argument("--limit", type=int, default=0)
    sub.add_parser("report")
    sub.add_parser("combined")
    a = ap.parse_args()
    return {"run": cmd_run, "report": cmd_report, "combined": cmd_combined}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
