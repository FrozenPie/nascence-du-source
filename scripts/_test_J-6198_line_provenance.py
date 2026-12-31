"""Hermetic test for J-6198: the provenance rows name the Table lines in the idle prompt and fingerprint the call.

No model call, no live data: every log path and the switch file are redirected into a temp dir.
Run:  python scripts/_test_J-6198_line_provenance.py   (from the tree under test)
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402  BEFORE lab_env
assert Path(core.__file__).resolve().is_relative_to(ROOT), (core.__file__, ROOT)
from core import flow_switch, model_client, mood, prompt_budget as pb, prompt_call_provenance as pcp  # noqa: E402
from core import speech_timing_shadow, telemetry  # noqa: E402
from core import prompt_lines as pl  # noqa: E402
from nodes.idle_thought.seed_part_voice import seed_part_user_prompt  # noqa: E402

ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + ("" if cond else f"  {detail}"))


def rows(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


class Affect:
    valence, arousal, surprise, fear = -0.4, 0.3, 0.0, 0.0


PARTS = [
    mood.mood_line_words(Affect()),
    pl.pool("wander_lead_exchanged")[1] + "\n  (you notice) the wind in the grass",
    pl.render("idle.seed.previous_thought", thought="the lamp, again"),
    pl.render("idle.seed.lane2_cup", topic="lamp, the", when=pl.text("idle.seed.lane2_cup.hour")),
    pl.text("idle.pool.opener_note.c").format(openers="\"I wonder\""),
    pl.render("idle.seed.founder_recall", items=pl.render("idle.seed.founder_recall.item", when="Tue", said="go on")),
]
WANT = ["idle.wrapper.head", "idle.seed.mood", "idle.pool.wander_lead.exchanged.b", "idle.seed.previous_thought",
        "idle.seed.lane2_cup", "idle.seed.lane2_cup.hour", "idle.pool.opener_note.c", "idle.seed.founder_recall",
        "idle.seed.founder_recall.item", "idle.wrapper.ask.quiet"]

# call_node is run for real up to the post: its own logs are silenced so a run from the main tree writes nothing live
for mod, names in ((telemetry, ("log_llm_call", "log_thought_station", "log_llm_latency")),
                   (speech_timing_shadow, ("log_call",))):
    for n in names:
        assert hasattr(mod, n), n
        setattr(mod, n, lambda *a, **k: None)

with tempfile.TemporaryDirectory(prefix="J-6198_") as td:
    tmp = Path(td)
    pb._LOG, pb._SAMPLES, pb._PROV = tmp / "shadow.jsonl", tmp / "samples.jsonl", tmp / "prov.jsonl"
    pcp._FILE = tmp / "calls.jsonl"
    flow_switch._SWITCH_F = tmp / "flow_switches.json"
    for voiced in (False, True):
        flow_switch._SWITCH_F.write_text(json.dumps({"prompt_call_provenance": True, "idle_noticing": voiced,
                                                     "idle_first_person": voiced}), encoding="utf-8")
        flow_switch._cache.update({"ts": 0.0, "v": {}, "path": None})
        user = seed_part_user_prompt(PARTS, pl.text("idle.wrapper.ask.quiet"))
        print(f"voice switches {'on' if voiced else 'off'}")
        check("the wrapper is reworded only when the switches are on", (pl.text("idle.wrapper.head") in user) != voiced)
        pb.observe_assembly(PARTS, system_prompt="S", source="test", cycle_id=f"c{int(voiced)}", user_prompt=user)
        row = rows(pb._PROV)[-1]
        got = [x.split("@")[0] for x in row["lines"] or []]
        check("the assembly row names the lines, in prompt order", got == WANT, got)
        check("every id carries a revision", all("@" in x for x in row["lines"]))
        check("the voice switches are on the row",
              row["voice"] == {"idle_noticing": voiced, "idle_first_person": voiced}, row["voice"])
        try:
            asyncio.run(asyncio.wait_for(model_client.call_node(
                "http://127.0.0.1:1", "S", user, temperature=0.75, max_tokens=256, timeout=1), 5))
        except BaseException:
            pass
        call = rows(pcp._FILE)[-1]
        check("the call row joins the assembly row", call["assembly_sha256"] == row["assembly_sha256"]
              and call.get("cycle") == row["cycle"] and call.get("lines") == row["lines"], call)
        check("the call row carries sampling and a fingerprint", call["temperature"] == 0.75
              and call["max_tokens"] == 256 and len(call["execution_sha256"]) == 16, call)
        check("no prompt text in either row", "lamp, again" not in pcp._FILE.read_text(encoding="utf-8"))

    a = rows(pcp._FILE)[-1]["execution_sha256"]
    for temp in (0.75, 0.8):
        pcp.observe_call("S", user, len(user), a and "http://127.0.0.1:1", "x", rows(pcp._FILE)[-1]["model"],
                         rows(pcp._FILE)[-1]["num_ctx"], "",
                         {k: (temp if k == "temperature" else rows(pcp._FILE)[-1][k])
                          for k in ("temperature", "max_tokens", "json_mode", "think", "grammar")})
    same, other = rows(pcp._FILE)[-2]["execution_sha256"], rows(pcp._FILE)[-1]["execution_sha256"]
    check("same request same fingerprint; another temperature another", same == a and other != a, (a, same, other))
    pcp.observe_call("S", "a station with no idle prompt", 10)
    check("other stations get no lines and no fingerprint without sampling",
          "lines" not in rows(pcp._FILE)[-1] and "execution_sha256" not in rows(pcp._FILE)[-1])
    check("the bare concern tail is known from the pick",
          pl.lines_in("x", ["a concern."], None, [["concern_tail", 3, 4]]) == [pl.revision_id("idle.pool.concern_tail.d")])

print("ALL PASS" if ok_all else "FAILED")
sys.exit(0 if ok_all else 1)
