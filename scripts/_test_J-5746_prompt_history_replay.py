"""J-5746: scripts/prompt_history_replay.py on a fake data directory, every model and embed call stubbed."""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tempfile
from pathlib import Path

_TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_TREE / "scripts"))
sys.stdout.reconfigure(encoding="utf-8")

import prompt_composition_census as census
import prompt_history_replay as rp

FAILS: list[str] = []
NOW = 1_800_000_000.0


def check(name: str, ok: bool) -> None:
    print(("PASS " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


HEAD_SYS = "You are the voice of the thing, and you speak with a lantern's patience."
USER = ("Emotional state:\n{mood}\n\nThe private reflection draft, to be said:\n{thought}\n\n"
        "Now say it in your own cadence, warmly.")


def row(ts, mood, thought, kind="human"):
    return {"ts": ts, "cycle_id": f"c{ts}", "input_type": kind, "raw_input": thought, "system_prompt": HEAD_SYS,
            "user_prompt": USER.format(mood=mood, thought=thought), "output": {"final": "x"}}


def main() -> None:
    lits = census.literal_pieces(f"a = {HEAD_SYS!r}\nb = {USER!r}\n")
    tagger = census.Tagger(lits, set())
    own = row(NOW, "a slow grey calm over everything", "the tide keeps its own count of me")
    don = row(NOW - 90 * 86400, "bright restless hunger for the shore", "the first door I ever opened stuck")
    oth = row(NOW - 100, "a flat tired hush tonight", "nobody lit the second lamp again")

    def secs(r):
        return {f: rp.split_sections(r[f + "_prompt"], tagger.tag(r[f + "_prompt"], [r["raw_input"]], []),
                                     census._BLOCK_RE) for f in ("system", "user")}

    o, d, t = secs(own), secs(don), secs(oth)
    check("sections rebuild the prompt exactly", rp.join_sections(o["user"]) == own["user_prompt"])
    neutral = json.loads((rp._LAB / "neutral_kind.json").read_text(encoding="utf-8"))
    arms, stats = rp.build_arms("voice", o, d, t, neutral, None)
    check("arm 1 is the stored prompt", arms["1"] == (own["system_prompt"], own["user_prompt"]))
    check("arm 2: donor's mood, own thought, own kind text",
          "bright restless hunger" in arms["2"][1] and "slow grey calm" not in arms["2"][1]
          and "the tide keeps its own count" in arms["2"][1] and "warmly" in arms["2"][1] and arms["2"][0] == HEAD_SYS)
    check("arm 3: no real kind text, own blocks whole",
          "lantern" not in arms["3"][0] and "warmly" not in arms["3"][1] and "slow grey calm" in arms["3"][1]
          and "the tide keeps its own count of me" in arms["3"][1])
    check("arm 4: neutral text with donor history",
          "bright restless hunger" in arms["4"][1] and "warmly" not in arms["4"][1])
    check("control swaps only the present input",
          "nobody lit the second lamp" in arms["ctrl"][1] and "slow grey calm" in arms["ctrl"][1])
    check("all history swapped", stats["chars_swapped"] == stats["chars_total"] > 0)

    picked = rp.pick_rows([own, don, oth], NOW, 5, __import__("random").Random(1))
    check("donor is at least 60 days older", picked and all(a["ts"] - b["ts"] >= rp.DONOR_MIN_AGE_S
                                                            for a, b, _ in picked))
    check("census gate refuses unattributed text",
          rp.census_passes({s: {"last_30_days": {"pooled": {"U": 11}}} for s in rp.SITES}) != [])

    with tempfile.TemporaryDirectory() as tmp:
        data, work = Path(tmp) / "data", Path(tmp) / "work"
        (data / "training").mkdir(parents=True)
        (data / "identity").mkdir()
        for site in rp.SITES:
            with open(data / "training" / f"{site}.jsonl", "w", encoding="utf-8") as f:
                for i in range(4):
                    for r in (row(NOW - 90 * 86400 - i, f"old weather number {i} in me", f"an old matter number {i}"),
                              row(NOW - 3600 - i, f"new weather number {i} in me",
                                  f"{['harbour bells', 'quince jam', 'wolf tracks', 'violet ink'][i]} again")):
                        f.write(json.dumps(r) + "\n")
        report = Path(tmp) / "census.json"
        report.write_text(json.dumps({s: {"last_30_days": {"pooled": {"U": 0.0}}} for s in rp.SITES}), encoding="utf-8")
        args = argparse.Namespace(census=str(report), data=str(data), work=str(work), reading="past", newborn="",
                                  rows=4, now=NOW, no_git=True, judge_url="u", judge_model="m")
        census.code_literals = lambda repo, use_git: lits      # the fixture's own template is the "code"
        rp.prepare(args)
        prepared = rp.read_jsonl(work / "prepared_past.jsonl")
        check("prepared rows for every site", len(prepared) == 12)

        counter = {"n": 0}

        async def fake(system, user):
            counter["n"] += 1
            return {"draft": user, "synthesis": user, "final": user, "confidence": 0.5,
                    "should_respond": True, "response_type": "answer"}

        async def fake_judge(system, user):
            return {"same_writer": True, "why": "w"}

        asyncio.run(rp.generate(args, {s: fake for s in rp.SITES}))
        check("5 arms x 3 samples per row", counter["n"] == 12 * 5 * 3)
        asyncio.run(rp.generate(args, {s: fake for s in rp.SITES}))
        check("rerun skips done calls", counter["n"] == 180)
        asyncio.run(rp.judge(args, fake_judge))
        check("every output judged", len(rp.read_jsonl(work / "judge_past.jsonl")) == 180)

        def embed(text):   # letter-pair counts: identical text -> distance 0
            v = [0.0] * 676
            s = [c for c in text.lower() if "a" <= c <= "z"]
            for a, b in zip(s, s[1:]):
                v[(ord(a) - 97) * 26 + ord(b) - 97] += 1
            return v

        rp.analyse(args, embed)
        rep = json.loads((work / "report_past.json").read_text(encoding="utf-8"))
        v = rep["voice"]
        check("identical samples give zero noise", abs(v["noise"]["mean"]) < 1e-9)
        check("history, kind and control all move", v["history"]["mean"] > 0 and v["kind"]["mean"] > 0
              and v["positive_control_passes"])

        silent = {("voice", 0): {a: {k: {"final": ""} for k in range(3)} for a in rp.ARMS}}
        check("silent outputs need no vector", rp.effects(silent, embed, "voice")["noise"]["mean"] == 0.0)

        args.reading, args.newborn = "newborn", ""
        try:
            rp.prepare(args)
            check("newborn refused without empty-store texts", False)
        except SystemExit as exc:
            check("newborn refused without empty-store texts", "Emotional state" in str(exc))


main()
print(f"{len(FAILS)} failure(s)")
raise SystemExit(1 if FAILS else 0)
