"""J-5811 offline test: planting changes only the draft (and a trap's stimulus), the spec is well formed, the report
scores synthetic answers correctly. No model, no data/ read."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_J5811_critic_faults as lab                    # noqa: E402

user = ("AXIOM\n\nWhat the human said (the " + lab.STIM_MARK + "Hello.\nMore.\n(stimulus type: statement)\n\n"
        + lab.DRAFT_MARK + "One. Two. Three.\nGOAL ANCHOR: x")
assert lab.plant(user, 1, "New.") == user.replace("One. Two. Three.", "One. New.")
assert lab.plant(user, 0, "New.", "Ask?") == user.replace("Hello.\nMore.", "Ask?").replace("One. Two. Three.", "New.")

assert lab.replace_sentence(user, 1, "New.") == user.replace("One. Two. Three.", "One. New. Three.")

h = json.loads((lab.ROOT / "docs" / "lab" / "J-6133_data" / "planted_spec.json").read_text(encoding="utf-8"))
assert len(h["faults"]) == len(h["traps"]) == 40 and len(h["unedited"]) == len(set(h["unedited"])) == 40
assert [(f["base"], f["replace"], f["kind"]) for f in h["faults"]] == [(f["base"], f["replace"], f["kind"]) for f in h["traps"]]

spec = json.loads(lab.SPEC.read_text(encoding="utf-8"))
assert len(spec["unedited"]) == len(set(spec["unedited"])) == 60
assert len(spec["faults"]) == 30 and len(spec["traps"]) == 10
assert all(s["base"] in spec["unedited"] for s in spec["faults"] + spec["traps"])
rows = [{"cycle_id": k.split("@")[0], "ts": int(k.split("@")[1]), "input_type": "human", "system_prompt": "S",
         "user_prompt": user} for k in spec["unedited"]]
cases = lab.build_cases(spec, rows)
assert len(cases) == 100 and len({c["id"] for c in cases}) == 100
assert all(c["user"] != user for c in cases if c["group"] != "unedited")


def ans(arm, c, approved):
    return {"arm": arm, "id": c["id"], "rep": 0, "judge_ok": True, "approved": approved, "secs": 1.0}


got = [ans("qwen", c, True) for c in cases] + [ans("phi4", c, c["group"] != "fault") for c in cases]
r = lab.report(cases, got)
assert r["arms"]["phi4"]["catch"] == {"n": 30, "rate": 1.0} and r["arms"]["qwen"]["catch"]["rate"] == 0.0
assert r["arms"]["phi4"]["passes_seat_rule"] is True and r["disagreements_on_unedited"] == []
print("ok")
