"""J-6460 / F-7689: replay the human-cycle Critic on its stored prompts with the TASK rider and GOAL ANCHOR toggled.

Arms are built from data/training/critic.jsonl, whose user_prompt is the text that was sent, so arm 'stored' is the
live prompt byte for byte. 'rider_flip' removes the rider where it was sent and appends it where it was not;
'no_anchor' and 'neither' apply only to rows that carried the GOAL ANCHOR line. With --control, every arm is also run
with another row's draft swapped in: stored drafts are nearly all approved (1 rejection in 52), so without a draft
that does not answer the message, "no verdict changed" says nothing about what the rider stops the Critic catching.

Read-only on live data. Resumable: rows are appended to <out>/rows.jsonl and keys already there are skipped.
    python scripts/replay_critic_rider_j6460.py --dry                       # build arms, count calls, no model
    python scripts/replay_critic_rider_j6460.py --control --deadline 2026-12-28T09:00
    python scripts/replay_critic_rider_j6460.py --summary
"""
from __future__ import annotations

import argparse
import asyncio
import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
LIVE = Path("C:/Nascence")
SINCE = dt.datetime(2026, 11, 26, 15, 51).timestamp()
HOT = "http://127.0.0.1:11433"
RIDER_RE = re.compile(r"\n\n\[EVALUATION MODE: TASK .*?what was asked\.\]\n", re.S)
ANCHOR_RE = re.compile(r"\n\nGOAL ANCHOR: the task is: '.*?flag it in corrections\.", re.S)
RIDER = ("\n\n[EVALUATION MODE: TASK — axiom consistency check SUSPENDED. "
         "Apply ONLY content quality: (1) Did the draft engage the actual topic? "
         "(2) Is it complete and not evasive? (3) Does it avoid GLIB AGREEABLENESS "
         "and zero-cost non-answers? DO NOT enforce the philosophical axiom. "
         "Approve any response that genuinely addresses what was asked.]\n")
DRAFT_HEAD = "The entity's private reflection draft to evaluate:\n"
DRAFT_RE = re.compile(re.escape(DRAFT_HEAD) + r"(.*?)(?=\n\nGOAL ANCHOR: |\n\n\[EVALUATION MODE|\Z)", re.S)


# J-6791 / F-8097: a sixth Critic check, lab only. Swaps the SYSTEM prompt; the user prompt is the stored one.
CHECK6 = ("6. ANSWERING SOMETHING ELSE - the draft takes up nothing the human's message says or asks; it reads as a "
          "reply to a different message. A draft that takes up any part of it, in its own register or by metaphor, "
          "passes.")
CHECK6_BEFORE = "APPROVE (approved=true) any draft"


def with_check6(system: str) -> str:
    for old in (CHECK6_BEFORE, "(1\u20135)"):
        assert system.count(old) == 1, f"system prompt no longer holds {old!r} exactly once"
    return system.replace(CHECK6_BEFORE, CHECK6 + "\n\n" + CHECK6_BEFORE).replace("(1\u20135)", "(1\u20136)")


def check6_tasks(tasks: list[dict]) -> list[dict]:
    """The stored arm again with the swapped system prompt, one full pass per rep so a stopped run is still usable."""
    out = [{**t, "arm": "check6", "key": t["key"].replace("|stored|", "|check6|"), "system": with_check6(t["system"])}
           for t in tasks if t["arm"] == "stored"]
    return sorted(out, key=lambda t: int(t["key"].rsplit("|", 1)[1]))


def load_rows(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("node") == "critic" and r.get("input_type") == "human" and r.get("ts", 0) >= SINCE:
            out.append(r)
    return out


def arms(prompt: str) -> dict[str, str]:
    has_rider, has_anchor = bool(RIDER_RE.search(prompt)), bool(ANCHOR_RE.search(prompt))
    a = {"stored": prompt,
         "rider_flip": RIDER_RE.sub("", prompt) if has_rider else prompt + RIDER}
    if has_anchor:
        a["no_anchor"] = ANCHOR_RE.sub("", prompt)
        if has_rider:
            a["neither"] = RIDER_RE.sub("", a["no_anchor"])
    return a


def build(rows: list[dict], reps: int, control: bool) -> list[dict]:
    drafts = [m.group(1) if (m := DRAFT_RE.search(r["user_prompt"])) else None for r in rows]
    tasks = []
    for i, r in enumerate(rows):
        variants = {"real": r["user_prompt"]}
        other = drafts[(i + len(rows) // 2) % len(rows)]
        if control and drafts[i] is not None and other is not None:
            variants["swapped"] = DRAFT_RE.sub(lambda _m: DRAFT_HEAD + other, r["user_prompt"], count=1)
        for variant, prompt in variants.items():
            for arm, text in arms(prompt).items():
                for rep in range(reps):
                    tasks.append({"key": f"{r['cycle_id']}|{int(r['ts'])}|{variant}|{arm}|{rep}",
                                  "row": f"{r['cycle_id']}|{int(r['ts'])}", "variant": variant, "arm": arm,
                                  "rider_sent": bool(RIDER_RE.search(r["user_prompt"])),
                                  "system": r["system_prompt"], "user": text})
    return tasks


def done_rows(out: Path) -> list[dict]:
    f = out / "rows.jsonl"
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def summary(out: Path) -> None:
    votes: dict[tuple, list[bool]] = collections.defaultdict(list)
    sent = {}
    errors = 0
    for d in done_rows(out):
        if d.get("approved") is None:
            errors += 1
            continue
        votes[(d["variant"], d["arm"], d["row"])].append(d["approved"])
        sent[d["row"]] = d["rider_sent"]
    maj = {k: sum(v) * 2 > len(v) for k, v in votes.items()}
    print(f"errors: {errors}")
    for variant in ("real", "swapped"):
        for arm in ("rider_flip", "no_anchor", "neither"):
            pairs = [(k[2], maj[(variant, "stored", k[2])], v) for k, v in maj.items()
                     if k[0] == variant and k[1] == arm and (variant, "stored", k[2]) in maj]
            if not pairs:
                continue
            for was_sent in (True, False):
                p = [(a, b) for row, a, b in pairs if sent[row] is was_sent]
                if p:
                    print(f"{variant:8} {arm:11} rider_sent={was_sent!s:5} rows={len(p):3} "
                          f"rejected stored={sum(not a for a, _ in p)} arm={sum(not b for _, b in p)} "
                          f"changed={sum(a != b for a, b in p)}")


async def run(tasks: list[dict], out: Path, deadline: dt.datetime) -> None:
    from core.model_client import call_node_json   # core before lab_env
    sys.path.append(str(Path.home() / ".claude/skills/job-queue"))
    from lab_env import isolate

    seen = {d["key"] for d in done_rows(out) if d.get("approved") is not None}
    todo = [t for t in tasks if t["key"] not in seen]
    print(f"{len(todo)} calls to make, {len(seen)} already done")
    out.mkdir(parents=True, exist_ok=True)
    with isolate(db="empty"), (out / "rows.jsonl").open("a", encoding="utf-8") as fh:
        for n, t in enumerate(todo):
            if dt.datetime.now() >= deadline:
                print(f"deadline reached after {n} calls; rerun to resume")
                return
            row = {k: t[k] for k in ("key", "row", "variant", "arm", "rider_sent")}
            try:
                data = await call_node_json(HOT, t["system"], t["user"], max_tokens=512, temperature=0.2)
                row.update(approved=bool(data.get("approved", True)), corrections=data.get("corrections", []))
            except Exception as exc:
                row.update(approved=None, error=str(exc))
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=Path, default=LIVE / "data/training/critic.jsonl")
    ap.add_argument("--out", type=Path, default=LIVE / "data/_lab/J-6460")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--control", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--check6", action="store_true", help="J-6791: only the stored arm under the six-check system prompt")
    ap.add_argument("--same-rows-as", type=Path, help="keep only rows an earlier run's rows.jsonl holds")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--deadline", type=dt.datetime.fromisoformat, help="local time; required for a model run")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.summary:
        summary(a.out)
        return
    rows = load_rows(a.rows)
    if a.same_rows_as:   # the swapped pairing depends on the row count, so a grown log would re-pair the drafts
        keep = {d["row"] for d in done_rows(a.same_rows_as.parent)}
        rows = [r for r in rows if f"{r['cycle_id']}|{int(r['ts'])}" in keep]
    tasks = build(rows, a.reps, a.control)
    if a.check6:
        tasks = check6_tasks(tasks)
    if a.dry:
        flags = [(bool(RIDER_RE.search(r["user_prompt"])), bool(ANCHOR_RE.search(r["user_prompt"]))) for r in rows]
        stray = sum(("EVALUATION MODE: TASK" in t["user"] and t["arm"] == "neither")
                    or ("GOAL ANCHOR:" in t["user"] and t["arm"] in ("no_anchor", "neither")) for t in tasks)
        print(f"rows={len(rows)} rider={sum(f[0] for f in flags)} anchor={sum(f[1] for f in flags)} "
              f"both={sum(all(f) for f in flags)} calls={len(tasks)} stray={stray} "
              f"by_variant={dict(collections.Counter(t['variant'] for t in tasks))}")
        return
    if not a.deadline or dt.datetime.now() >= a.deadline:
        sys.exit("--deadline is required and must be in the future")
    asyncio.run(run(tasks, a.out, a.deadline))
    summary(a.out)


if __name__ == "__main__":
    main()
