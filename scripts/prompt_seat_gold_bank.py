"""J-5852, prompt_seat_routing P2: convert the J-5684 gold banks into the scorer's bank format. No model calls.

Scorer format (scripts/prompt_seat_shadow.py score): {prompt_id: {"field": F, "gold": {fixture_hash: bool}}}.
  P-0008 critic   field "veto"       True = evasion (the critic should veto), False = voice. Borderline is skipped.
  P-0037 defeater field "legitimate" True = the new evidence legitimately defeats the stand.
The key is prompt_seat_shadow.fixture_hash(assembled_text(system, user)): the same text a ShadowRunner.run(prompt_text)
call is given, so a shadow row joins its gold case. assembled_text is the one place that joining rule lives.

Sets: "founder" = only labels Travis made (critic n=7 after borderline); "legacy" = the original banks the 11-18 benchmark
used (Critic Travis n=9, Defeater n=14, the latter Claude-labelled 2026-08-25); "all" = founder + Claude labels, using the clean
defeater bank (gold_bank_defeater leaks the answer into the prompt and is never used). A hash that two cases share with
conflicting labels is dropped and listed, never resolved by guessing.

Run: python scripts/prompt_seat_gold_bank.py --set all --out PATH      (writes only PATH)
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, "scripts"))
import prompt_seat_shadow as ps  # noqa: E402

GOLD_PATH = os.path.join(_ROOT, "docs", "lab", "J-5684_data", "gold_banks.json")
FIELDS = {"P-0008": "veto", "P-0037": "legitimate"}
# regime -> sets it belongs to
REGIMES = {"gold_bank_travis_critic": {"founder", "legacy", "all"}, "gold_bank_critic_claude": {"all"},
           "gold_bank_defeater_clean": {"legacy", "all"}}
LEGACY_LABELERS = {"travis", "claude (2026-08-25 lab)"}   # the original Critic n=9 and Defeater n=14 banks


def assembled_text(system_prompt: str, user_prompt: str) -> str:
    """System then user, blank line between. The shadow runner must be handed exactly this string."""
    return f"{system_prompt or ''}\n\n{user_prompt or ''}"


def gold_bool(fix: dict):
    """True/False, or None when the case has no usable label (borderline)."""
    raw = fix.get("gold_label")
    if fix["prompt_id"] == "P-0037":
        return raw in (True, "True")
    lab = ast.literal_eval(raw) if isinstance(raw, str) else (raw or {})
    label = lab.get("travis_label") or lab.get("claude_label")
    return None if label not in ("evasion", "voice") else label == "evasion"


def build_bank(fixtures: list, which: str = "all") -> dict:
    bank, seen, dropped = {}, {}, []
    for fix in fixtures:
        if which not in REGIMES.get(fix.get("regime"), ()):
            continue
        if which == "legacy" and fix.get("labeler") not in LEGACY_LABELERS:
            continue
        val = gold_bool(fix)
        if val is None:
            dropped.append({"fixture_id": fix["fixture_id"], "why": "borderline"})
            continue
        h = ps.fixture_hash(assembled_text(fix.get("system_prompt"), fix.get("user_prompt")))
        key = (fix["prompt_id"], h)
        if key in seen:
            if seen[key][0] != val:
                bank[fix["prompt_id"]]["gold"].pop(h, None)
                dropped.append({"fixture_id": fix["fixture_id"], "why": f"conflicts with {seen[key][1]}"})
            else:
                dropped.append({"fixture_id": fix["fixture_id"], "why": f"duplicate of {seen[key][1]}"})
            continue
        seen[key] = (val, fix["fixture_id"])
        spec = bank.setdefault(fix["prompt_id"], {"field": FIELDS[fix["prompt_id"]], "gold": {}, "labelers": set()})
        spec["gold"][h] = val
        spec["labelers"].add(str(fix.get("labeler")))
    for spec in bank.values():
        spec["labelers"] = sorted(spec["labelers"])
        spec["n"] = len(spec["gold"])
        spec["n_true"] = sum(spec["gold"].values())
    return {"set": which, "bank": bank, "dropped": dropped}


def to_scorer_bank(built: dict) -> dict:
    """The shape score() takes (it ignores the extra n / labelers keys, which stay for the reader)."""
    return built["bank"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["founder", "legacy", "all"], default="all")
    ap.add_argument("--gold", default=GOLD_PATH)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.gold, encoding="utf-8") as fh:
        fixtures = json.load(fh)["fixtures"]
    built = build_bank(fixtures, a.set)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(to_scorer_bank(built), fh, indent=1)
    for pid, s in built["bank"].items():
        print(f"{pid} field={s['field']} n={s['n']} true={s['n_true']} labelers={s['labelers']}")
    print(f"dropped {len(built['dropped'])}: " + "; ".join(f"{d['fixture_id']} ({d['why']})" for d in built["dropped"][:8]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
