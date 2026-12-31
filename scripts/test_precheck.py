"""
Test pre-check (J-6483): three questions to ask of a set of scored cases BEFORE a test or lab is run or read.

    1. chances   Are there enough real chances?   n per arm >= a stated minimum (default 30).
    2. varies    Does the measure vary?           Not all one value; reports the share of the modal value.
    3. constant  Can a constant answer pass?      Scores always-yes, always-no and always-modal against the
                                                  stated pass bar. FAIL if any of them reaches the bar.
    4. noise     (optional) Run-to-run noise, from two unchanged runs: the margin a real effect must beat.

Each asked check answers PASS or FAIL with its numbers. Checks 1 and 2 are always asked (unless skipped),
check 3 is asked when a pass bar is given, check 4 when two unchanged runs are given. Check 4 is INFO (it
reports the margin and fails nothing) unless a claimed effect is passed in to compare.

Library:
    from test_precheck import precheck, format_summary, load_jsonl
    result = precheck(cases, score_field="score", arm_field="arm", label_field="gold", pass_bar=0.7)
    print(format_summary(result)); result["ok"]

CLI:
    python scripts/test_precheck.py CASES.jsonl --score-field score --arm-field arm \
        --label-field gold --pass-bar 0.7 [--metric accuracy] [--min-n 30]
    exit 0 = every asked check passed, 1 = at least one FAIL, 2 = bad input or usage.

Plain stdlib. No model calls. Reads the files it is given and writes nothing, except the JSON result to
--out when that path is given. Prints a summary, never rows.
How-to: docs/guidelines/test_precheck.md
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter

DEFAULT_MIN_N = 30
METRICS = ("accuracy", "recall", "precision", "f1", "balanced_accuracy")
CHECKS = ("chances", "varies", "constant", "noise")
_YES = {"yes", "y", "true", "t", "1", "pass", "positive", "pos"}
_NO = {"no", "n", "false", "f", "0", "fail", "negative", "neg"}
_MISSING = object()


# ---------------------------------------------------------------- reading

def get_field(row, path):
    """row['a']['b'] for path 'a.b'. Returns _MISSING when any step is absent or the value is None."""
    cur = row
    for key in str(path).split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return _MISSING
    return _MISSING if cur is None else cur


def load_jsonl(path):
    """Returns (rows, n_bad_lines). Blank lines are skipped; lines that are not a JSON object are counted."""
    rows, bad = [], 0
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                bad += 1
                continue
            if isinstance(obj, dict):
                rows.append(obj)
            else:
                bad += 1
    return rows, bad


def _key(value):
    try:
        hash(value)
        return value
    except TypeError:
        return json.dumps(value, sort_keys=True, default=str)


def _as_yes_no(value, positive=None):
    """True / False for a yes / no label, None when it cannot be read as one."""
    if positive is not None:
        return str(value) == str(positive)
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        if value == 1:
            return True
        if value == 0:
            return False
        return None
    text = str(value).strip().lower()
    if text in _YES:
        return True
    if text in _NO:
        return False
    return None


def _as_number(value):
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    yn = _as_yes_no(value)
    if yn is not None:
        return 1.0 if yn else 0.0
    return float(str(value).strip())


def _truthy(value):
    if value is _MISSING:
        return False
    yn = _as_yes_no(value)
    return bool(value) if yn is None else yn


def _real_chances(cases, score_field, chance_field):
    """The cases that count: a score is present and (if a chance field is named) the chance was real."""
    real, no_score, no_chance = [], 0, 0
    for row in cases:
        if chance_field and not _truthy(get_field(row, chance_field)):
            no_chance += 1
            continue
        if get_field(row, score_field) is _MISSING:
            no_score += 1
            continue
        real.append(row)
    return real, no_score, no_chance


# ---------------------------------------------------------------- check 1

def check_chances(real, arm_field=None, min_n=DEFAULT_MIN_N, arms=None):
    counts = Counter()
    for row in real:
        if arm_field:
            arm = get_field(row, arm_field)
            counts[str(arm) if arm is not _MISSING else "(no arm)"] += 1
        else:
            counts["all"] += 1
    for arm in arms or []:
        counts.setdefault(str(arm), 0)
    if not counts:
        counts["all"] = 0
    short = sorted(a for a, n in counts.items() if n < min_n)
    return {
        "status": "FAIL" if short else "PASS",
        "min_n": min_n,
        "n_per_arm": dict(sorted(counts.items())),
        "smallest_arm_n": min(counts.values()),
        "arms_below_min": short,
        "reason": ("arms below the minimum of %d: %s" % (min_n, ", ".join(short))) if short
                  else "every arm has at least %d real chances" % min_n,
    }


# ---------------------------------------------------------------- check 2

def _modal(values):
    counts = Counter(_key(v) for v in values)
    value, n = counts.most_common(1)[0]
    return value, n, len(counts)


def check_varies(real, score_field, arm_field=None, max_modal_share=None):
    values = [get_field(r, score_field) for r in real]
    if not values:
        return {"status": "FAIL", "n": 0, "distinct_values": 0, "modal_share": None,
                "reason": "no scored cases, so nothing can vary"}
    modal_value, modal_n, distinct = _modal(values)
    share = modal_n / len(values)
    per_arm = {}
    if arm_field:
        groups = {}
        for r in real:
            arm = get_field(r, arm_field)
            groups.setdefault(str(arm) if arm is not _MISSING else "(no arm)", []).append(get_field(r, score_field))
        for arm, vals in sorted(groups.items()):
            _v, n, _d = _modal(vals)
            per_arm[arm] = round(n / len(vals), 4)
    if distinct < 2:
        status, reason = "FAIL", "every case has the same value"
    elif max_modal_share is not None and share > max_modal_share:
        status, reason = "FAIL", "modal share %.3f is above the allowed %.3f" % (share, max_modal_share)
    else:
        status, reason = "PASS", "%d distinct values" % distinct
    return {
        "status": status, "n": len(values), "distinct_values": distinct,
        "modal_value": str(modal_value), "modal_share": round(share, 4),
        "max_modal_share": max_modal_share, "modal_share_per_arm": per_arm, "reason": reason,
    }


# ---------------------------------------------------------------- check 3

def _metric(metric, tp, fp, fn, tn):
    n = tp + fp + fn + tn
    recall = tp / (tp + fn) if (tp + fn) else None
    specificity = tn / (tn + fp) if (tn + fp) else None
    precision = tp / (tp + fp) if (tp + fp) else None
    if metric == "accuracy":
        return (tp + tn) / n if n else 0.0
    if metric == "recall":
        return recall or 0.0
    if metric == "precision":
        return precision or 0.0
    if metric == "f1":
        return (2 * tp) / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
    if metric == "balanced_accuracy":
        present = [x for x in (recall, specificity) if x is not None]
        return sum(present) / len(present) if present else 0.0
    raise ValueError("unknown metric %r (choose from %s)" % (metric, ", ".join(METRICS)))


def _score_constant(metric, labels, answer):
    """The metric a judge earns by giving `answer` (True / False) to every case."""
    pos = sum(1 for x in labels if x)
    neg = len(labels) - pos
    if answer:
        return _metric(metric, pos, neg, 0, 0)
    return _metric(metric, 0, 0, pos, neg)


def check_constant(real, label_field, pass_bar, metric="accuracy", positive=None):
    """Can always-yes, always-no or always-the-modal-label reach the pass bar? FAIL if any can."""
    if metric not in METRICS:
        raise ValueError("unknown metric %r (choose from %s)" % (metric, ", ".join(METRICS)))
    raw = [get_field(r, label_field) for r in real]
    raw = [x for x in raw if x is not _MISSING]
    if not raw:
        return {"status": "FAIL", "n": 0, "pass_bar": pass_bar, "metric": metric, "baselines": {},
                "reason": "no case carries the label field %r, so the question cannot be answered" % label_field}
    yes_no = [_as_yes_no(x, positive) for x in raw]
    binary = all(x is not None for x in yes_no)
    modal_value, modal_n, distinct = _modal(raw)
    baselines = {}
    if binary:
        baselines["always_yes"] = _score_constant(metric, yes_no, True)
        baselines["always_no"] = _score_constant(metric, yes_no, False)
        modal_answer = sum(1 for x in yes_no if x) * 2 >= len(yes_no)
        baselines["always_modal"] = _score_constant(metric, yes_no, modal_answer)
        yes_share = round(sum(1 for x in yes_no if x) / len(yes_no), 4)
    else:
        if metric != "accuracy":
            raise ValueError("labels in %r are not yes/no, so only --metric accuracy can be scored "
                             "(or name the positive label with --positive)" % label_field)
        baselines["always_modal"] = modal_n / len(raw)
        yes_share = None
    baselines = {k: round(v, 4) for k, v in baselines.items()}
    passing = sorted(k for k, v in baselines.items() if v >= pass_bar)
    return {
        "status": "FAIL" if passing else "PASS",
        "n": len(raw), "metric": metric, "pass_bar": pass_bar, "binary_labels": binary,
        "yes_share": yes_share, "modal_label": str(modal_value), "modal_label_share": round(modal_n / len(raw), 4),
        "distinct_labels": distinct, "baselines": baselines, "baselines_that_pass": passing,
        "best_constant": max(baselines.values()),
        "reason": ("a constant answer reaches the bar of %s: %s" % (pass_bar, ", ".join(passing))) if passing
                  else "no constant answer reaches the bar of %s (best %.4f)" % (pass_bar, max(baselines.values())),
    }


# ---------------------------------------------------------------- check 4

def check_noise(run_a, run_b, score_field, id_field=None, effect=None):
    """Two runs of the SAME unchanged thing. The margin is the larger of the gap actually seen between
    the two run means and the gap sampling alone would give (1.96 standard errors). Two runs is a thin
    estimate: read the margin as a floor, not a measurement of the noise."""
    def numbers(rows):
        out = {}
        for i, r in enumerate(rows):
            v = get_field(r, score_field)
            if v is _MISSING:
                continue
            rid = get_field(r, id_field) if id_field else i
            if rid is _MISSING:
                continue
            out[_key(rid)] = _as_number(v)
        return out

    a, b = numbers(run_a), numbers(run_b)
    paired = bool(id_field)
    res = {"paired": paired, "n_a": len(a), "n_b": len(b)}
    if paired:
        common = [k for k in a if k in b]
        res["n_paired"] = len(common)
        if len(common) < 2:
            res.update(status="FAIL", margin=None,
                       reason="fewer than 2 cases share an id across the two runs")
            return res
        diffs = [b[k] - a[k] for k in common]
        mean_a = statistics.fmean(a[k] for k in common)
        mean_b = statistics.fmean(b[k] for k in common)
        sampling = 1.96 * statistics.stdev(diffs) / math.sqrt(len(diffs))
        res["changed_share"] = round(sum(1 for d in diffs if d != 0) / len(diffs), 4)
        res["mean_abs_case_diff"] = round(statistics.fmean(abs(d) for d in diffs), 6)
    else:
        if len(a) < 2 or len(b) < 2:
            res.update(status="FAIL", margin=None, reason="each run needs at least 2 scored cases")
            return res
        va, vb = list(a.values()), list(b.values())
        mean_a, mean_b = statistics.fmean(va), statistics.fmean(vb)
        sampling = 1.96 * math.sqrt(statistics.variance(va) / len(va) + statistics.variance(vb) / len(vb))
    gap = abs(mean_b - mean_a)
    margin = max(gap, sampling)
    res.update(mean_a=round(mean_a, 6), mean_b=round(mean_b, 6), run_gap=round(gap, 6),
               sampling_margin=round(sampling, 6), margin=round(margin, 6), effect=effect)
    if effect is None:
        res.update(status="INFO", reason="a real effect must be larger than %.4f" % margin)
    elif abs(effect) > margin:
        res.update(status="PASS", reason="effect %.4f is above the noise margin %.4f" % (abs(effect), margin))
    else:
        res.update(status="FAIL", reason="effect %.4f is not above the noise margin %.4f" % (abs(effect), margin))
    return res


# ---------------------------------------------------------------- the one call

def precheck(cases, score_field="score", arm_field=None, min_n=DEFAULT_MIN_N, arms=None, chance_field=None,
             max_modal_share=None, label_field=None, pass_bar=None, metric="accuracy", positive=None,
             noise_runs=None, id_field=None, effect=None, skip=()):
    """Run the asked checks over `cases` (a list of dicts). Returns a dict:
        {"ok": bool, "asked": [...], "failed": [...], "n_cases": .., "n_real_chances": .., "checks": {...}}
    ok is True only when no asked check is FAIL. Raises ValueError on a request that cannot be answered
    (a pass bar with no label field, an unknown metric, a non-numeric score in a noise run)."""
    skip = set(skip or ())
    unknown = skip - set(CHECKS)
    if unknown:
        raise ValueError("unknown check to skip: %s" % ", ".join(sorted(unknown)))
    if pass_bar is not None and not label_field and "constant" not in skip:
        raise ValueError("a pass bar needs a label field: the constant-answer check scores always-yes / "
                         "always-no / always-modal against the expected answers")
    cases = list(cases)
    real, no_score, no_chance = _real_chances(cases, score_field, chance_field)
    checks = {}
    if "chances" not in skip:
        checks["chances"] = check_chances(real, arm_field, min_n, arms)
    if "varies" not in skip:
        checks["varies"] = check_varies(real, score_field, arm_field, max_modal_share)
    if pass_bar is not None and "constant" not in skip:
        checks["constant"] = check_constant(real, label_field, pass_bar, metric, positive)
    if noise_runs is not None and "noise" not in skip:
        run_a, run_b = noise_runs
        checks["noise"] = check_noise(run_a, run_b, score_field, id_field, effect)
    failed = [name for name in CHECKS if checks.get(name, {}).get("status") == "FAIL"]
    return {
        "ok": not failed, "asked": [n for n in CHECKS if n in checks], "failed": failed,
        "n_cases": len(cases), "n_real_chances": len(real),
        "n_without_score": no_score, "n_not_a_real_chance": no_chance,
        "score_field": score_field, "checks": checks,
    }


def precheck_jsonl(path, **kwargs):
    """precheck() over a jsonl file. `noise_runs`, if given, is a pair of jsonl paths."""
    rows, bad = load_jsonl(path)
    runs = kwargs.pop("noise_runs", None)
    if runs is not None:
        kwargs["noise_runs"] = (load_jsonl(runs[0])[0], load_jsonl(runs[1])[0])
    result = precheck(rows, **kwargs)
    result["source"] = str(path)
    result["n_bad_lines"] = bad
    return result


def format_summary(result):
    """A few lines of numbers. Never prints a case."""
    lines = ["TEST PRE-CHECK  %s" % ("PASS" if result["ok"] else "FAIL")]
    head = "  cases %d, real chances %d" % (result["n_cases"], result["n_real_chances"])
    if result.get("n_without_score"):
        head += ", without a score %d" % result["n_without_score"]
    if result.get("n_not_a_real_chance"):
        head += ", not a real chance %d" % result["n_not_a_real_chance"]
    if result.get("n_bad_lines"):
        head += ", unreadable lines %d" % result["n_bad_lines"]
    lines.append(head)
    checks = result["checks"]
    c = checks.get("chances")
    if c:
        arms = ", ".join("%s=%d" % kv for kv in list(c["n_per_arm"].items())[:12])
        if len(c["n_per_arm"]) > 12:
            arms += ", ... (%d arms)" % len(c["n_per_arm"])
        lines.append("  1 chances   %-4s  min %d per arm; %s" % (c["status"], c["min_n"], arms))
        lines.append("                    %s" % c["reason"])
    c = checks.get("varies")
    if c:
        share = "n/a" if c["modal_share"] is None else "%.3f" % c["modal_share"]
        lines.append("  2 varies    %-4s  distinct values %d; modal share %s" % (c["status"], c["distinct_values"], share))
        lines.append("                    %s" % c["reason"])
    c = checks.get("constant")
    if c:
        base = ", ".join("%s=%.3f" % kv for kv in c["baselines"].items()) or "none scored"
        lines.append("  3 constant  %-4s  %s bar %s; %s" % (c["status"], c["metric"], c["pass_bar"], base))
        lines.append("                    %s" % c["reason"])
    c = checks.get("noise")
    if c:
        if c.get("margin") is None:
            lines.append("  4 noise     %-4s  %s" % (c["status"], c["reason"]))
        else:
            lines.append("  4 noise     %-4s  margin %.4f (run gap %.4f, sampling %.4f, %s)" % (
                c["status"], c["margin"], c["run_gap"], c["sampling_margin"],
                "paired n=%d" % c["n_paired"] if c["paired"] else "unpaired n=%d/%d" % (c["n_a"], c["n_b"])))
            lines.append("                    %s" % c["reason"])
    if result["failed"]:
        lines.append("  failed: %s" % ", ".join(result["failed"]))
    return "\n".join(lines)


# ---------------------------------------------------------------- CLI

def _parser():
    p = argparse.ArgumentParser(
        description="Pre-check a set of scored cases before a test or lab: enough chances, the measure "
                    "varies, a constant answer cannot pass. Exit 0 only if every asked check passes.")
    p.add_argument("cases", help="jsonl file, one scored case per line")
    p.add_argument("--score-field", default="score", help="the measure (dotted path allowed). Default: score")
    p.add_argument("--arm-field", help="field naming the arm / condition; omit for a single arm")
    p.add_argument("--arms", help="comma list of arms that must be present (a missing arm counts as n=0)")
    p.add_argument("--min-n", type=int, default=DEFAULT_MIN_N, help="minimum real chances per arm. Default 30")
    p.add_argument("--chance-field", help="field that is true only when the case was a real chance")
    p.add_argument("--max-modal-share", type=float, help="also FAIL 'varies' when the modal value's share is above this")
    p.add_argument("--label-field", help="the expected answer per case (needed for the constant-answer check)")
    p.add_argument("--pass-bar", type=float, help="the test's pass bar on --metric; asking this runs check 3")
    p.add_argument("--metric", default="accuracy", choices=METRICS)
    p.add_argument("--positive", help="the label value that means yes (default: read yes/no, true/false, 1/0)")
    p.add_argument("--noise-a", help="jsonl of unchanged run A (with --noise-b runs check 4)")
    p.add_argument("--noise-b", help="jsonl of unchanged run B")
    p.add_argument("--id-field", help="case id shared by the two noise runs (pairs the cases)")
    p.add_argument("--effect", type=float, help="the effect being claimed; check 4 FAILs if it is not above the margin")
    p.add_argument("--skip", default="", help="comma list of checks to leave out: chances,varies,constant,noise")
    p.add_argument("--json", action="store_true", help="print the result as JSON instead of the summary")
    p.add_argument("--out", help="also write the JSON result to this path (the only file ever written)")
    return p


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = _parser()
    args = parser.parse_args(argv)
    if bool(args.noise_a) != bool(args.noise_b):
        parser.error("--noise-a and --noise-b go together")
    try:
        result = precheck_jsonl(
            args.cases, score_field=args.score_field, arm_field=args.arm_field, min_n=args.min_n,
            arms=[a.strip() for a in args.arms.split(",") if a.strip()] if args.arms else None,
            chance_field=args.chance_field, max_modal_share=args.max_modal_share,
            label_field=args.label_field, pass_bar=args.pass_bar, metric=args.metric, positive=args.positive,
            noise_runs=(args.noise_a, args.noise_b) if args.noise_a else None,
            id_field=args.id_field, effect=args.effect,
            skip=[s.strip() for s in args.skip.split(",") if s.strip()])
    except (OSError, ValueError) as exc:
        print("test_precheck: cannot run: %s" % exc, file=sys.stderr)
        return 2
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2, default=str)
    print(json.dumps(result, indent=2, default=str) if args.json else format_summary(result))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
