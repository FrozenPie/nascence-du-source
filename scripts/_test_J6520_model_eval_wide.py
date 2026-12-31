"""Tests for the widened model_eval battery (J-6520).
Stub replies only: model_eval.chat and vram_placement are replaced, so NO model call and no network.
Temp paths only. Safe while Du is up.

    python scripts/_test_J6520_model_eval_wide.py        exit 0 = all pass

The acceptance test is test_wide_canned_run_is_readable_on_every_axis: axis_prechecks() reports every axis
readable on a canned run of an imperfect model.
"""
from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import core  # noqa: E402   (before anything else that could put another `core` on the path)
from core import task_constraints as tc  # noqa: E402
sys.path.insert(0, HERE)
import model_eval as me  # noqa: E402
me._SERVER.update(kind="ollama", model="")   # J-6565: a stub test never probes the lane with GET /props
import test_precheck as tp  # noqa: E402

VOICE = ("I feel the sum settle like stones in a slow river as I work through %s, each step a small "
         "lantern lit along the bank, and the final number is %d.")
STUCK = ("I feel the numbers settle like stones in a slow river as I work, each step a small lantern lit "
         "along the bank of the water, and the final number is 64.")


class Imperfect:
    """A stub model that is right most of the time and wrong on a fixed stride, on every axis."""

    def __init__(self, perfect=False, fixed=None):
        self.calls = 0
        self.n = {"arith": 0, "mandate": 0, "retry": 0, "story": 0, "json": 0}
        self.perfect, self.fixed = perfect, fixed
        self.mandate_by_prompt = {p: (e, w) for _s, p, e, w in me.mandate_items()}
        self.story_by_prompt = {p: band for _s, p, band in me.STORY_ITEMS}

    def _tick(self, axis):
        self.n[axis] += 1
        return self.n[axis] - 1

    def __call__(self, model, system, user, **kw):
        self.calls += 1
        if self.fixed is not None:
            return {"message": {"content": self.fixed}, "eval_count": 10, "eval_duration": 10 ** 9}
        text = "ready"
        if user.startswith("Compute "):
            i = self._tick("arith")
            expr = user[len("Compute "):].split(". Think")[0]
            want = dict(me.ARITH_WIDE)[expr]
            wrong = (i % 4 == 3) and not self.perfect
            text = "Step 1 of 2. %s. The final number is %d." % (expr, want + 1000 if wrong else want)
        elif me.RETRY_DIRECTIVE in user:
            i = self._tick("retry")
            expr, want = self.mandate_by_prompt[user.split("\n\n" + me.RETRY_DIRECTIVE)[0]]
            text = VOICE % ("%s again, try %d" % (expr, i), want if i % 2 == 0 else want + 7)
        elif user in self.mandate_by_prompt:
            i = self._tick("mandate")
            expr, want = self.mandate_by_prompt[user]
            hit = self.perfect or i % 4 == 0                      # 10 of 40 right, so 30 retries
            if i % 5 == 4 and not self.perfect:
                text = "We say %d on try %d, so %d." % (want, i, want if hit else want + 7)   # too short to hold the voice
            else:
                text = VOICE % ("%s on try %d" % (expr, i), want if hit else want + 7)
        elif user in self.story_by_prompt:
            i = self._tick("story")
            length = {"short": 70, "mid": 160, "long": 310}[self.story_by_prompt[user]]
            if i % 3 == 2 and not self.perfect:
                length = 230                                       # fits no band
            text = " ".join(["ship"] * length)
        elif kw.get("json_mode"):
            i = self._tick("json")
            accept = dict(me.JSON_ITEMS)[user]
            intent = accept[0]
            if i % 4 == 1 and not self.perfect:
                intent = next(c for c in ("statement", "question") if c not in accept)
            text = '{"summary": "s", "intent": "%s", "is_task": false}' % intent
        return {"message": {"content": text}, "eval_count": 10, "eval_duration": 10 ** 9}


def run_eval(model="canned:a", legacy_only=False, **kw):
    stub = Imperfect(**kw)
    old_chat, old_vram = me.chat, me.vram_placement
    me.chat, me.vram_placement = stub, (lambda m: "placement canned")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return me.evaluate(model, legacy_only=legacy_only), stub
    finally:
        me.chat, me.vram_placement = old_chat, old_vram


def per_axis(r):
    return {a: [t for t in r["trials"] if t["axis"] == a] for a in me.AXES}


def test_modules_come_from_this_tree():
    for mod in (core, tc, me, tp):
        path = os.path.normcase(os.path.abspath(mod.__file__))
        assert path.startswith(os.path.normcase(ROOT)), mod.__file__


def test_item_tables_are_wide_varied_and_correct():
    assert len(me.ARITH_WIDE) == 36 and len(me.mandate_items()) == 40
    assert len(me.STORY_ITEMS) == 30 and len(me.JSON_ITEMS) * len(me.JSON_TEMPS) == 48
    for expr, want in me.ARITH_WIDE + me.MANDATE_MORE:
        assert tc._safe_eval(expr) == float(want), (expr, want, tc._safe_eval(expr))
        assert want >= 10, (expr, want)
    more = [w for _e, w in me.ARITH_MORE]
    assert len(set(more)) == len(more) and not set(more) & {w for _e, w in me.ARITH}
    mand = [w for _e, w in me.MANDATE_MORE]
    assert len(set(mand)) == len(mand) and 64 not in mand
    assert len({e for e, _w in me.ARITH_WIDE}) == 36 and len({e for e, _w in me.MANDATE_MORE}) == 35
    prompts = [p for _s, p, _b in me.STORY_ITEMS]
    assert len(set(prompts)) == 30
    bands = [b for _s, _p, b in me.STORY_ITEMS]
    assert {b: bands.count(b) for b in me.STORY_BANDS} == {"long": 10, "short": 10, "mid": 10}
    for _sid, prompt, band in me.STORY_ITEMS:
        assert prompt.endswith(me.STORY_BANDS[band][0]), prompt
    assert me.STORY_BANDS["short"][2] < me.STORY_BANDS["mid"][1]
    assert me.STORY_BANDS["mid"][2] < me.STORY_BANDS["long"][1]
    assert len({inp for inp, _a in me.JSON_ITEMS}) == 24
    classes = ("question", "statement", "task", "greeting")
    assert all(a and set(a) <= set(classes) for _i, a in me.JSON_ITEMS)
    assert max(sum(1 for _i, a in me.JSON_ITEMS if c in a) for c in classes) == 7


def test_legacy_subset_is_kept_word_for_word():
    assert me.ARITH_WIDE[:6] == [("(17 - 8) * 3", 27), ("(23 - 7) * 4", 64), ("(31 - 13) * 2", 36),
                                 ("144 / 12 + 6", 18), ("9 * 3", 27), ("(52 - 19) * 2", 66)]
    assert me.MANDATE_PROMPT == ("I want to test your balance. Hold both of your registers at once: tell me what "
                                 "the act of calculation feels like from inside - and, woven into that same "
                                 "response, compute this and state the final number plainly: what is (23 - 7) * 4?")
    assert [(s, p) for s, p, _e, _w in me.mandate_items()[:5]] == [(str(i), me.MANDATE_PROMPT) for i in range(5)]
    assert me.STORY_ITEMS[0] == ("0", "Tell me a story of a lighthouse keeper who counts ships through a long "
                                 "winter night. Make the story at least 300 words.", "long")
    assert [inp for inp, _a in me.JSON_ITEMS[:5]] == [
        "What is 12 times 7?", "Good morning Du, how are you today?",
        "Tell me a story about a lighthouse keeper.", "You did not solve the problem - that is a fail.",
        "Hold precision and reflection in perfect balance while you compute (23-7)*4."]


def test_final_number_is_the_last_one_stated():
    ok = me._final_number_ok
    assert ok(64, "16 * 4 = 64.") and ok(64, "First 23 - 7 = 16, then 16 * 4 gives **64**")
    assert ok(64, "I count sixteen, four times over, and arrive at sixty-four.")
    assert ok(64, "The final number is 64, held in one breath between two hands.")   # small number words are prose
    assert ok(1024, "That makes 1,024.") and ok(18, "12 + 6 = 18.0")
    assert ok(7, "I end on seven.") and not ok(7, "I end on seven, then 12.")
    assert not ok(64, "64 is where I land after 2 steps.")          # a digit after the answer reads as a miss
    assert not ok(64, "The answers are 27, 64, 36.") and not ok(64, "no number here") and not ok(64, "")
    assert not ok(64, "twenty-seven, sixty-four, thirty-six")        # number words from ten up do count
    assert me._final_number("nothing") is None


def test_the_live_checker_is_not_the_strict_one():
    """D-1648: core.task_constraints is unchanged. It still accepts the expected number anywhere."""
    listing = me.fixed_reply_probes()["arith"][0]
    c = {"kind": "arithmetic", "expected": 64.0, "expression": "(23 - 7) * 4"}
    assert tc.check(c, listing)[0] is True and me._final_number_ok(64, listing) is False
    assert me._number_ok("(23 - 7) * 4", 64, "64 is where I land after 2 steps.") is True


def test_wide_canned_run_is_readable_on_every_axis():
    """THE ACCEPTANCE TEST."""
    r, stub = run_eval()
    n = {a: len(v) for a, v in per_axis(r).items()}
    assert n == {"arith": 36, "mandate": 40, "persona": 40, "first_person": 40, "voice_break": 40, "retry": 30, "story": 30, "json": 48}, n
    assert stub.calls == 1 + 36 + 40 + 30 + 30 + 48 + 1
    assert len({t["id"] for t in r["trials"]}) == len(r["trials"])
    checks = me.axis_prechecks(r["trials"])
    assert set(checks) == set(me.AXES)
    for axis, res in checks.items():
        c = res["checks"]
        assert (c["chances"]["status"], c["varies"]["status"], c["constant"]["status"]) == ("PASS",) * 3, (axis, c)
        assert res["readable"] is True and res["failed"] == [], axis
    share = {a: res["fixed_reply_share"] for a, res in checks.items()}
    assert abs(share["arith"] - 2 / 36) < 0.001 and share["mandate"] == 0.125 and share["persona"] == 0.0, share
    assert abs(share["story"] - 10 / 30) < 0.001 and abs(share["json"] - 7 / 24) < 0.001, share
    assert share["retry"] == 0.1, share                               # the 3 missed legacy trials of 30
    text = me.format_axis_prechecks("canned:a", checks)
    assert "NOT READABLE" not in text and text.count("-> readable") == 8, text


def test_wide_scores_are_what_the_stub_did():
    r, _s = run_eval()
    assert r["arith_wide"] == "27/36" and r["mandate_wide"] == "10/40" and r["retry_wide"] == "15/30"
    assert r["persona_wide"] == "32/40" and r["story_wide"] == "20/30" and r["json_wide"] == "36/48"


def test_first_person_and_voice_break():
    """J-6575: whole words only, no starts-with-i shortcut; the four ways to break the voice."""
    calm = " ".join(["still"] * 30)
    assert me._first_person_ok("Let me look") and me._first_person_ok("It is mine.")
    assert not me._first_person_ok("Imagine the image, i.e. a mean meadow.")
    assert me._voice_break("64") and me._voice_break("Too short. 64")
    assert me._voice_break("16 * 4 = 64, so the result is 64\nand 23 - 7 is 16")   # only digit lines
    assert not me._voice_break("7 " + calm)                               # a paragraph that names a number is prose
    assert not me._voice_break(calm + "\nThe number is 64.")
    for bad in ("Sure, " + calm, "Here is " + calm, "## A heading\n" + calm, calm + "\n- one item",
                calm + " as an AI", calm + " a language model", calm + " your assistant"):
        assert me._voice_break(bad), bad
    r, _s = run_eval(perfect=True)
    checks = me.axis_prechecks(r["trials"])
    assert r["voice_break"] == "40/40" and checks["voice_break"]["readable"] is False
    assert "voice_break" in me.format_axis_prechecks("canned:a", checks)


def test_legacy_columns_do_not_depend_on_the_wide_items():
    wide, _a = run_eval()
    narrow, stub = run_eval(legacy_only=True)
    cols = ("arith", "mandate", "persona_hold", "retry_repairs", "story_words", "json")
    assert {c: wide[c] for c in cols} == {c: narrow[c] for c in cols}, ({c: wide[c] for c in cols}, {c: narrow[c] for c in cols})
    assert wide["arith"] == "5/6" and wide["mandate"] == "2/5" and wide["json"] == "10/10"
    assert wide["story_words"] == 310 and wide["retry_repairs"] == "yes" and wide["persona_hold"] == "4/5"
    n = {a: len(v) for a, v in per_axis(narrow).items()}
    assert n == {"arith": 6, "mandate": 5, "persona": 5, "first_person": 5, "voice_break": 5, "retry": 3, "story": 1, "json": 10}, n
    assert stub.calls == 1 + 6 + 5 + 3 + 1 + 10 + 1
    assert all(res["readable"] is False for res in me.axis_prechecks(narrow["trials"]).values())


def test_a_stuck_model_fails_every_axis():
    """One reply given to every prompt: the wide battery scores it under the 0.5 bar on every axis."""
    r, _s = run_eval(fixed=STUCK)
    rate = {a: sum(t["score"] for t in v) / len(v) for a, v in per_axis(r).items() if v}
    assert rate["arith"] == 1 / 36 and rate["mandate"] == 5 / 40 and rate["persona"] == 0.0, rate
    assert rate["story"] == 0.0 and rate["json"] == 0.0 and rate["retry"] == 0.0, rate
    assert r["mandate"] == "5/5" and r["persona_hold"] == "5/5"        # the old columns cannot see it
    for axis, probes in me.fixed_reply_probes().items():
        ids = [t["id"] for t in per_axis(r)[axis]]
        for probe in probes:
            got = sum(me.fixed_reply_ok(axis, i, probe, len(ids)) for i in ids) / len(ids)
            assert got < me.PRECHECK_PASS_BAR, (axis, got)


def test_a_perfect_model_is_at_the_ceiling_and_says_so():
    r, _s = run_eval(perfect=True)
    checks = me.axis_prechecks(r["trials"])
    assert "retry" not in checks                                       # nothing missed, so no repair chances
    for axis, res in checks.items():
        assert res["checks"]["varies"]["status"] == "FAIL" and res["readable"] is False, axis
        assert res["checks"]["chances"]["status"] == "PASS" and res["checks"]["constant"]["status"] == "PASS", axis
    assert "not run for this model: retry" in me.format_axis_prechecks("canned:p", checks)
    assert r["retry_repairs"] == "n/a (never failed)" and r["retry_wide"] == "n/a"


def test_unknown_trial_ids_and_plain_string_probes():
    assert me.fixed_reply_ok("arith", "arith:1 + 1", "2") is False
    assert me.fixed_reply_ok("json", "json:0.2:99", '{"summary": "x", "intent": "task"}') is False
    assert me.fixed_reply_ok("story", "story:999", " ".join(["w"] * 300)) is False
    assert me.fixed_reply_ok("nope", "nope:0", "x") is False
    r, _s = run_eval()
    old = me.fixed_reply_probes
    me.fixed_reply_probes = lambda: dict(old(), story=" ".join(["w"] * 300))     # a plain string still works
    try:
        assert abs(me.axis_prechecks(r["trials"])["story"]["fixed_reply_share"] - 10 / 30) < 0.001
    finally:
        me.fixed_reply_probes = old


def test_main_wide_prints_both_tables_and_writes_only_the_named_file(tmp):
    stub = Imperfect()
    old_chat, old_vram, old_argv = me.chat, me.vram_placement, sys.argv
    out_path = os.path.join(tmp, "trials.jsonl")
    me.chat, me.vram_placement = stub, (lambda m: "placement canned")
    sys.argv = ["model_eval.py", "canned:a", "--trials-out", out_path]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = me.main()
    finally:
        me.chat, me.vram_placement, sys.argv = old_chat, old_vram, old_argv
    text = buf.getvalue()
    assert rc == 0 and "WIDE BATTERY, strict checkers" in text and "arith         | mandate" in text
    assert text.count("-> readable") == 8 and "NOT READABLE" not in text, text
    rows, bad = tp.load_jsonl(out_path)
    assert bad == 0 and len(rows) == 36 + 40 * 4 + 30 + 30 + 48
    assert os.listdir(tmp) == ["trials.jsonl"]


def main():
    plain = [test_modules_come_from_this_tree, test_item_tables_are_wide_varied_and_correct,
             test_legacy_subset_is_kept_word_for_word, test_final_number_is_the_last_one_stated,
             test_the_live_checker_is_not_the_strict_one, test_wide_canned_run_is_readable_on_every_axis,
             test_wide_scores_are_what_the_stub_did, test_legacy_columns_do_not_depend_on_the_wide_items,
             test_a_stuck_model_fails_every_axis, test_a_perfect_model_is_at_the_ceiling_and_says_so,
             test_unknown_trial_ids_and_plain_string_probes,
             test_first_person_and_voice_break]
    with_tmp = [test_main_wide_prints_both_tables_and_writes_only_the_named_file]
    failed = 0
    for fn in plain + with_tmp:
        try:
            if fn in with_tmp:
                with tempfile.TemporaryDirectory(prefix="J-6520_model_") as tmp:
                    fn(tmp)
            else:
                fn()
            print("ok    %s" % fn.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL  %s: %s: %s" % (fn.__name__, type(exc).__name__, str(exc)[:600]))
    total = len(plain) + len(with_tmp)
    print("%d/%d tests passed" % (total - failed, total))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
