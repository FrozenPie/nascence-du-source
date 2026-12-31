"""Tests for scripts/test_precheck.py (J-6483). Plain stdlib, temp paths only, no model calls.

    python scripts/_test_J_precheck.py        exit 0 = all pass
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_precheck as tp  # noqa: E402

SCRIPT = os.path.join(HERE, "test_precheck.py")
MARKER = "ROWTEXT_MUST_NOT_PRINT"


def good_cases(n_per_arm=40, yes_every=2):
    """Two arms, a score that varies, labels half yes and half no."""
    rows = []
    for arm in ("a", "b"):
        for i in range(n_per_arm):
            rows.append({"id": "%s%d" % (arm, i), "arm": arm, "score": i % 5,
                         "gold": "yes" if i % yes_every == 0 else "no", "text": MARKER})
    return rows


def write_jsonl(path, rows, extra_lines=()):
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
        for line in extra_lines:
            fh.write(line + "\n")


def run_cli(*args):
    proc = subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True, encoding="utf-8")
    return proc.returncode, proc.stdout, proc.stderr


def raises(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


# ---------------------------------------------------------------- tests

def t_all_pass():
    r = tp.precheck(good_cases(), arm_field="arm", label_field="gold", pass_bar=0.7)
    assert r["ok"] and r["failed"] == [], r
    assert r["asked"] == ["chances", "varies", "constant"], r["asked"]
    assert r["checks"]["chances"]["n_per_arm"] == {"a": 40, "b": 40}
    assert r["checks"]["constant"]["baselines"] == {"always_yes": 0.5, "always_no": 0.5, "always_modal": 0.5}


def t_too_few_chances():
    rows = [r for r in good_cases() if not (r["arm"] == "b" and int(r["id"][1:]) >= 10)]
    r = tp.precheck(rows, arm_field="arm")
    c = r["checks"]["chances"]
    assert not r["ok"] and c["status"] == "FAIL" and c["arms_below_min"] == ["b"] and c["smallest_arm_n"] == 10, c
    assert tp.precheck(rows, arm_field="arm", min_n=10)["ok"]
    assert tp.precheck(good_cases(), min_n=80)["checks"]["chances"]["n_per_arm"] == {"all": 80}


def t_real_chances_only():
    rows = good_cases()
    for i, r in enumerate(rows):
        r["fired"] = (i % 4 == 0)          # 10 real chances per arm
    r = tp.precheck(rows, arm_field="arm", chance_field="fired")
    assert r["n_real_chances"] == 20 and r["n_not_a_real_chance"] == 60, r
    assert r["checks"]["chances"]["status"] == "FAIL"
    rows = good_cases()
    for r_ in rows[:60]:
        del r_["score"]                     # a row with no score is not a chance
    r = tp.precheck(rows, arm_field="arm")
    assert r["n_without_score"] == 60 and r["checks"]["chances"]["n_per_arm"] == {"b": 20}, r


def t_missing_arm():
    rows = [r for r in good_cases() if r["arm"] == "a"]
    assert tp.precheck(rows, arm_field="arm")["ok"]
    r = tp.precheck(rows, arm_field="arm", arms=["a", "b"])
    assert r["checks"]["chances"]["arms_below_min"] == ["b"] and not r["ok"], r


def t_measure_constant():
    rows = good_cases()
    for r in rows:
        r["score"] = 1
    c = tp.precheck(rows, arm_field="arm")["checks"]["varies"]
    assert c["status"] == "FAIL" and c["modal_share"] == 1.0 and c["distinct_values"] == 1, c
    empty = tp.precheck([])
    assert empty["checks"]["varies"]["status"] == "FAIL" and empty["checks"]["chances"]["status"] == "FAIL"


def t_modal_share_limit():
    rows = good_cases(n_per_arm=50)
    for i, r in enumerate(rows):
        r["score"] = 0 if i % 20 else 1     # 95% zeros
    c = tp.precheck(rows)["checks"]["varies"]
    assert c["status"] == "PASS" and c["modal_share"] == 0.95, c
    c = tp.precheck(rows, max_modal_share=0.9)["checks"]["varies"]
    assert c["status"] == "FAIL", c
    assert tp.precheck(rows, arm_field="arm")["checks"]["varies"]["modal_share_per_arm"] == {"a": 0.94, "b": 0.96}


def t_constant_answer_passes():
    rows = good_cases(n_per_arm=50, yes_every=1)
    for i, r in enumerate(rows):
        r["gold"] = "no" if i % 5 == 0 else "yes"      # 80% yes
    c = tp.precheck(rows, label_field="gold", pass_bar=0.75)["checks"]["constant"]
    assert c["status"] == "FAIL" and c["baselines_that_pass"] == ["always_modal", "always_yes"], c
    assert c["baselines"]["always_yes"] == 0.8 and c["baselines"]["always_no"] == 0.2 and c["yes_share"] == 0.8
    assert tp.precheck(rows, label_field="gold", pass_bar=0.85)["checks"]["constant"]["status"] == "PASS"
    # recall: always-yes scores 1.0 whatever the labels are
    c = tp.precheck(rows, label_field="gold", pass_bar=0.9, metric="recall")["checks"]["constant"]
    assert c["status"] == "FAIL" and c["baselines"]["always_yes"] == 1.0 and c["baselines"]["always_no"] == 0.0, c
    # balanced accuracy: every constant scores 0.5
    c = tp.precheck(rows, label_field="gold", pass_bar=0.7, metric="balanced_accuracy")["checks"]["constant"]
    assert c["status"] == "PASS" and c["best_constant"] == 0.5, c
    # f1 of always-yes at 80% yes = 2*0.8/1.8
    c = tp.precheck(rows, label_field="gold", pass_bar=0.95, metric="f1")["checks"]["constant"]
    assert c["baselines"]["always_yes"] == 0.8889 and c["status"] == "PASS", c
    # precision of always-yes = the yes share
    c = tp.precheck(rows, label_field="gold", pass_bar=0.8, metric="precision")["checks"]["constant"]
    assert c["baselines"]["always_yes"] == 0.8 and c["status"] == "FAIL", c


def t_label_forms():
    rows = good_cases()
    for i, r in enumerate(rows):
        r["gold"] = bool(i % 4)                         # 75% True
    c = tp.precheck(rows, label_field="gold", pass_bar=0.9)["checks"]["constant"]
    assert c["binary_labels"] and c["baselines"]["always_yes"] == 0.75, c
    for i, r in enumerate(rows):
        r["gold"] = ("red", "red", "red", "blue", "green")[i % 5]      # 60% red
    c = tp.precheck(rows, label_field="gold", pass_bar=0.5)["checks"]["constant"]
    assert not c["binary_labels"] and c["baselines"] == {"always_modal": 0.6} and c["status"] == "FAIL", c
    assert raises(lambda: tp.precheck(rows, label_field="gold", pass_bar=0.5, metric="recall"))
    c = tp.precheck(rows, label_field="gold", pass_bar=0.5, metric="recall", positive="red")["checks"]["constant"]
    assert c["binary_labels"] and c["yes_share"] == 0.6 and c["baselines"]["always_yes"] == 1.0, c
    for r in rows:
        del r["gold"]
    c = tp.precheck(rows, label_field="gold", pass_bar=0.5)["checks"]["constant"]
    assert c["status"] == "FAIL" and c["n"] == 0, c


def t_bad_requests():
    assert raises(lambda: tp.precheck(good_cases(), pass_bar=0.7))
    assert raises(lambda: tp.precheck(good_cases(), label_field="gold", pass_bar=0.7, metric="auc"))
    assert raises(lambda: tp.precheck(good_cases(), skip=["everything"]))


def t_skip_and_not_asked():
    rows = good_cases()
    for r in rows:
        r["score"] = 1
    r = tp.precheck(rows, skip=["varies"])
    assert r["ok"] and r["asked"] == ["chances"], r
    assert "constant" not in tp.precheck(good_cases())["checks"]


def _noise_runs():
    a = [{"id": i, "score": 1 if i < 50 else 0} for i in range(100)]
    b = [dict(r) for r in a]
    for i in range(10):
        b[i]["score"] = 0
    for i in range(50, 54):
        b[i]["score"] = 1
    return a, b


def t_noise():
    a, b = _noise_runs()
    c = tp.precheck(a, noise_runs=(a, b), id_field="id")["checks"]["noise"]
    # diffs: -1 x10, +1 x4, 0 x86 -> mean -0.06, sd 0.371184, 1.96*se 0.072752
    assert c["status"] == "INFO" and c["n_paired"] == 100 and c["changed_share"] == 0.14, c
    assert abs(c["run_gap"] - 0.06) < 1e-9 and abs(c["margin"] - 0.072752) < 1e-5, c
    assert tp.precheck(a, noise_runs=(a, b), id_field="id")["ok"]            # INFO fails nothing
    r = tp.precheck(a, noise_runs=(a, b), id_field="id", effect=0.05)
    assert not r["ok"] and r["failed"] == ["noise"], r
    assert tp.precheck(a, noise_runs=(a, b), id_field="id", effect=-0.2)["checks"]["noise"]["status"] == "PASS"
    same = tp.precheck(a, noise_runs=(a, a), id_field="id", effect=0.01)["checks"]["noise"]
    assert same["margin"] == 0.0 and same["status"] == "PASS", same
    un = tp.precheck(a, noise_runs=(a, b))["checks"]["noise"]
    assert not un["paired"] and un["margin"] > un["run_gap"] > 0, un       # unpaired sampling term is wider
    few = tp.precheck(a, noise_runs=(a[:1], b[:1]), id_field="id")["checks"]["noise"]
    assert few["status"] == "FAIL" and few["margin"] is None, few
    words = [{"id": 1, "score": "purple"}, {"id": 2, "score": "green"}]
    assert raises(lambda: tp.precheck(a, noise_runs=(words, words), id_field="id"))


def t_jsonl_loading(tmp):
    path = os.path.join(tmp, "cases.jsonl")
    rows = [{"id": i, "meta": {"arm": "x"}, "out": {"score": i % 3}} for i in range(35)]
    write_jsonl(path, rows, extra_lines=["", "{not json", "[1, 2]"])
    loaded, bad = tp.load_jsonl(path)
    assert len(loaded) == 35 and bad == 2, (len(loaded), bad)
    r = tp.precheck_jsonl(path, score_field="out.score", arm_field="meta.arm")
    assert r["ok"] and r["n_bad_lines"] == 2 and r["checks"]["chances"]["n_per_arm"] == {"x": 35}, r


def t_cli(tmp):
    good = os.path.join(tmp, "good.jsonl")
    write_jsonl(good, good_cases())
    before = sorted(os.listdir(tmp))
    code, out, err = run_cli(good, "--arm-field", "arm", "--label-field", "gold", "--pass-bar", "0.7")
    assert code == 0, (code, out, err)
    assert "TEST PRE-CHECK  PASS" in out and MARKER not in out and len(out.splitlines()) <= 12, out
    assert sorted(os.listdir(tmp)) == before, "a run without --out must write nothing"

    code, out, _ = run_cli(good, "--arm-field", "arm", "--label-field", "gold", "--pass-bar", "0.5")
    assert code == 1 and "failed: constant" in out and MARKER not in out, (code, out)
    code, out, _ = run_cli(good, "--arm-field", "arm", "--min-n", "41")
    assert code == 1 and "failed: chances" in out, (code, out)

    code, out, err = run_cli(good, "--pass-bar", "0.7")                      # bar with no labels
    assert code == 2 and "cannot run" in err, (code, err)
    code, _, err = run_cli(os.path.join(tmp, "absent.jsonl"))
    assert code == 2 and "cannot run" in err, (code, err)
    code, _, _ = run_cli(good, "--noise-a", good)                            # half a noise pair
    assert code == 2, code

    a, b = _noise_runs()
    pa, pb = os.path.join(tmp, "run_a.jsonl"), os.path.join(tmp, "run_b.jsonl")
    write_jsonl(pa, a)
    write_jsonl(pb, b)
    out_path = os.path.join(tmp, "result.json")
    before = set(os.listdir(tmp))
    code, out, _ = run_cli(pa, "--noise-a", pa, "--noise-b", pb, "--id-field", "id", "--effect", "0.05",
                           "--json", "--out", out_path)
    assert code == 1, code
    printed = json.loads(out)
    assert printed["failed"] == ["noise"] and abs(printed["checks"]["noise"]["margin"] - 0.072752) < 1e-5
    assert set(os.listdir(tmp)) - before == {"result.json"}, "only the --out path may be written"
    with open(out_path, encoding="utf-8") as fh:
        assert json.load(fh)["failed"] == ["noise"]
    assert MARKER not in out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    plain = [t_all_pass, t_too_few_chances, t_real_chances_only, t_missing_arm, t_measure_constant,
             t_modal_share_limit, t_constant_answer_passes, t_label_forms, t_bad_requests,
             t_skip_and_not_asked, t_noise]
    with_tmp = [t_jsonl_loading, t_cli]
    failed = 0
    with tempfile.TemporaryDirectory(prefix="J-6483_precheck_") as tmp:
        for fn in plain + with_tmp:
            try:
                fn(tmp) if fn in with_tmp else fn()
                print("ok    %s" % fn.__name__)
            except Exception as exc:  # report every test, not only the first failure
                failed += 1
                print("FAIL  %s: %s: %s" % (fn.__name__, type(exc).__name__, str(exc)[:400]))
    total = len(plain) + len(with_tmp)
    print("%d/%d tests passed" % (total - failed, total))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
