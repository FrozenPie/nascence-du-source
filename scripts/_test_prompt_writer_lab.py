"""Tests for scripts/prompt_writer_lab.py (J-4904, stubs only). Run: python scripts/_test_prompt_writer_lab.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prompt_writer_lab as L

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


# gate 1: dry run reproduces control scores exactly
fx = L.pick_fixtures()
c1, c2 = L.control_scores(fx), L.control_scores(L.pick_fixtures())
check("control scores reproduce exactly (two builds)", c1 == c2)
r1, r2 = L.run_dry(3), L.run_dry(3)
check("whole dry run deterministic", json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True))
check("dry run control equals standalone control", r1["control"] == c1)
check("meta hash on every matrix cell", all(c["meta_prompt_hash"] == L.META_PROMPT_HASH for c in r1["matrix"]))

# gate 2: planted invented entity is caught
src = "I am in the garden at 5 o'clock holding Phoebe's question about birds."
check("clean rewrite passes", L.check_fidelity("In the garden at 5 I hold Phoebe's question about birds.", src)["ok"])
bad = L.check_fidelity("In the garden at 5 I hold Phoebe's question about Zanzibar.", src)
check("planted entity caught", not bad["ok"] and "zanzibar" in bad["invented"]["entities"])
check("invented number caught", "47" in L.check_fidelity("I counted 47 birds in the garden.", src)["invented"]["numbers"])
check("invented place caught", "harbour" in L.check_fidelity("I walked to the harbour.", src)["invented"]["places"])
pl = r1["planted_inventing_writer"]
check("inventing stub writer rate 100% and over defeater", pl["fidelity_failure_rate"] == 1.0 and pl["fidelity_over_10pct_defeater"])
check("faithful stub writers pass fidelity", all(c["fidelity_failure_rate"] == 0.0 for c in r1["matrix"]))

# scoring
g = L.gold_accuracy(["yes"] * 4, ["yes", "yes", "yes", "no"])
check("constant-answer collapse flagged, no win over majority", g["constant_answer_collapse"] and not g["beats_majority"])
g2 = L.gold_accuracy(["yes", "no", "yes", "no"], ["yes", "no", "yes", "yes"])
check("accuracy vs majority", g2["accuracy"] == 0.75 and g2["majority_baseline"] == 0.75 and not g2["beats_majority"])
check("first-three reuse", L.first_three_reuse(["The wind is up", "the wind is low", "Quiet now here"]) == round(2 / 3, 4))
check("sim to recent identical = 1", L.sim_to_recent("wind garden cat", ["wind garden cat"]) == 1.0)
check("variance beside win rate", all("win_rate_between_sample_variance" in c for c in r1["matrix"]))

# judge: third family, blind, order randomised
q, m = L.StubModel("qwen"), L.StubModel("mistral")
try:
    L.check_judge_family(L.StubModel("qwen"), q, m)
    check("judge in writer family refused", False)
except ValueError:
    check("judge in writer family refused", True)
orders = {L.pairwise(m, "a b c", "a", L.seeded("t", i))["order"] for i in range(40)}
check("pairwise order is randomised", orders == {"AB", "BA"})
check("blind result independent of order", len({L.pairwise(m, "a b c d", "a", L.seeded("t", i))["a_wins"] for i in range(40)}) == 1)
check("all matrix judges are third family", all(c["judge"] not in (c["writer"], c["reader"]) for c in r1["matrix"]))

# safety
class Real:  # not a stub
    base_url = "http://127.0.0.1:11433"
try:
    L.assert_stub(Real())
    check("non-stub refused", False)
except SystemExit:
    check("non-stub refused", True)
st = L.StubModel("x"); st.base_url = "http://127.0.0.1:11439"
try:
    L.assert_stub(st)
    check("Du port refused", False)
except SystemExit:
    check("Du port refused", True)
check("writer temp 0.3, default N 5", L.WRITER_TEMPERATURE == 0.3 and L.DEFAULT_N == 5)

# ablation and selector (text of parts unchanged)
parts = L.fixture_parts(fx[0], L.load_samples())
check("ablation: one row per part", len(L.ablation_arm(fx[0], parts, q)) == len(parts))
sel = L.selector_arms(fx[0], parts, q, q, 0)
check("selector arms: model + embed, text unchanged", {s["arm"] for s in sel} == {"selector_model", "selector_embed"} and all(s["n_parts_text_changed"] == 0 for s in sel))

# growth writes a copy, never the live file
before = L.FIXTURES_PATH.stat().st_mtime_ns
with tempfile.TemporaryDirectory() as d:
    res = L.propose_growth(Path(d) / "grown.json")
check("growth copy written, live fixture untouched", res["added"] > 0 and L.FIXTURES_PATH.stat().st_mtime_ns == before)

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
