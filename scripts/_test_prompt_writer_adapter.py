"""Stub tests for scripts/prompt_writer_adapter.py (J-5287). No socket is opened: every caller is a fake."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prompt_writer_adapter as ad  # noqa: E402
import prompt_writer_lab as lab  # noqa: E402

calls = []


def make_caller(invent_family=None, bad_judge=False, fail_family=None):
    def caller(base_url, model, backend, system, user, **kw):
        calls.append((base_url, model, system, user, kw))
        fam = model.split(":")[0]
        if fam == fail_family:
            return {"ok": False, "error": "x", "wall_s": 0.1}
        if system == ad.SELECTOR_SYSTEM:
            return {"ok": True, "content": '{"parts": [3, 1, 2, 9]}', "wall_s": 0.1, "prompt_tokens": 5, "output_tokens": 3}
        if system == ad.JUDGE_SYSTEM:
            c = "maybe" if bad_judge else ("X" if len(user) % 2 else "Y")
            return {"ok": True, "content": c, "wall_s": 0.1}
        if system == lab.WRITER_META_PROMPT:
            body = user.split("Candidate parts:\n", 1)[1]
            import re
            text = "I am doing this task. " + re.sub(r"\[\d+\] ", "", body)
            if fam == invent_family:
                text += " I recall Zanzibar had 47 lanterns."
            return {"ok": True, "content": text, "wall_s": 0.2, "prompt_tokens": 10, "output_tokens": 20}
        return {"ok": True, "content": json.dumps({"label": "yes"}), "wall_s": 0.1}
    return caller


def specs(fams=("qwen", "gemma", "mistral"), port=11455):
    return [{"family": f, "model": f + ":x", "base_url": f"http://127.0.0.1:{port}", "backend": "ollama"} for f in fams]


fixtures = json.loads(lab.FIXTURES_PATH.read_text(encoding="utf-8"))["fixtures"]
samples = lab.load_samples()

# 1 gates: Du port refused (even with confirm), spare port needs cpu flag or du-down
for port in (11433, 11437, 11442):
    try:
        ad.run_prong_c(specs(port=port), fixtures, samples, caller=make_caller(), confirmed_du_down=True)
        raise AssertionError("port not refused")
    except SystemExit as e:
        assert "Du's port range" in str(e), e
try:
    ad.run_prong_c(specs(), fixtures, samples, caller=make_caller())
    raise AssertionError("ungated run allowed")
except SystemExit as e:
    assert "BLOCKED" in str(e)
assert not calls, "a model was called before the gates passed"

# 2 parsing
assert ad.parse_selection('{"parts": [3,1,2,9]}', 4, 3) == [0, 1, 2]
assert ad.parse_selection("junk", 4, 3) is None
assert ad.parse_verdict("x.") == "X" and ad.parse_verdict("maybe") is None and ad.parse_verdict(None) is None

# 3 full run via cpu-spare path, n=2
res = ad.run_prong_c(specs(), fixtures, samples, n=2, caller=make_caller(invent_family="gemma"), cpu_spare_port=True)
assert res["confidence"] == "inferred" and res["moves_no_seat"]
assert res["missing_targets"] == [] and any("reader_fresh_read" in c["control_sources"] for c in res["matrix"])
assert len(res["matrix"]) == 9 and not res["skipped_cells"]
for c in res["matrix"]:
    assert c["judge"] not in (c["writer"], c["reader"]) and c["confidence"] == "inferred"
    assert "win_rate_between_sample_variance" in c
    if c["writer"] == "gemma":
        assert c["fidelity_failure_rate"] == 1.0 and c["fidelity_over_10pct_defeater"]
    else:
        assert c["fidelity_failure_rate"] == 0.0, c
assert res["ablation"] and res["selector"]
assert all(r["n_parts_text_changed"] == 0 for r in res["selector"] if r.get("picked"))
# no-cut: every writer call carried every part whole
for (_, _, system, user, kw) in calls:
    if system == lab.WRITER_META_PROMPT:
        assert kw["num_ctx"] == ad.NUM_CTX
for fx in fixtures:
    pass
w = [c for c in calls if c[2] == lab.WRITER_META_PROMPT and "Task:\n" + lab.TASK_SPECS["P-0022"] in c[3]]
parts0 = lab.fixture_parts(next(f for f in fixtures if f["prompt_id"] == "P-0022"), samples)
assert all(p in w[0][3] for p in parts0), "a part was cut"
assert set(res["cost"]) == {"qwen", "gemma", "mistral"} and all(v["calls"] > 0 for v in res["cost"].values())

# 4 two families only: no third-family judge, cells skipped not faked
r2 = ad.run_prong_c(specs(("qwen", "gemma")), fixtures, samples, n=1, caller=make_caller(), cpu_spare_port=True)
assert len(r2["matrix"]) == 2 and len(r2["skipped_cells"]) == 2 and all(c["writer"] == c["reader"] for c in r2["matrix"])

# 5 failed calls are counted, not scored as a loss; unparseable judge is a tie
r3 = ad.run_prong_c(specs(), fixtures, samples, n=1, caller=make_caller(bad_judge=True, fail_family="mistral"),
                    cpu_spare_port=True)
assert r3["cost"]["mistral"]["failed_calls"] == r3["cost"]["mistral"]["calls"]
assert any(c["win_rate_vs_control"] is None and c["judge_ties_or_failed"] > 0 for c in r3["matrix"])

# 6 Phase 0 still gated: a non-stub is refused by lab.assert_stub
try:
    lab.assert_stub(ad.AdapterModel(specs()[0], make_caller()))
    raise AssertionError("lab gate weakened")
except SystemExit:
    pass
# 7 degenerate arms: a one-part fixture is skipped and listed; the selector never picks every part
single = {s["fixture"] for s in res["skipped_arms"]}
assert single and not any(r["fixture"] in single for r in res["ablation"] + res["selector"])
for r in res["selector"]:
    fx = next(f for f in fixtures if f["fixture_id"] == r["fixture"])
    assert len(r["picked"]) < len(lab.fixture_parts(fx, samples))

# 8 resume: a run that dies part way costs only the missing calls the second time, and ends with the same result
import tempfile
with tempfile.TemporaryDirectory() as td:
    j = Path(td) / "j.jsonl"
    inner, made = make_caller(), []

    def dying(*a, **kw):
        if len(made) == 40:
            raise KeyboardInterrupt
        made.append(1)
        return inner(*a, **kw)

    try:
        ad.run_prong_c(specs(), fixtures, samples, n=2, caller=ad.JournaledCaller(j, dying), cpu_spare_port=True)
        raise AssertionError("did not die")
    except KeyboardInterrupt:
        pass
    j.open("a", encoding="utf-8").write('{"key": "half')
    before = len(calls)
    jc = ad.JournaledCaller(j, make_caller())
    r4 = ad.run_prong_c(specs(), fixtures, samples, n=2, caller=jc, cpu_spare_port=True)
    total = sum(v["calls"] for v in r4["cost"].values())
    assert jc.replayed == 40 and len(calls) - before == total - 40
    r5 = ad.run_prong_c(specs(), fixtures, samples, n=2, caller=make_caller(), cpu_spare_port=True)
    assert r4["matrix"] == r5["matrix"] and r4["selector"] == r5["selector"] and r4["ablation"] == r5["ablation"]
print("OK prompt_writer_adapter tests")
