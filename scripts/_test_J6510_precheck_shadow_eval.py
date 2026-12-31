"""Tests for the test pre-check wiring in scripts/shadow_eval.py (J-6510).
Temp paths only, no model calls, never reads the live shadow log.

    python scripts/_test_J6510_precheck_shadow_eval.py        exit 0 = all pass

J-6521: shadow_eval now loads UDMS's eval_harness by file path, so it runs from any directory and in a
process that has Nascence's own `core` imported. This file imports `core` first to hold that in place.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import core  # noqa: E402   (J-6521: Nascence's own core, imported BEFORE shadow_eval on purpose)
sys.path.insert(0, HERE)
import shadow_eval as se  # noqa: E402
import test_precheck as tp  # noqa: E402

MODES = ("task", "reflective", "relational")


def _in_tree(mod):
    return os.path.normcase(os.path.abspath(mod.__file__)).startswith(os.path.normcase(HERE))


def write(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return Path(path)


def edge_rows(n, stuck_mode=None, never=False):
    """n m2_edge_aware rows. Each mode surfaces something new on a different stride, unless stuck."""
    rows = []
    for i in range(n):
        ea = {}
        for k, m in enumerate(MODES):
            new = 1 if i % (3 + k) == 0 else 0
            if never or m == stuck_mode:
                new = 0
            ea[m] = {"new_vs_greedy": new}
        rows.append({"ts": i, "m2_edge_aware": ea})
    return rows


def usage_rows(n, all_low=False):
    rows = []
    for i in range(n):
        by_mode = {}
        for k, m in enumerate(MODES):
            cos = 0.2 + 0.001 * i if all_low else (0.2 + 0.05 * ((i + k) % 9))
            by_mode[m] = [{"id": "f%d" % i, "cos_sim": round(cos, 4)}]
        rows.append({"kind": "m2_usage", "parent_ts": i, "usage_by_mode": by_mode})
    return rows


def printed(fn, v):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fn(v)
    return buf.getvalue()


def test_modules_come_from_this_tree():
    assert _in_tree(se) and _in_tree(tp), (se.__file__, tp.__file__)


def test_edge_read_enough_rows_is_readable(tmp):
    v = se.m2_verdict(write(os.path.join(tmp, "ok.jsonl"), edge_rows(240)))
    assert v["window_sufficient"] is True
    assert v["precheck"]["ok"] is True and v["readable"] is True
    assert v["precheck"]["checks"]["chances"]["min_n"] == se.MIN_ROWS_FOR_VERDICT
    assert v["precheck"]["checks"]["chances"]["n_per_arm"] == {m: 240 for m in MODES}
    out = printed(se._print_report, v)
    assert "TEST PRE-CHECK  PASS" in out and "NOT READABLE" not in out


def test_edge_read_too_few_rows_is_not_readable(tmp):
    v = se.m2_verdict(write(os.path.join(tmp, "few.jsonl"), edge_rows(50)))
    assert v["window_sufficient"] is False
    assert v["readable"] is False and v["precheck"]["failed"] == ["chances"]
    out = printed(se._print_report, v)
    assert "TEST PRE-CHECK  FAIL" in out and "VERDICT NOT READABLE" in out


def test_edge_read_field_that_never_moves_is_not_readable(tmp):
    v = se.m2_verdict(write(os.path.join(tmp, "flat.jsonl"), edge_rows(240, never=True)))
    assert v["window_sufficient"] is True          # the old row gate alone would have let this through
    assert v["readable"] is False and "varies" in v["precheck"]["failed"]
    assert "VERDICT NOT READABLE" in printed(se._print_report, v)


def test_edge_read_one_stuck_mode_is_caught(tmp):
    v = se.m2_verdict(write(os.path.join(tmp, "stuck.jsonl"), edge_rows(240, stuck_mode="relational")))
    assert v["precheck"]["ok"] is True             # pooled, the measure still varies
    assert v["precheck_stuck_arms"] == ["relational"] and v["readable"] is False
    out = printed(se._print_report, v)
    assert "never moved: relational" in out and "VERDICT NOT READABLE" in out


def test_precheck_changes_no_measured_number(tmp):
    """Additive only: everything the read computed before the wiring is the same with a failed pre-check."""
    path = write(os.path.join(tmp, "same.jsonl"), edge_rows(50) + usage_rows(20))
    v = se.m2_verdict(path)
    hits = {m: sum(1 for i in range(50) if i % (3 + k) == 0) for k, m in enumerate(MODES)}
    for m in MODES:
        assert v["per_mode_hit_rate"][m]["n"] == 50 and v["per_mode_hit_rate"][m]["hits"] == hits[m]
    assert v["n_rows"] == 50 and v["min_rows_for_verdict"] == 200
    u = se.prong2_usage_verdict(path)
    assert u["n_usage_rows"] == 20 and u["window_sufficient"] is False
    assert all(u["per_mode_usage"][m]["n_scored_fragments"] == 20 for m in MODES)
    assert u["per_mode_usage"]["task"]["rate_ge_0.5"]["n"] == 20


def test_usage_read_readable_and_constant_check_declared_not_asked(tmp):
    u = se.prong2_usage_verdict(write(os.path.join(tmp, "use.jsonl"), usage_rows(120)))
    assert u["readable"] is True and u["precheck"]["ok"] is True and u["precheck_used"]["ok"] is True
    assert "constant" not in u["precheck"]["asked"] and u["precheck_constant"].startswith("not asked")
    out = printed(se._print_usage_report, u)
    assert "TEST PRE-CHECK  PASS" in out and "constant-answer check: not asked" in out
    assert "NOT READABLE" not in out


def test_usage_read_too_few_fragments_is_not_readable(tmp):
    u = se.prong2_usage_verdict(write(os.path.join(tmp, "usefew.jsonl"), usage_rows(20)))
    assert u["readable"] is False and u["precheck"]["failed"] == ["chances"]
    assert "VERDICT NOT READABLE" in printed(se._print_usage_report, u)


def test_usage_read_used_flag_that_never_moves_is_not_readable(tmp):
    u = se.prong2_usage_verdict(write(os.path.join(tmp, "uselow.jsonl"), usage_rows(120, all_low=True)))
    assert u["precheck"]["ok"] is True             # cos_sim itself varies and there are enough fragments
    assert u["precheck_used"]["ok"] is False and u["readable"] is False
    assert "VERDICT NOT READABLE" in printed(se._print_usage_report, u)


def test_missing_log_is_not_readable(tmp):
    v = se.m2_verdict(Path(os.path.join(tmp, "absent.jsonl")))
    assert v["n_rows"] == 0 and v["readable"] is False
    assert set(v["precheck"]["checks"]["chances"]["arms_below_min"]) == set(MODES)


def test_loads_beside_nascence_core_and_leaves_sys_path_alone():
    """J-6521 (2): Nascence's core is already imported here, and shadow_eval still got eval_harness."""
    core_path = os.path.normcase(os.path.abspath(core.__file__))
    assert core_path.startswith(os.path.normcase(ROOT)), core.__file__
    assert sys.modules["core"] is core and "core.udms" not in sys.modules
    assert se._eh.__name__ == "udms_eval_harness"
    assert os.path.normcase(os.path.abspath(se._eh.__file__)) == os.path.normcase(str(se.UDMS_EVAL_HARNESS))
    assert not any(os.path.normcase(p).rstrip("\\/") == os.path.normcase(r"C:\UDMS") for p in sys.path), sys.path
    lo, hi = se._eh.wilson_ci(5, 50)
    assert 0 < lo < 0.1 < hi < 1
    assert se._load_eval_harness() is se._eh                          # loaded once
    from core import task_constraints  # noqa: F401   Nascence core still imports after shadow_eval


def test_missing_udms_is_a_plain_import_error(tmp):
    saved = sys.modules.pop("udms_eval_harness")
    try:
        try:
            se._load_eval_harness(Path(os.path.join(tmp, "no_udms", "eval_harness.py")))
        except ImportError as exc:
            assert "UDMS_ROOT" in str(exc)
        else:
            raise AssertionError("a missing eval_harness.py did not raise")
    finally:
        sys.modules["udms_eval_harness"] = saved


def test_runs_from_another_directory(tmp):
    """J-6521 (2): the failing case of F-7747 was a run with the repo root as the working directory."""
    import subprocess
    code = ("import sys; sys.path.insert(0, %r); import core; sys.path.insert(0, %r); "
            "import shadow_eval as se; print(se._eh.__name__, 'core.udms' in sys.modules)" % (ROOT, HERE))
    for cwd in (ROOT, tmp):
        done = subprocess.run([sys.executable, "-c", code], cwd=cwd, capture_output=True, text=True, timeout=120)
        assert done.returncode == 0 and done.stdout.split() == ["udms_eval_harness", "False"], (cwd, done.stderr[-400:])


def test_interval_wording_has_three_cases():
    """J-6521 (1): an interval wholly below zero is 'behind', not 'includes zero' (live read: -3.6pp [-4.7, -2.5])."""
    below = se.diff_sentence({"diff_pct_points": -3.6, "ci_low": -4.7, "ci_high": -2.5})
    above = se.diff_sentence({"diff_pct_points": 3.6, "ci_low": 2.5, "ci_high": 4.7})
    across = se.diff_sentence({"diff_pct_points": -1.2, "ci_low": -3.8, "ci_high": 1.4})
    assert "excludes zero" in below and "behind task" in below and "includes zero" not in below
    assert "excludes zero" in above and "ahead of task" in above
    assert "includes zero" in across and "cannot yet distinguish" in across
    for edge in ({"ci_low": -2.0, "ci_high": 0.0}, {"ci_low": 0.0, "ci_high": 2.0}):
        assert "includes zero" in se.diff_sentence(edge)              # an end AT zero does not exclude it


def test_report_prints_behind_when_relational_trails(tmp):
    """End to end on a temp log: task surfaces something new on 1 row in 3, relational on 1 row in 30."""
    rows = []
    for i in range(300):
        rows.append({"ts": i, "m2_edge_aware": {"task": {"new_vs_greedy": 1 if i % 3 == 0 else 0},
                                               "reflective": {"new_vs_greedy": 1 if i % 4 == 0 else 0},
                                               "relational": {"new_vs_greedy": 1 if i % 30 == 0 else 0}}})
    v = se.m2_verdict(write(os.path.join(tmp, "behind.jsonl"), rows))
    d = v["relational_vs_task_diff_pp"]
    assert d["ci_high"] < 0 and d["diff_pct_points"] < 0, d
    out = printed(se._print_report, v)
    assert "relational is REAL-y behind task" in out and "CI includes zero" not in out
    flipped = [{"ts": r["ts"], "m2_edge_aware": {"task": r["m2_edge_aware"]["relational"],
                                                 "reflective": r["m2_edge_aware"]["reflective"],
                                                 "relational": r["m2_edge_aware"]["task"]}} for r in rows]
    out2 = printed(se._print_report, se.m2_verdict(write(os.path.join(tmp, "ahead.jsonl"), flipped)))
    assert "relational is REAL-y ahead of task" in out2
    same = [{"ts": r["ts"], "m2_edge_aware": dict(r["m2_edge_aware"], relational=r["m2_edge_aware"]["task"])}
            for r in rows]
    out3 = printed(se._print_report, se.m2_verdict(write(os.path.join(tmp, "same.jsonl"), same)))
    assert "CI includes zero: cannot yet distinguish" in out3


def main():
    plain = [test_modules_come_from_this_tree, test_loads_beside_nascence_core_and_leaves_sys_path_alone,
             test_interval_wording_has_three_cases]
    with_tmp = [test_edge_read_enough_rows_is_readable, test_edge_read_too_few_rows_is_not_readable,
                test_edge_read_field_that_never_moves_is_not_readable, test_edge_read_one_stuck_mode_is_caught,
                test_precheck_changes_no_measured_number,
                test_usage_read_readable_and_constant_check_declared_not_asked,
                test_usage_read_too_few_fragments_is_not_readable,
                test_usage_read_used_flag_that_never_moves_is_not_readable, test_missing_log_is_not_readable,
                test_missing_udms_is_a_plain_import_error, test_runs_from_another_directory,
                test_report_prints_behind_when_relational_trails]
    failed = 0
    with tempfile.TemporaryDirectory(prefix="J-6510_shadow_") as tmp:
        for fn in plain + with_tmp:
            try:
                fn(tmp) if fn in with_tmp else fn()
                print("ok    %s" % fn.__name__)
            except Exception as exc:
                failed += 1
                print("FAIL  %s: %s: %s" % (fn.__name__, type(exc).__name__, str(exc)[:400]))
    total = len(plain) + len(with_tmp)
    print("%d/%d tests passed" % (total - failed, total))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
