"""Tests for scripts/prompt_seat_gold_bank.py. Reads the committed gold file, writes temp only, no model calls."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import prompt_seat_gold_bank as gb
import prompt_seat_shadow as ps

fx = json.load(open(gb.GOLD_PATH, encoding="utf-8"))["fixtures"]
leg = gb.build_bank(fx, "legacy")["bank"]
assert leg["P-0008"]["n"] == 9 and leg["P-0037"]["n"] == 14, (leg["P-0008"]["n"], leg["P-0037"]["n"])
assert leg["P-0037"]["n_true"] == 3 and leg["P-0008"]["field"] == "veto" and leg["P-0037"]["field"] == "legitimate"
fo = gb.build_bank(fx, "founder")["bank"]
assert list(fo) == ["P-0008"] and fo["P-0008"]["labelers"] == ["travis"]
al = gb.build_bank(fx, "all")["bank"]
assert al["P-0037"]["n"] == 48 and al["P-0008"]["n"] == 48
# the leaked defeater regime is never used: its prompts do not hash into the bank
for f in fx:
    h = ps.fixture_hash(gb.assembled_text(f["system_prompt"], f["user_prompt"]))
    if f["regime"] == "gold_bank_defeater":
        assert h not in al["P-0037"]["gold"]
# join: a shadow row built from a fixture's assembled text scores against its gold
f0 = next(f for f in fx if f["regime"] == "gold_bank_travis_critic" and gb.gold_bool(f) is True)
txt = gb.assembled_text(f0["system_prompt"], f0["user_prompt"])
tmp = tempfile.mkdtemp(prefix="seatgold_")
r = ps.ShadowRunner(lambda p, s: '{"veto": true}', os.path.join(tmp, "s.jsonl"))
row = r.run("P-0008", txt, {"seat": "hot", "output": '{"veto": false}', "wall_s": 1.0}, "cand")
cell = ps.score([row], leg)["P-0008 | cand"]
assert cell["n"] == 1 and cell["candidate_acc"] == 1.0 and cell["incumbent_acc"] == 0.0
# borderline skipped, conflicting duplicate dropped
mk = lambda i, lab: {"fixture_id": i, "prompt_id": "P-0037", "regime": "gold_bank_defeater_clean", "system_prompt": "s",
                     "user_prompt": "u", "gold_label": lab, "labeler": "x"}
b = gb.build_bank([mk("a", "True"), mk("b", "False")], "all")
assert b["bank"]["P-0037"]["n"] == 0 and any("conflicts" in d["why"] for d in b["dropped"])
out = os.path.join(tmp, "bank.json")
assert gb.main(["--set", "legacy", "--out", out]) == 0 and set(json.load(open(out))) == {"P-0008", "P-0037"}
print("OK")
