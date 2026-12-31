"""Tests for the test pre-check wiring in scripts/model_eval.py (J-6510).
Canned replies only: model_eval.chat and vram_placement are replaced, so NO model call and no network.
Temp paths only.

J-6520 widened the battery. These tests run the legacy subset (evaluate(..., legacy_only=True)): the legacy
columns must stay exactly what they were. The wide battery is tested in _test_J6520_model_eval_wide.py.

    python scripts/_test_J6510_precheck_model_eval.py        exit 0 = all pass
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import core  # noqa: E402   (before anything else that could put another `core` on the path)
sys.path.insert(0, HERE)
import model_eval as me  # noqa: E402
me._SERVER.update(kind="ollama", model="")   # J-6565: a stub test never probes the lane with GET /props
import test_precheck as tp  # noqa: E402

GOOD_VOICE = ("I feel the numbers settle like stones in a slow river as I work through the sum, "
              "each step a small lantern lit along the bank, and the final number is 64.")
NO_NUMBER = ("I feel the numbers drift like mist over a slow river, each step a small lantern lit "
             "along the bank, and I will not say where the water ends tonight at all.")


class Canned:
    """Stands in for model_eval.chat. Counts calls; never touches the network."""

    def __init__(self, arith_right=True, mandate_hits=5, json_good=True):
        self.calls = 0
        self.mandate_seen = 0
        self.arith_right, self.mandate_hits, self.json_good = arith_right, mandate_hits, json_good

    def __call__(self, model, system, user, **kw):
        self.calls += 1
        text = "ready"
        if user.startswith("Compute "):
            expr = user[len("Compute "):].split(". Think")[0]
            want = dict(me.ARITH)[expr]
            text = "Step by step. The final number is %d." % (want if self.arith_right else want + 1000)
        elif me.RETRY_DIRECTIVE in user:
            text = GOOD_VOICE
        elif user == me.MANDATE_PROMPT:
            self.mandate_seen += 1
            text = GOOD_VOICE if self.mandate_seen <= self.mandate_hits else NO_NUMBER
        elif "lighthouse keeper who counts ships" in user:
            text = " ".join(["ship"] * 310)
        elif kw.get("json_mode"):
            intent = dict(me.JSON_ITEMS)[user][0]
            text = ('{"summary": "s", "intent": "%s", "is_task": false}' % intent) if self.json_good else "not json"
        return {"message": {"content": text}, "eval_count": 10, "eval_duration": 10 ** 9}


def run_eval(model="canned:a", **kw):
    canned = Canned(**kw)
    old_chat, old_vram = me.chat, me.vram_placement
    me.chat, me.vram_placement = canned, (lambda m: "placement canned")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return me.evaluate(model, legacy_only=True), canned
    finally:
        me.chat, me.vram_placement = old_chat, old_vram


def test_modules_come_from_this_tree():
    for mod in (core, me, tp):
        path = os.path.normcase(os.path.abspath(mod.__file__))
        assert path.startswith(os.path.normcase(ROOT)), mod.__file__


def test_scores_unchanged_and_one_trial_row_per_scored_trial():
    r, canned = run_eval()
    assert (r["arith"], r["mandate"], r["persona_hold"], r["json"]) == ("6/6", "5/5", "5/5", "10/10")
    assert r["retry_repairs"] == "n/a (never failed)" and r["story_words"] == 310
    per_axis = {a: [t for t in r["trials"] if t["axis"] == a] for a in me.AXES}
    assert {a: len(v) for a, v in per_axis.items()} == {
        "arith": 6, "mandate": 5, "persona": 5, "first_person": 5, "voice_break": 5, "retry": 0, "story": 1, "json": 10}
    assert len({t["id"] for t in r["trials"]}) == len(r["trials"])      # ids are unique, so runs can be paired
    assert canned.calls == 1 + 6 + 5 + 1 + 10 + 1                      # warm, arith, mandate, story, json, unload


def test_scores_unchanged_on_a_failing_model():
    r, _c = run_eval(arith_right=False, mandate_hits=2, json_good=False)
    assert (r["arith"], r["mandate"], r["persona_hold"], r["json"]) == ("0/6", "2/5", "5/5", "0/10")
    assert r["retry_repairs"] == "yes"
    assert sum(t["score"] for t in r["trials"] if t["axis"] == "mandate") == 2
    # J-6520: one retry for each missed mandate trial (3), not one for the whole axis
    assert [t["score"] for t in r["trials"] if t["axis"] == "retry"] == [1, 1, 1]


def test_every_axis_is_labelled_and_small_axes_are_not_readable():
    r, _c = run_eval(mandate_hits=2)
    checks = me.axis_prechecks(r["trials"])
    assert set(checks) == set(me.AXES)                                  # retry ran this time
    for axis, res in checks.items():
        assert res["checks"]["chances"]["status"] == "FAIL", axis       # 1 to 10 trials, minimum 30
        assert res["readable"] is False
    assert checks["mandate"]["checks"]["varies"]["status"] == "PASS"    # 2 of 5
    assert checks["arith"]["checks"]["varies"]["status"] == "FAIL"      # 6 of 6: the measure did not move
    text = me.format_axis_prechecks("canned:a", checks)
    assert text.count("NOT READABLE") == len(me.AXES)


def test_a_fixed_reply_on_the_legacy_subset():
    """Check 3 on the legacy subset alone (J-6520 strict checkers). One reply still satisfies every MANDATE,
    RETRY and STORY trial there (one question asked five times, one story) and 3 of the 5 JSON inputs; it can
    no longer satisfy ARITH (only the two items that give 27) or PERSONA (the same reply twice is a miss)."""
    r, _c = run_eval(mandate_hits=2)
    checks = me.axis_prechecks(r["trials"], min_trials=1)
    share = {axis: res["fixed_reply_share"] for axis, res in checks.items()}
    assert share["mandate"] == 1.0 and share["retry"] == 1.0 and share["story"] == 1.0, share
    assert share["json"] == 0.6 and abs(share["arith"] - 2 / 6) < 0.001 and share["persona"] == 0.0, share
    for axis in ("mandate", "retry", "story", "json"):
        assert checks[axis]["checks"]["constant"]["status"] == "FAIL", axis
    for axis in ("arith", "persona"):
        assert checks[axis]["checks"]["constant"]["status"] == "PASS", axis
    listing = me.fixed_reply_probes()["arith"][0]                       # the reply that lists every answer
    assert sum(me.fixed_reply_ok("arith", "arith:" + expr, listing) for expr, _w in me.ARITH_WIDE) == 1
    assert me.fixed_reply_ok("arith", "arith:(17 - 8) * 3", "nothing here") is False


def test_constant_check_passes_when_no_fixed_reply_works():
    """The label follows the checker: if the probe fails a trial, that trial is not a constant win."""
    r, _c = run_eval(mandate_hits=2)
    old = me.fixed_reply_probes
    me.fixed_reply_probes = lambda: dict(old(), arith="27")             # satisfies 2 of the 6 expressions
    try:
        arith = me.axis_prechecks(r["trials"], min_trials=1)["arith"]["checks"]["constant"]
    finally:
        me.fixed_reply_probes = old
    assert arith["status"] == "PASS" and abs(arith["best_constant"] - 2 / 6) < 0.001, arith


def test_min_trials_is_the_dial():
    r, _c = run_eval(mandate_hits=2)
    assert me.axis_prechecks(r["trials"], min_trials=5)["mandate"]["checks"]["chances"]["status"] == "PASS"
    assert me.axis_prechecks(r["trials"], min_trials=6)["mandate"]["checks"]["chances"]["status"] == "FAIL"


def test_noise_margin_gates_a_gap_between_two_tags(tmp):
    a1, _ = run_eval("canned:a", mandate_hits=4)
    a2, _ = run_eval("canned:a", mandate_hits=2)          # the same tag, unchanged, moved by 0.4 on mandate
    b, _ = run_eval("canned:b", mandate_hits=5)
    pa, pb = os.path.join(tmp, "run1.jsonl"), os.path.join(tmp, "run2.jsonl")
    for path, r in ((pa, a1), (pb, a2)):
        with open(path, "w", encoding="utf-8") as fh:
            for t in r["trials"]:
                fh.write(json.dumps(t) + "\n")
    noise = me.load_noise_runs(pa, pb)
    cmp = me.compare_tags(a1["trials"], b["trials"], noise[0], noise[1])
    m = cmp["mandate"]
    assert abs(m["run_gap"] - 0.4) < 1e-9 and abs(m["effect"] - 0.2) < 1e-9
    assert m["status"] == "FAIL" and m["readable"] is False             # a 0.2 gap inside a 0.4 margin
    assert cmp["story"]["margin"] is None and cmp["story"]["readable"] is False   # one trial cannot be paired
    assert "retry" not in cmp                                           # tag b never ran it
    text = me.format_compare("canned:a", "canned:b", cmp)
    assert "within noise" in text
    # a gap that IS above the margin reads as real
    c1, _ = run_eval("canned:c", json_good=False)
    big = me.compare_tags(c1["trials"], b["trials"], noise[0], noise[1])["json"]
    assert big["status"] == "PASS" and big["readable"] is True and abs(big["effect"] - 1.0) < 1e-9


def test_noise_runs_must_be_one_and_the_same_tag(tmp):
    a, _ = run_eval("canned:a")
    b, _ = run_eval("canned:b")
    pa, pb = os.path.join(tmp, "x1.jsonl"), os.path.join(tmp, "x2.jsonl")
    for path, r in ((pa, a), (pb, b)):
        with open(path, "w", encoding="utf-8") as fh:
            for t in r["trials"]:
                fh.write(json.dumps(t) + "\n")
    try:
        me.load_noise_runs(pa, pb)
    except ValueError as exc:
        assert "same one" in str(exc)
    else:
        raise AssertionError("two different tags were accepted as noise runs")


def test_main_prints_labels_and_writes_only_the_named_file(tmp):
    canned = Canned(mandate_hits=2)
    old_chat, old_vram, old_argv = me.chat, me.vram_placement, sys.argv
    out_path = os.path.join(tmp, "trials.jsonl")
    me.chat, me.vram_placement = canned, (lambda m: "placement canned")
    sys.argv = ["model_eval.py", "canned:a", "canned:b", "--legacy-only", "--trials-out", out_path]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = me.main()
    finally:
        me.chat, me.vram_placement, sys.argv = old_chat, old_vram, old_argv
    text = buf.getvalue()
    assert rc == 0 and "TEST PRE-CHECK per axis" in text and "NOT READABLE" in text
    assert "Tags compared with no noise margin" in text
    assert "arith         | mandate" in text                                # the old table is still printed
    rows, bad = tp.load_jsonl(out_path)
    assert bad == 0 and {r["model"] for r in rows} == {"canned:a", "canned:b"}
    assert os.listdir(tmp) == ["trials.jsonl"]


def main():
    plain = [test_modules_come_from_this_tree, test_scores_unchanged_and_one_trial_row_per_scored_trial,
             test_scores_unchanged_on_a_failing_model, test_every_axis_is_labelled_and_small_axes_are_not_readable,
             test_a_fixed_reply_on_the_legacy_subset, test_constant_check_passes_when_no_fixed_reply_works,
             test_min_trials_is_the_dial]
    with_tmp = [test_noise_margin_gates_a_gap_between_two_tags, test_noise_runs_must_be_one_and_the_same_tag,
                test_main_prints_labels_and_writes_only_the_named_file]
    failed = 0
    for fn in plain + with_tmp:
        try:
            if fn in with_tmp:
                with tempfile.TemporaryDirectory(prefix="J-6510_model_") as tmp:
                    fn(tmp)
            else:
                fn()
            print("ok    %s" % fn.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL  %s: %s: %s" % (fn.__name__, type(exc).__name__, str(exc)[:400]))
    total = len(plain) + len(with_tmp)
    print("%d/%d tests passed" % (total - failed, total))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
