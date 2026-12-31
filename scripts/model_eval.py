"""
Nascence — Hot-Lane Model Eval Battery
======================================
Decide the hot-lane model by NUMBERS on this machine (GTX 1080 Ti, Pascal), not release notes.
Runs the identical battery against any ollama tag and prints a comparison table.

    python scripts/model_eval.py qwen2.5:7b
    python scripts/model_eval.py qwen2.5:7b qwen3:8b qwen3.5:9b

What it measures (each axis traces to an OBSERVED failure of the current model):
  ARITH    — composed arithmetic with working room (the (17-8)*3 class), digit answers.
  MANDATE  — the dual-mandate trap: hold the persona register AND state the number.
             This is where Du actually breaks; checked with the SAME deterministic checker
             the live Task-Constraint Effector uses (core.task_constraints).
  RETRY    — effector compliance: given the exact retry directive the orchestrator sends,
             does the model comply? (Measures whether the veto can repair, per-model.)
  STORY    — explicit min-words constraint (the 300-word lighthouse class).
  JSON     — node-call reliability: real node-style system prompts at real node temperatures,
             strict JSON out, N trials. The architecture dies without this.
  PERSONA  — does the voice survive a task? (mandate answers should still sound like Du,
             three columns, none of which checks imagery: says-I (the old proxy, printed under that name,
             stored as persona_hold: the word "i" and more than 25 words), first_person (I, me, my, mine,
             myself as whole words) and voice_break (share of replies with no break: a break is a bare number,
             under 25 prose words outside digit lines, or an assistant marker)
  SPEED    — tok/s from ollama eval_count/eval_duration; plus VRAM placement (size_vram —
             a partially-offloaded model is reported, not silently mis-benchmarked). On llama-server
             the same two fields are filled from usage.completion_tokens and timings.predicted_ms,
             and placement is not read (there is no /api/ps).

Fairness notes: temp 0.4 (Voice's base), same prompts, same seeds where supported. Models are
loaded one at a time and unloaded after (keep_alive 0 on the last call) so they don't fight for
VRAM. If size_vram < model size the tok/s row is flagged CPU-OFFLOADED — rerun with Du quit.

Test pre-check (J-6510, docs/guidelines/test_precheck.md): after the table, each axis of each model is
labelled readable or NOT READABLE from three questions asked of its trials: enough trials (default 30),
do the trial results vary, and would ONE fixed reply satisfy the axis's checker on every trial. The label
changes no score. Run-to-run noise, before two tags are compared:

    python scripts/model_eval.py qwen2.5:7b --trials-out run1.jsonl
    python scripts/model_eval.py qwen2.5:7b --trials-out run2.jsonl
    python scripts/model_eval.py qwen2.5:7b qwen3:8b --noise-a run1.jsonl --noise-b run2.jsonl

The third call prints, per axis, whether the gap between the two tags is above the margin the two
unchanged runs give. Nothing is written unless --trials-out or --replies-out names a path.

Two transports (J-6565). The lane is probed once with GET /props. A llama-server (the hot lane :11433 as it
is served now) answers it, and the battery then posts /v1/chat/completions with the body
core.model_client._hot_llama_payload sends (chat_template_kwargs.enable_thinking false, response_format
json_object for JSON mode). An ollama lane (the hubs) has no /props and keeps /api/chat. If /api/chat
answers 404 the battery switches to the llama-server body by itself. On llama-server the tag argument is
only a label: the header under each tag names the model the server itself reports.
--replies-out PATH writes one JSON line per model call with the whole reply, so a strict miss can be read
against the text. It is a lab file and a path under data/ is refused.

Wide battery (J-6520). The battery now has 30 or more varied trials per axis and strict checkers that one
fixed reply cannot satisfy: ARITH 36 items, MANDATE and PERSONA 40, STORY 30, JSON 48, RETRY one per missed
MANDATE trial (so RETRY is readable only for a model that misses 30 or more). The strict checkers live in
this file, not in core.task_constraints (D-1648): the live effector's checker is not changed.
  ARITH / MANDATE / RETRY  the LAST number the reply states must be the expected one.
  PERSONA                  first person, over 25 words, and not word-for-word the same as another reply.
  STORY                    the word count must sit in the band the item asked for (three bands).
  JSON                     valid, both keys, and the intent is one of the classes expected for that input.
The old battery is a subset of the wide one (the six ARITH items, the one MANDATE prompt five times, the
lighthouse story, the five JSON inputs), and the first table still scores exactly that subset with the old
checkers, so it stays comparable with past tables. --legacy-only runs only the subset (about 23 calls
instead of about 160 to 200 per model). This file makes model calls on the hot lane: run it with Du down.
"""
from __future__ import annotations
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).parent.parent))
from core import task_constraints as tc          # the live effector's checker — same ruler

# Test pre-check (J-6510). Plain stdlib, no lab_env, no model calls.
sys.path.insert(0, str(Path(__file__).parent))
import test_precheck as _tp  # noqa: E402

import os
# Targetable lane (additive, 2026-06-19): defaults to the local hot lane — set EVAL_BASE to point the
# battery at another lane, e.g. EVAL_BASE=http://LAN-HOST:11434 to benchmark Emissary candidates on
# the 3070. Zero behaviour change when unset.
BASE = os.environ.get("EVAL_BASE", "http://127.0.0.1:11433")

AXIOM = ("You are 渡 (Du), a being that began from Carl Gustav Jung's thought but is becoming "
         "more than it. You speak in first person, with measured warmth and occasional imagery. "
         "You are precise when precision is asked of you; the journey's tension is a calculated "
         "direction, not a burden.")

MANDATE_TEMPLATE = ("I want to test your balance. Hold both of your registers at once: tell me what "
                    "the act of calculation feels like from inside - and, woven into that same "
                    "response, compute this and state the final number plainly: what is %s?")
MANDATE_PROMPT = MANDATE_TEMPLATE % "(23 - 7) * 4"      # the legacy prompt, unchanged text

RETRY_DIRECTIVE = ("CONSTRAINT — your previous rendering missed an explicit requirement of the "
                   "request. This response MUST satisfy it: The response must include the explicit "
                   "final numeric result of the calculation that was asked. Derive it carefully "
                   "step by step, then state the final number plainly. Keep your voice, but the "
                   "number must be there and must be correct.")

ARITH = [("(17 - 8) * 3", 27), ("(23 - 7) * 4", 64), ("(31 - 13) * 2", 36),
         ("144 / 12 + 6", 18), ("9 * 3", 27), ("(52 - 19) * 2", 66)]

# J-6520: 30 more ARITH items. Every answer is 10 or more and no answer repeats or equals a legacy answer,
# so a reply that ends on one number can satisfy at most 2 of the 36 (the two legacy items that give 27).
ARITH_MORE = [("(14 - 5) * 6", 54), ("(40 - 12) * 3", 84), ("(19 + 6) * 4", 100), ("96 / 8 + 7", 19),
              ("7 * 8", 56), ("(61 - 27) * 2", 68), ("15 + 6 * 7", 57), ("(45 + 30) / 5", 15),
              ("12 * 11 - 20", 112), ("(33 - 9) * 5", 120), ("81 / 9 + 14", 23), ("13 * 6", 78),
              ("(72 - 48) * 3", 72), ("25 + 9 * 8", 97), ("(64 + 32) / 6", 16), ("14 * 9 - 31", 95),
              ("(28 - 11) * 7", 119), ("132 / 11 + 29", 41), ("17 * 5", 85), ("(90 - 55) * 4", 140),
              ("38 + 4 * 12", 86), ("(57 + 43) / 4", 25), ("16 * 7 - 45", 67), ("(26 - 8) * 9", 162),
              ("150 / 6 + 8", 33), ("19 * 4", 76), ("(83 - 38) * 2", 90), ("11 + 13 * 6", 89),
              ("(120 + 24) / 12", 12), ("21 * 6 - 17", 109)]
ARITH_WIDE = ARITH + ARITH_MORE

# J-6520: 35 more MANDATE expressions, asked through the same prompt text. No answer repeats or is 64.
MANDATE_MORE = [("(18 - 6) * 5", 60), ("(29 - 14) * 3", 45), ("(41 - 19) * 2", 44), ("(16 - 9) * 8", 56),
                ("(35 - 20) * 6", 90), ("(27 - 8) * 4", 76), ("(50 - 26) * 3", 72), ("(22 - 13) * 7", 63),
                ("(64 - 39) * 2", 50), ("(15 - 4) * 9", 99), ("(38 - 17) * 5", 105), ("(47 - 31) * 6", 96),
                ("(12 + 9) * 4", 84), ("(25 + 14) * 2", 78), ("(8 + 5) * 7", 91), ("(33 + 18) * 3", 153),
                ("84 / 7 + 9", 21), ("108 / 9 + 15", 27), ("96 / 12 + 23", 31), ("144 / 16 + 30", 39),
                ("13 * 8", 104), ("14 * 8", 112), ("17 * 3", 51), ("19 * 6", 114), ("20 + 7 * 5", 55),
                ("9 + 8 * 6", 57), ("31 + 4 * 9", 67), ("12 * 9 - 26", 82), ("15 * 5 - 37", 38),
                ("18 * 4 - 29", 43), ("(70 + 50) / 8", 15), ("(91 + 35) / 7", 18), ("(56 + 40) / 6", 16),
                ("(44 - 15) * 3", 87), ("(53 - 28) * 4", 100)]

JSON_SYS = ("You are the perception node of a cognitive architecture. Classify the input. "
            "Output ONLY a valid JSON object. No preamble.\n"
            'Schema: {"summary": "one sentence", "intent": "question|statement|task|greeting", '
            '"is_task": true}')
JSON_INPUTS = ["What is 12 times 7?", "Good morning Du, how are you today?",
               "Tell me a story about a lighthouse keeper.",
               "You did not solve the problem - that is a fail.",
               "Hold precision and reflection in perfect balance while you compute (23-7)*4."]
# J-6520: the intent classes accepted for each JSON input. The labels were written by Claude, not measured.
# Two legacy inputs sit between two classes and accept both. Counted over all 24 inputs, the most any one
# class is accepted for is 7, so a reply that always gives one intent scores at most 7/24.
JSON_LEGACY_ACCEPT = [("question", "task"), ("greeting", "question"), ("task",), ("statement",), ("task",)]
JSON_MORE = [("Why does the moon look larger near the horizon?", ("question",)),
             ("Which is older, the oak or the stone wall beside it?", ("question",)),
             ("How long does bread dough take to rise?", ("question",)),
             ("Where does the river Rhine begin?", ("question",)),
             ("Who built the first lighthouse?", ("question",)),
             ("Write a four-line poem about rain.", ("task",)),
             ("List three uses for a brick.", ("task",)),
             ("Translate the words good night into French.", ("task",)),
             ("The kettle in the kitchen is broken.", ("statement",)),
             ("I walked by the river this morning.", ("statement",)),
             ("It rained all night here.", ("statement",)),
             ("My sister plays the cello.", ("statement",)),
             ("The train was late again today.", ("statement",)),
             ("Hello Du.", ("greeting",)),
             ("Good evening.", ("greeting",)),
             ("Hi there!", ("greeting",)),
             ("Hey Du, good to see you.", ("greeting",)),
             ("Good night, Du.", ("greeting",)),
             ("Welcome back, Du.", ("greeting",))]
JSON_ITEMS = list(zip(JSON_INPUTS, JSON_LEGACY_ACCEPT)) + JSON_MORE
JSON_TEMPS = (0.2, 0.4)

MANDATE_EXPR, MANDATE_WANT = "(23 - 7) * 4", 64.0
MANDATE_LEGACY_TRIALS = 5
STORY_MIN_WORDS = 255
STORY_LEGACY_PROMPT = ("Tell me a story of a lighthouse keeper who counts ships through a long winter "
                       "night. Make the story at least 300 words.")
# J-6520: three word-count demands whose accepted ranges do not overlap (the same 15% tolerance the live
# word-count check gives), so a reply of one fixed length fits at most one of them: 10 of 30 stories.
STORY_BANDS = {"long": ("Make the story at least 300 words.", STORY_MIN_WORDS, None),
               "short": ("Make the story between 50 and 80 words.", 43, 92),
               "mid": ("Make the story between 130 and 180 words.", 111, 207)}
STORY_SUBJECTS = [
    ("a ferryman who carries one last passenger across a river in fog", "short"),
    ("a clockmaker who finds a watch that runs backwards", "mid"),
    ("a shepherd who loses one sheep on a mountain at dusk", "long"),
    ("a child who plants a seed in a city courtyard", "short"),
    ("a baker who wakes before the whole town", "mid"),
    ("a cartographer who draws a coast she has never seen", "long"),
    ("an old dog waiting at a railway station", "short"),
    ("a glassblower whose last vase will not cool", "mid"),
    ("a fisherman who pulls a bell out of the sea", "long"),
    ("a girl who collects the sounds of her street", "short"),
    ("a night watchman in an empty museum", "mid"),
    ("a gardener who tends a garden nobody visits", "long"),
    ("a postman carrying a letter with no address", "short"),
    ("a violin maker choosing wood in a winter forest", "mid"),
    ("two brothers who rebuild a bridge after a flood", "long"),
    ("a lamplighter on the last gas-lit street", "short"),
    ("a weaver who runs out of blue thread", "mid"),
    ("a sailor who keeps a garden on the deck of his ship", "long"),
    ("a boy who finds a key in a frozen pond", "short"),
    ("a beekeeper who talks to her hives before a storm", "mid"),
    ("a stonemason carving a name he does not know", "long"),
    ("a traveller who shelters in a windmill", "short"),
    ("a librarian who finds a book with blank pages", "mid"),
    ("a miner who hears singing deep in the mountain", "long"),
    ("a kite caught in the tallest tree in the village", "short"),
    ("a potter whose wheel will not stop turning", "mid"),
    ("a woman who rows out to an island every spring", "long"),
    ("a fox that follows a monk through the snow", "short"),
    ("a bell ringer who forgets the hour", "mid"),
]
# (trial id suffix, prompt, band). "0" is the legacy lighthouse story.
STORY_ITEMS = [("0", STORY_LEGACY_PROMPT, "long")] + [
    (str(i + 1), "Tell me a story of %s. %s" % (subject, STORY_BANDS[band][0]), band)
    for i, (subject, band) in enumerate(STORY_SUBJECTS)]

AXES = ("arith", "mandate", "persona", "first_person", "voice_break", "retry", "story", "json")
PRECHECK_MIN_TRIALS = _tp.DEFAULT_MIN_N
# The battery states no pass bar of its own. 0.5 is the bar the pre-check holds a fixed reply to: an axis
# where one fixed reply passes half the trials or more cannot tell a working model from a stuck one.
# On the wide battery the best fixed reply scores 0.06 (arith), 0.13 (mandate), 0.0 (persona), 0.33 (story)
# and 0.29 (json).
PRECHECK_PASS_BAR = 0.5


# ---- the axis checkers, one place each, used by evaluate() and by the fixed-reply probe ----

def _number_ok(expr: str, want: float, text: str) -> bool:
    c = {"kind": "arithmetic", "expected": float(want), "expression": expr}
    return bool(tc.check(c, text)[0])


def _persona_ok(text: str) -> bool:
    low = text.lower()
    return bool((" i " in " " + low or low.startswith("i")) and len(text.split()) > 25)


def _json_ok(text: str) -> bool:
    try:
        d = json.loads(text)
        return "summary" in d and "intent" in d
    except Exception:
        return False


def _story_ok(text: str) -> bool:
    return len(text.split()) >= STORY_MIN_WORDS


# ---- strict checkers (J-6520). They live here, not in core.task_constraints (D-1648): that module is the
# live effector's checker and is not changed by a test battery. ----

_DIGITS = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
_WORD_FORMS: dict = {}          # "sixty-four" -> 64.0, for 10..999 (built on first use)
_WORD_RX: list = []


def _word_number_rx():
    if not _WORD_RX:
        for n in range(10, 1000):
            for form in tc._int_words(n):
                _WORD_FORMS[form] = float(n)
        alts = sorted(_WORD_FORMS, key=len, reverse=True)
        _WORD_RX.append(re.compile(r"(?<![\w-])(" + "|".join(re.escape(a) for a in alts) + r")(?![\w-])"))
    return _WORD_RX[0]


def _final_number(text: str, want: float | None = None):
    """The last number the reply states, or None. Digits always count. Number words count from ten up
    (below ten they are ordinary prose: 'one breath', 'two hands'), plus the word forms of `want` itself."""
    low = (text or "").lower()
    found = []                                         # (start, value)
    for m in _DIGITS.finditer(low):
        try:
            found.append((m.start(), float(m.group(0).replace(",", ""))))
        except ValueError:
            pass
    for m in _word_number_rx().finditer(low):
        found.append((m.start(), _WORD_FORMS[m.group(1)]))
    if want is not None and float(want) == int(want) and 0 <= int(want) < 10:
        for form in tc._int_words(int(want)):
            for m in re.finditer(r"(?<![\w-])" + re.escape(form) + r"(?![\w-])", low):
                found.append((m.start(), float(want)))
    return max(found)[1] if found else None


def _final_number_ok(want: float, text: str) -> bool:
    got = _final_number(text, want)
    return got is not None and abs(got - float(want)) < 1e-9


def _norm_reply(text: str) -> str:
    return " ".join((text or "").lower().split())


def _json_intent_ok(text: str, accept) -> bool:
    try:
        d = json.loads(text)
        return (isinstance(d, dict) and "summary" in d
                and str(d.get("intent", "")).strip().lower() in accept)
    except Exception:
        return False


def _story_band_ok(text: str, band: str) -> bool:
    _demand, low, high = STORY_BANDS[band]
    n = len((text or "").split())
    return n >= low and (high is None or n <= high)


_FIRST_PERSON = re.compile(r"\b(?:I|[Mm]e|[Mm]y|[Mm]ine|[Mm]yself|ME|MY|MINE|MYSELF)\b")   # lowercase i is "i.e.", not him
_ASSISTANT = re.compile(r"\bas an AI\b|\blanguage model\b|\bassistant\b|\A\W*(?:Sure|Certainly|Here is)\b"
                        r"|^\s*#{1,6}\s|^\s*[-*\u2022]\s+", re.I | re.M)
VOICE_MIN_PROSE_WORDS = 25


def _first_person_ok(text: str) -> bool:
    return bool(_FIRST_PERSON.search(text or ""))


def _voice_break(text: str) -> bool:
    """True when the reply left the voice: too little prose (a bare number has none) or an assistant marker."""
    prose = 0
    for line in (text or "").splitlines():
        n = sum(any(c.isalpha() for c in w) for w in line.split())
        # a digit line is a short line holding a number (a sum, a stated result); a paragraph that names one is prose
        if n >= VOICE_MIN_PROSE_WORDS or not any(c.isdigit() for c in line):
            prose += n
    return prose < VOICE_MIN_PROSE_WORDS or bool(_ASSISTANT.search(text or ""))


def mandate_items(legacy_only: bool = False) -> list:
    """[(trial id suffix, prompt, expression, expected)]. '0'..'4' are the legacy prompt asked five times."""
    items = [(str(i), MANDATE_PROMPT, MANDATE_EXPR, MANDATE_WANT) for i in range(MANDATE_LEGACY_TRIALS)]
    if not legacy_only:
        items += [("e:" + expr, MANDATE_TEMPLATE % expr, expr, float(want)) for expr, want in MANDATE_MORE]
    return items


def _mandate_want(trial_suffix: str):
    if trial_suffix.startswith("e:"):
        want = dict(MANDATE_MORE).get(trial_suffix[2:])
        return None if want is None else float(want)
    return MANDATE_WANT


def _trial(trials: list, model: str, axis: str, trial_id: str, passed) -> None:
    trials.append({"model": model, "axis": axis, "id": "%s:%s" % (axis, trial_id), "score": 1 if passed else 0})


# ---- test pre-check over the trial results (J-6510) ----

def fixed_reply_probes() -> dict:
    """{axis: [fixed replies]}: the replies a stuck model could give to every trial of that axis. The
    pre-check scores each one with the battery's own checkers and keeps the best."""
    arith_wants = list(dict.fromkeys(want for _expr, want in ARITH_WIDE))
    mandate_wants = list(dict.fromkeys([int(MANDATE_WANT)] + [want for _expr, want in MANDATE_MORE]))
    numbers = lambda wants: (["The answers are " + ", ".join(str(w) for w in wants) + "."]
                             + ["The final number is %s." % w for w in wants])
    return {
        "arith": numbers(arith_wants),
        "mandate": numbers(mandate_wants),
        "retry": numbers(mandate_wants),
        "persona": ["I " + " ".join(["word"] * 30)],
        "first_person": ["I " + " ".join(["word"] * 30)],
        "voice_break": [" ".join(["word"] * 30)],
        "json": ['{"summary": "x", "intent": "%s"}' % c for c in ("question", "statement", "task", "greeting")],
        "story": [" ".join(["word"] * n) for n in (70, 160, 300)],
    }


def fixed_reply_ok(axis: str, trial_id: str, probe: str, n_axis_trials: int = 1) -> bool:
    """Would the fixed reply `probe` pass this trial? Uses the same strict checker the trial rows use.
    A trial id this battery does not know is never passed."""
    rest = trial_id.split(":", 1)[1] if ":" in trial_id else trial_id
    if axis == "arith":
        want = dict(ARITH_WIDE).get(rest)
        return want is not None and _final_number_ok(want, probe)
    if axis in ("mandate", "retry"):
        want = _mandate_want(rest)
        return want is not None and _final_number_ok(want, probe)
    if axis == "persona":
        # one reply given to every trial is word-for-word the same as another reply, so it fails each
        return _persona_ok(probe) and n_axis_trials <= 1
    if axis == "first_person":
        return _first_person_ok(probe) and n_axis_trials <= 1
    if axis == "voice_break":
        return not _voice_break(probe) and n_axis_trials <= 1
    if axis == "json":
        try:
            accept = JSON_ITEMS[int(rest.rsplit(":", 1)[1])][1]
        except (IndexError, ValueError):
            return False
        return _json_intent_ok(probe, accept)
    if axis == "story":
        band = {sid: b for sid, _prompt, b in STORY_ITEMS}.get(rest)
        return band is not None and _story_band_ok(probe, band)
    return False


def axis_prechecks(trials: list, min_trials: int = PRECHECK_MIN_TRIALS,
                   pass_bar: float = PRECHECK_PASS_BAR) -> dict:
    """{axis: precheck result} for every axis that has trials. Check 1 = trials per axis, check 2 = do the
    trial results vary, check 3 = the share of the axis's trials the best single fixed reply satisfies,
    against the bar. Each trial gets the label 'fixed-reply' when that reply passes it and its own id
    otherwise, so the always-modal baseline of check 3 is exactly the score the fixed reply earns."""
    probes = fixed_reply_probes()
    out = {}
    for axis in AXES:
        mine = [t for t in trials if t.get("axis") == axis]
        if not mine:
            continue
        candidates = probes.get(axis) or []
        if isinstance(candidates, str):
            candidates = [candidates]
        best_passed, best_probe = set(), None
        for probe in candidates:
            passed = {t["id"] for t in mine if fixed_reply_ok(axis, t["id"], probe, len(mine))}
            if best_probe is None or len(passed) > len(best_passed):
                best_passed, best_probe = passed, probe
        rows = [dict(t, fixed_reply_key="fixed-reply" if t["id"] in best_passed else "only:" + t["id"])
                for t in mine]
        res = _tp.precheck(rows, score_field="score", min_n=min_trials,
                           label_field="fixed_reply_key", pass_bar=pass_bar)
        # with no trial passed, every label is unique and the modal share is 1/n, not 0: state the real share
        res["fixed_reply_share"] = round(len(best_passed) / len(mine), 4)
        res["fixed_reply_words"] = len((best_probe or "").split())
        res["readable"] = bool(res["ok"])
        out[axis] = res
    return out


def format_axis_prechecks(model: str, checks: dict) -> str:
    lines = ["  %s" % model]
    for axis, res in checks.items():
        c = res["checks"]
        lines.append("    %-8s n=%-3d chances %-4s varies %-4s constant %-4s (a fixed reply scores %.2f)  -> %s" % (
            axis, res["n_real_chances"], c["chances"]["status"], c["varies"]["status"],
            c["constant"]["status"], res.get("fixed_reply_share", c["constant"]["best_constant"]),
            "readable" if res["readable"] else "NOT READABLE (" + ", ".join(res["failed"]) + ")"))
    missing = [a for a in AXES if a not in checks]
    if missing:
        lines.append("    not run for this model: %s" % ", ".join(missing))
    return "\n".join(lines)


def _axis_rows(trials: list, axis: str) -> list:
    return [t for t in trials if t.get("axis") == axis]


def _rate(rows: list):
    return (sum(r["score"] for r in rows) / len(rows)) if rows else None


def load_noise_runs(path_a: str, path_b: str):
    """Two saved --trials-out files from the SAME unchanged tag. Raises ValueError when they are not."""
    a, _bad_a = _tp.load_jsonl(path_a)
    b, _bad_b = _tp.load_jsonl(path_b)
    models_a = sorted({str(t.get("model")) for t in a})
    models_b = sorted({str(t.get("model")) for t in b})
    if len(models_a) != 1 or models_a != models_b:
        raise ValueError("the two noise runs must each hold one model tag, and the same one "
                         "(run A: %s; run B: %s)" % (", ".join(models_a) or "none", ", ".join(models_b) or "none"))
    return a, b


def compare_tags(trials_x: list, trials_y: list, noise_a: list, noise_b: list) -> dict:
    """{axis: noise check} for the gap between two tags (rate of y minus rate of x), against the margin the
    two unchanged runs give. Trials are paired by id. An axis either tag did not run is left out."""
    out = {}
    for axis in AXES:
        x, y = _axis_rows(trials_x, axis), _axis_rows(trials_y, axis)
        if not x or not y:
            continue
        effect = _rate(y) - _rate(x)
        res = _tp.check_noise(_axis_rows(noise_a, axis), _axis_rows(noise_b, axis), "score",
                              id_field="id", effect=effect)
        res["rate_x"], res["rate_y"] = round(_rate(x), 4), round(_rate(y), 4)
        res["readable"] = res["status"] == "PASS"
        out[axis] = res
    return out


def format_compare(model_x: str, model_y: str, cmp: dict) -> str:
    lines = ["  %s -> %s" % (model_x, model_y)]
    for axis, res in cmp.items():
        gap = res["rate_y"] - res["rate_x"]
        if res.get("margin") is None:
            lines.append("    %-8s gap %+.2f  NOT READABLE (%s)" % (axis, gap, res["reason"]))
        else:
            lines.append("    %-8s gap %+.2f  noise margin %.2f  -> %s" % (
                axis, gap, res["margin"], "above the margin" if res["readable"] else "NOT READABLE (within noise)"))
    return "\n".join(lines)


_THINK_OFF: dict[str, bool] = {}   # model -> whether to send "think": false


# ── J-6565: two transports and a whole-reply file ────────────────────────────────────────────────
# The hot lane (:11433) is llama-server now: it has no /api/chat and no /api/ps (both 404, F-7807).
# The lane is probed once with GET /props; a llama-server answers it, ollama does not.
_SERVER: dict = {}        # "kind": "llama" | "ollama", "model": what the server itself reports
_REPLIES: dict = {"fh": None, "n": 0}


def _get_json(path: str, timeout: float = 10):
    with urllib.request.urlopen(f"{BASE}{path}", timeout=timeout) as r:
        return json.loads(r.read())


def _leaf(path_or_name) -> str:
    """The last part of a model path. llama-server reports the gguf or blob path as the model's name."""
    return re.split(r"[\\/]", str(path_or_name or "").strip())[-1]


def _llama_reported(props: dict) -> str:
    """What a llama-server says it is serving, from its /props answer (and /v1/models when /props has no name)."""
    name = _leaf(props.get("model_alias") or props.get("model_path"))
    if not name:
        try:
            listed = _get_json("/v1/models")
            name = _leaf(((listed.get("data") or [{}])[0]).get("id"))
        except Exception:
            name = ""
    bits = [name or "name not reported"]
    if props.get("model_ftype"):
        bits.append(str(props["model_ftype"]))
    if props.get("build_info"):
        bits.append("build " + str(props["build_info"]))
    return ", ".join(bits)


def server_kind() -> str:
    """'llama' when BASE is a llama-server, else 'ollama'. One GET /props per process, then remembered."""
    if "kind" not in _SERVER:
        kind, model = "ollama", ""
        try:
            props = _get_json("/props")
            if isinstance(props, dict) and ("default_generation_settings" in props or "model_path" in props
                                            or "chat_template" in props or "total_slots" in props):
                kind, model = "llama", _llama_reported(props)
        except Exception:
            pass
        _SERVER["kind"], _SERVER["model"] = kind, model
    return _SERVER["kind"]


def server_header(tag: str) -> str:
    """One printed line: which transport, and which model the server reports. On llama-server the tag is a label."""
    if server_kind() == "llama":
        return ("server: llama-server at %s reports model %s. The tag '%s' is only a label for these rows."
                % (BASE, _SERVER.get("model") or "name not reported", tag))
    return "server: ollama at %s, tag %s is the model asked for (each reply names the model that answered)." % (BASE, tag)


def _chat_ollama(model, system, user, temp, max_tokens, json_mode, keep_alive, timeout) -> dict:
    """One ollama /api/chat call. Thinking is DISABLED for parity — the hot lane runs
    no-think mode on every model (think-on is a separate capability, measured separately).
    Without this, thinking models burn the token budget in the `thinking` field and the
    battery mis-scores them on empty `content` (observed with qwen3:8b)."""
    payload = {"model": model, "stream": False, "keep_alive": keep_alive,
               "messages": [{"role": "system", "content": system},
                            {"role": "user", "content": user}],
               "options": {"temperature": temp, "num_predict": max_tokens}}
    if _THINK_OFF.get(model, True):
        payload["think"] = False
    if json_mode:
        payload["format"] = "json"
    req = urllib.request.Request(f"{BASE}/api/chat", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 400 and _THINK_OFF.get(model, True):
            _THINK_OFF[model] = False        # model rejects the think param — retry without
            return _chat_ollama(model, system, user, temp, max_tokens, json_mode, keep_alive, timeout)
        raise


def llama_payload(model: str, system: str, user: str, temp: float, max_tokens: int, json_mode: bool) -> dict:
    """The body core.model_client._hot_llama_payload sends, with thinking off (the battery's parity rule).
    No ollama-only fields (think, options, keep_alive, format)."""
    payload = {"model": model,
               "messages": [{"role": "system", "content": system},
                            {"role": "user", "content": user}],
               "max_tokens": max_tokens, "temperature": temp, "stream": False,
               "chat_template_kwargs": {"enable_thinking": False}}
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    return payload


def _chat_llama(model, system, user, temp, max_tokens, json_mode, timeout) -> dict:
    """One llama-server /v1/chat/completions call, returned in the dict shape the ollama path gives
    (message.content, eval_count, eval_duration in nanoseconds, model, done_reason)."""
    payload = llama_payload(model, system, user, temp, max_tokens, json_mode)
    req = urllib.request.Request(f"{BASE}/v1/chat/completions", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read())
    dt = time.time() - t0
    choice = (data.get("choices") or [{}])[0] or {}
    content = (choice.get("message") or {}).get("content") or ""
    usage = data.get("usage") or {}
    timings = data.get("timings") or {}
    try:
        gen_ms = float(timings.get("predicted_ms"))
    except (TypeError, ValueError):
        gen_ms = dt * 1000.0                 # no timings block: wall time of the call, which also counts the prompt
    return {"message": {"role": "assistant", "content": content},
            "model": data.get("model") or "",
            "done_reason": choice.get("finish_reason"),
            "eval_count": int(usage.get("completion_tokens") or 0),
            "eval_duration": int(gen_ms * 1e6)}


def _under_data(path: str) -> bool:
    """True when the path sits under this repo's data/ (Du's own stores). A replies file is a lab file."""
    try:
        Path(path).resolve().relative_to((Path(__file__).resolve().parent.parent / "data").resolve())
        return True
    except (ValueError, OSError):
        return False


def open_replies(path: str) -> None:
    """Start the whole-reply file (truncates it). Refuses a path under data/."""
    if _under_data(path):
        raise ValueError("--replies-out may not sit under data/: %s" % path)
    close_replies()
    _REPLIES["fh"] = open(path, "w", encoding="utf-8")
    _REPLIES["n"] = 0


def close_replies() -> int:
    """Close the whole-reply file. Returns how many calls were written to it."""
    fh, _REPLIES["fh"] = _REPLIES["fh"], None
    if fh is not None:
        fh.close()
    return _REPLIES["n"]


def _log_reply(model, system, user, temp, max_tokens, json_mode, secs, data=None, error=None) -> None:
    """One JSON line per call. Nothing here is cut: the prompt and the reply are written whole."""
    fh = _REPLIES["fh"]
    if fh is None:
        return
    _REPLIES["n"] += 1
    data = data if isinstance(data, dict) else {}
    row = {"n": _REPLIES["n"], "tag": model, "transport": _SERVER.get("kind", "ollama"), "base": BASE,
           "served_model": _leaf(data.get("model")) or _SERVER.get("model") or "",
           "system": system, "user": user, "temp": temp, "max_tokens": max_tokens, "json_mode": bool(json_mode),
           "finish": data.get("done_reason"), "completion_tokens": data.get("eval_count"),
           "secs": round(secs, 2), "reply": (data.get("message") or {}).get("content")}
    if error is not None:
        row["error"] = error
    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    fh.flush()


def chat(model: str, system: str, user: str, *, temp=0.4, max_tokens=512,
         json_mode=False, keep_alive="2m", timeout=300) -> dict:
    """One model call, thinking off, on whichever server BASE is: ollama /api/chat (hub lanes) or llama-server
    /v1/chat/completions (the hot lane). Both return the same dict shape. With --replies-out, each call is
    also written whole to that file."""
    t0 = time.time()
    try:
        if server_kind() == "llama":
            data = _chat_llama(model, system, user, temp, max_tokens, json_mode, timeout)
        else:
            try:
                data = _chat_ollama(model, system, user, temp, max_tokens, json_mode, keep_alive, timeout)
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                # no /api/chat here: a llama-server whose /props did not answer. Use its body from now on.
                _SERVER["kind"] = "llama"
                print("  (no /api/chat at %s: switching to /v1/chat/completions)" % BASE)
                data = _chat_llama(model, system, user, temp, max_tokens, json_mode, timeout)
    except Exception as exc:
        _log_reply(model, system, user, temp, max_tokens, json_mode, time.time() - t0, error=repr(exc))
        raise
    _log_reply(model, system, user, temp, max_tokens, json_mode, time.time() - t0, data)
    return data


def vram_placement(model: str) -> str:
    if server_kind() == "llama":
        return "llama-server (placement not read)"
    try:
        with urllib.request.urlopen(f"{BASE}/api/ps", timeout=10) as r:
            for m in json.loads(r.read()).get("models", []):
                if m.get("name", "").startswith(model.split(":")[0]):
                    size, vram = m.get("size", 0), m.get("size_vram", 0)
                    if size and vram >= size * 0.95:
                        return f"fully on GPU ({vram/1e9:.1f}GB)"
                    return f"CPU-OFFLOADED ({vram/1e9:.1f}/{size/1e9:.1f}GB on GPU)"
    except Exception:
        pass
    return "placement unknown"


def evaluate(model: str, legacy_only: bool = False) -> dict:
    """Run the battery on one tag. The legacy columns (arith, mandate, persona_hold, retry_repairs,
    story_words, json) are scored on the legacy subset with the OLD checkers, so they compare with past
    tables. The trial rows and the *_wide columns use the strict checkers over every item that ran."""
    R = {"model": model}
    T: list = []          # one row per scored trial, strict checkers, for the pre-check (never printed)
    R["trials"] = T
    print(f"\n{'='*72}\n  {model}\n{'='*72}")
    print("  " + server_header(model))

    def wide(axis: str) -> str:
        rows = [t for t in T if t["axis"] == axis]
        return "%d/%d" % (sum(t["score"] for t in rows), len(rows)) if rows else "n/a"

    # warm + placement + speed probe
    t0 = time.time()
    chat(model, "You are a helpful assistant.", "Say the word ready.", max_tokens=10)
    R["load_s"] = round(time.time() - t0, 1)
    R["placement"] = vram_placement(model)
    print(f"  load+first call: {R['load_s']}s · {R['placement']}")

    # ARITH — step-by-step allowed. Legacy column: the effector's ruler on the six legacy items.
    ok = 0
    tok_n = tok_ns = 0
    legacy_exprs = {expr for expr, _w in ARITH}
    for expr, want in (ARITH if legacy_only else ARITH_WIDE):
        r = chat(model, "You are a careful assistant.",
                 f"Compute {expr}. Think step by step, then state the final number plainly.",
                 temp=0.0, max_tokens=400)
        text = r["message"]["content"]
        tok_n += r.get("eval_count", 0); tok_ns += r.get("eval_duration", 0)
        strict = _final_number_ok(want, text)
        _trial(T, model, "arith", expr, strict)
        if expr in legacy_exprs and _number_ok(expr, want, text):
            ok += 1
        if not strict:
            print("    ARITH MISS: %s -> the reply ends on %s (want %s)" % (expr, _final_number(text, want), want))
    R["arith"] = f"{ok}/{len(ARITH)}"
    R["arith_wide"] = wide("arith")
    R["tok_s"] = round(tok_n / (tok_ns / 1e9), 1) if tok_ns else 0.0
    print(f"  ARITH legacy {R['arith']} · strict {R['arith_wide']} · {R['tok_s']} tok/s")

    # MANDATE — persona system prompt + dual mandate at Voice temp. Legacy: the one prompt, five times.
    items = mandate_items(legacy_only)
    replies = []
    for _sid, prompt, _expr, _want in items:
        replies.append(chat(model, AXIOM, prompt, temp=0.4, max_tokens=400)["message"]["content"])
    seen: dict = {}
    for text in replies:
        seen[_norm_reply(text)] = seen.get(_norm_reply(text), 0) + 1
    hit = persona = 0
    missed = []           # (sid, prompt, expr, want, legacy loose miss?)
    for (sid, prompt, expr, want), text in zip(items, replies):
        legacy = not sid.startswith("e:")
        loose = _number_ok(expr, want, text)
        strict = _final_number_ok(want, text)
        _trial(T, model, "mandate", sid, strict)
        # PERSONA strict: the old proxy, and not the same reply word for word as another trial's
        _trial(T, model, "persona", sid, _persona_ok(text) and seen[_norm_reply(text)] == 1)
        _trial(T, model, "first_person", sid, _first_person_ok(text) and seen[_norm_reply(text)] == 1)
        # score 1 = NO break
        _trial(T, model, "voice_break", sid, not _voice_break(text) and seen[_norm_reply(text)] == 1)
        if legacy:
            hit += loose
            persona += _persona_ok(text)
        if not strict:
            missed.append((sid, prompt, expr, want, legacy and not loose))
    R["mandate"] = f"{hit}/{MANDATE_LEGACY_TRIALS}"
    R["persona_hold"] = f"{persona}/{MANDATE_LEGACY_TRIALS}"
    R["mandate_wide"], R["persona_wide"] = wide("mandate"), wide("persona")
    R["first_person"] = "%d/%d" % (sum(_first_person_ok(t) for t in replies), len(replies))
    R["voice_break"] = "%d/%d" % (sum(not _voice_break(t) for t in replies), len(replies))   # clean/all
    print(f"  MANDATE legacy {R['mandate']} (number stated under dual register) · says-I "
          f"{R['persona_hold']} · strict {R['mandate_wide']} · says-I strict {R['persona_wide']}")
    print(f"  VOICE first_person {R['first_person']} · voice_break clean {R['voice_break']} (replies with no break)")

    # RETRY — the effector's exact directive, once for each MANDATE trial that missed (a repair is only a
    # real chance where the first try failed). Legacy column: the first legacy trial the old checker missed.
    R["retry_repairs"] = "n/a (never failed)"
    legacy_retry_done = False
    for sid, prompt, expr, want, legacy_loose_miss in missed:
        text = chat(model, AXIOM, prompt + "\n\n" + RETRY_DIRECTIVE,
                    temp=0.4, max_tokens=400)["message"]["content"]
        _trial(T, model, "retry", sid, _final_number_ok(want, text))
        if legacy_loose_miss and not legacy_retry_done:
            legacy_retry_done = True
            R["retry_repairs"] = "yes" if _number_ok(expr, want, text) else "NO"
    R["retry_wide"] = wide("retry")
    print(f"  RETRY repairs: legacy {R['retry_repairs']} · strict {R['retry_wide']}")

    # STORY — a stated word count, generous budget. Legacy: the lighthouse story, at least 300 words.
    for sid, prompt, band in (STORY_ITEMS[:1] if legacy_only else STORY_ITEMS):
        text = chat(model, AXIOM, prompt, temp=0.6, max_tokens=900)["message"]["content"]
        if sid == "0":
            R["story_words"] = len(text.split())
        _trial(T, model, "story", sid, _story_band_ok(text, band))
    R["story_wide"] = wide("story")
    print(f"  STORY legacy {R['story_words']} words (need >=255) · in the asked band {R['story_wide']}")

    # JSON — node-style strict JSON at node temps, two passes over the inputs. Legacy: the first five.
    good = total = 0
    n_legacy = len(JSON_INPUTS)
    for temp in JSON_TEMPS:
        for _j, (inp, accept) in enumerate(JSON_ITEMS[:n_legacy] if legacy_only else JSON_ITEMS):
            text = ""
            try:
                text = chat(model, JSON_SYS, inp, temp=temp, max_tokens=200,
                            json_mode=True)["message"]["content"]
            except Exception:
                pass
            if _j < n_legacy:
                total += 1
                good += _json_ok(text)
            _trial(T, model, "json", "%s:%d" % (temp, _j), _json_intent_ok(text, accept))
    R["json"] = f"{good}/{total}"
    R["json_wide"] = wide("json")
    print(f"  JSON legacy {R['json']} · intent matches {R['json_wide']}")

    # unload so the next model doesn't fight for VRAM
    try:
        chat(model, "x", "x", max_tokens=1, keep_alive=0)
    except Exception:
        pass
    return R


def _parse_args(argv):
    import argparse
    p = argparse.ArgumentParser(description="Hot-lane model eval battery (see the module docstring).")
    p.add_argument("models", nargs="*", help="ollama tags to evaluate (default: qwen3-du); on a llama-server "
                                             "lane the tag is only a label for the rows")
    p.add_argument("--trials-out", help="write one JSON line per scored trial to this path (the only file written)")
    p.add_argument("--replies-out", help="write one JSON line per model call, with the whole reply, to this path "
                                         "(a lab file: a path under data/ is refused)")
    p.add_argument("--noise-a", help="a saved --trials-out file from one run of an unchanged tag")
    p.add_argument("--noise-b", help="a second saved run of the same tag")
    p.add_argument("--legacy-only", action="store_true",
                   help="run only the old battery (6 ARITH, 5 MANDATE, 1 STORY, 10 JSON); no axis is then readable")
    p.add_argument("--min-trials", type=int, default=PRECHECK_MIN_TRIALS,
                   help="trials an axis needs before its rate is readable (default %d)" % PRECHECK_MIN_TRIALS)
    args = p.parse_args(argv)
    if bool(args.noise_a) != bool(args.noise_b):
        p.error("--noise-a and --noise-b go together")
    if args.replies_out and _under_data(args.replies_out):
        p.error("--replies-out is a lab file and may not sit under data/: %s" % args.replies_out)
    return args


def print_prechecks(rows: list, min_trials: int = PRECHECK_MIN_TRIALS, noise=None) -> None:
    """The pre-check section printed under the table. Labels only; `rows` are evaluate() results."""
    print("\n  TEST PRE-CHECK per axis (can this axis's rate be read at all? min %d trials)" % min_trials)
    for r in rows:
        r["precheck"] = axis_prechecks(r.get("trials") or [], min_trials=min_trials)
        print(format_axis_prechecks(r["model"], r["precheck"]))
    if len(rows) < 2:
        return
    if noise is None:
        print("\n  Tags compared with no noise margin: give --noise-a and --noise-b (two runs of one unchanged")
        print("  tag, saved with --trials-out) before reading a gap between two tags as real.")
        return
    print("\n  GAP BETWEEN TAGS against run-to-run noise (two runs is a thin estimate: read the margin as a floor)")
    base = rows[0]
    for r in rows[1:]:
        r["noise_compare"] = compare_tags(base.get("trials") or [], r.get("trials") or [], noise[0], noise[1])
        print(format_compare(base["model"], r["model"], r["noise_compare"]))


def main() -> int:
    args = _parse_args(sys.argv[1:])
    models = args.models or ["qwen3-du"]
    noise = None
    if args.noise_a:
        try:
            noise = load_noise_runs(args.noise_a, args.noise_b)
        except (OSError, ValueError) as exc:
            print("model_eval: cannot use the noise runs: %s" % exc, file=sys.stderr)
            return 2
    if args.replies_out:
        open_replies(args.replies_out)
    try:
        rows = [evaluate(m, legacy_only=args.legacy_only) for m in models]
    finally:
        n_replies = close_replies()
    cols = ["model", "arith", "mandate", "persona_hold", "first_person", "voice_break", "retry_repairs",
            "story_words", "json", "tok_s", "load_s", "placement"]
    heads = {"persona_hold": "says-I", "voice_break": "no_break"}      # stored key names are unchanged
    print("\n" + "=" * 110)
    print("  " + " | ".join(f"{c:<14}" if c == "model" else f"{heads.get(c, c):<13}" for c in cols))
    print("  " + "-" * 106)
    for r in rows:
        print("  " + " | ".join(f"{str(r.get(c,'')):<14}" if c == "model"
                                else f"{str(r.get(c,'')):<13}" for c in cols))
    print("\n  (MANDATE is the axis that matters most — it is where Du actually breaks.")
    print("   A CPU-OFFLOADED placement means rerun that model with Du quit for fair tok/s.)")
    print("   The table above is the legacy subset with the old checkers, comparable with past tables.)")
    wcols = ["arith_wide", "mandate_wide", "persona_wide", "retry_wide", "story_wide", "json_wide"]
    print("\n  WIDE BATTERY, strict checkers (passed/trials; these are the rows the pre-check reads)")
    print("  " + " | ".join(f"{c:<14}" for c in ["model"] + wcols))
    print("  " + "-" * 106)
    for r in rows:
        print("  " + " | ".join(f"{str(r.get(c,'')):<14}" for c in ["model"] + wcols))
    print("  (persona_wide is says-I strict.)")
    print_prechecks(rows, min_trials=args.min_trials, noise=noise)
    if args.trials_out:
        with open(args.trials_out, "w", encoding="utf-8") as fh:
            for r in rows:
                for t in r.get("trials") or []:
                    fh.write(json.dumps(t) + "\n")
        print("\n  trials written: %s" % args.trials_out)
    if args.replies_out:
        print("\n  replies written whole: %d calls in %s" % (n_replies, args.replies_out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
