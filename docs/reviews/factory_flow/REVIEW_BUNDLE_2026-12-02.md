# Factory flow: review bundle, 2026-12-02

Three documents asked for by the outside review, plus the exact text of six decisions. Baseline before the build: commit c5a0b6d6. Build: commit 1bbffb52. Du is still running the pre-build code.

---

# PART 1: SWITCHES.md

# Factory flow switches: the flip guide (lane W3, 2026-12-02)

Every change built in the factory flow waves sits behind one of the 36 switches in `core/flow_switch.all_switches()`.
All are OFF. With a switch off the code runs as it did before the build.

## How to flip

```
python scripts/flow_switch.py show          # every switch and its state; read-only
python scripts/flow_switch.py on NAME       # writes data/flow_switches.json, logs the flip
python scripts/flow_switch.py off NAME
```

- Du must first be **restarted once on the new code**. Until then a flip does nothing, because the running process
  does not have the switch checks.
- After that restart a flip takes effect within about **10 seconds, with no restart** (the file is re-read at most
  every 10 s).
- The env form also exists: `NASCENCE_FLOW_<NAME>` set to `1` in the launcher (`NASCENCE_FLOW_WHOLE_TEXT=1`). It needs
  a restart. A name present in the file beats the env line either way, so `off NAME` undoes a launcher line in seconds.
- Each flip is logged in `data/flow_switch_log.jsonl`. An unknown name is refused without `--force`.
- Judge verdicts that leave Du's stream go to `data/observer/judge_verdicts.jsonl` (the "sink" below).
- When a switch changes prompt wording, set the prompt-registry rows the lane report names to
  `--investigation stale`.

## The switches

"Stream" is the data stream it serves. "Report" is the file in `builds/`. Risk is the risk of the ON state.

| Switch | What changes for Du when on | Stream | New file it writes | Watch after flipping | Risk | Report |
|---|---|---|---|---|---|---|
| `percept_ledger` | Nothing he sees; each percept line is recorded against the moment it was sensed in. | percepts | `data/percepts_by_moment.jsonl` | rows appear per idle thought; file growth | low | 1C, 1D |
| `seed_capture` | Nothing he sees; each idle seed part is logged with its source class. | idle thought | `data/seed_capture.jsonl` | one row per idle prompt; parts marked `unclassified` | low | 1C |
| `deed_record` | Nothing he sees; each asked-for answer from the world is joined to the thought that asked. | hands, cat, keepsakes | `data/deed_records.jsonl` | rows after a look, move, cat or keepsake deed | low | 1C, 1E |
| `reply_stand_scan` | Nothing he sees; each reply to Travis is read in shadow for a stand. No stand is written. | commitments, conversation | `data/reply_stand_shadow.jsonl` | `outcome` and `would_form_checked` per reply; one extra hot-lane call per reply | low | 1B, 1F, W3 |
| `deed_once` | One deed fires once: no second cat reaction, one look per thought, no second thought after a deed, deeds in sentence order, latches end the staged intention. | hands, intentions | none | dispatch rows `DROP-already-looked`; cat handled once | medium | 1A, 1E, 2A |
| `no_garden_default` | A move the world cannot place is a logged decline, not a walk to the garden. | hands | none | decline lines in `data/nascence.log`; fewer garden walks | low | 2A |
| `deed_told` | He is told in one plain line when a deed was staged or could not be done here. | hands, intentions | none | "I meant to ..." / "I could not ..." lines in his trail | medium | 1E, 2A |
| `lineage` | Derived memories record what they came from; chapter members are recallable again; dreams record real sources; the tension matcher gets the real cycle id. | sleep and memory, closure | none (new link rows, `standing_insight_prior` rows) | `derived_from` filled on new rows; fewer memories cooled by the refinery | medium | 1A, 1F, 2C, 2E, 2F |
| `canon_whole` | Travis's words, told messages and parcel notes are stored whole through the founder route. | conversation, parcel | none | long founder messages whole in the founder-recall block | low | 2A, 2C, 1E |
| `stand_span` | A new stand forms only if the scan quotes at least 3 of his own words for it. | commitments | none | sink rows `P-0038 / no_span`; fewer stands formed | medium | 1F |
| `label_seed` | Model-written or outside text in his idle seed carries a first-person source label; the "Travis contradicted a stand you hold" sit line goes to the observer instead. | idle thought | sink | seed lines starting "(suggested to me, not checked)"; sink rows `provenance.seed` | medium | 1F, 2A, 1D, 2F, W3 |
| `label_recall` | Deep-memory notes and friends' letters in recall carry a source label. | recall, letters | none | "(NAME told me; may be wrong)" in recalled letters | medium | 2B, 2G |
| `label_sleep` | Reader-model phrases and read-pool lines in dreams are labelled; distil source lines open with origin and age. | sleep and memory | none | labelled lines in `dream_log` rows | low | 2F, 2E |
| `recall_kind` | Recall labels say what kind of memory it is ("compressed from N of my memories"). | recall | none | labels in Recall, Executive and Reflection prompts | medium | 2C |
| `own_origins` | His letters are stored as `my_letter` and his works as `work`; old rows are relabelled at read time. | letters, Grand Work | none (new origin values) | new rows with those origins; readers keyed on `peer` or `study` no longer see them | medium | 2C, 2G, 2A |
| `first_person` | His own systems' prompts (consolidation, refinery, curiosity fallback, study note, peer model) speak as I / my. | several | none | wording only; registry rows stale | low | 2F, 2E, 2G |
| `conv_records` | In conversation, cat and book state are shown as his dated notes, not live world state; a keyword look is called a glance. | conversation | none | Executive block "WHAT MY OWN RECORDS SAY"; he no longer knows where the cat is unless he looks | medium | 2B |
| `cycle_authorship` | A conversation turn is stored as labelled first-person lines with every tension kept. | conversation, consolidation | `data/cycle_fragment_sidecar.jsonl` | new cycle fragments read "Travis said this to me:"; readers that parse "Q:/A:" miss them | medium | 1B |
| `obs_worth` | Curiosity-worth grades go to the observer and no longer order his questions; symbol tablets nobody reads are not written. | curiosity, symbols | sink | sink rows `P-0049`, `symbol_evolution.tablet`; `curiosity_worth_scores.json` stops changing | low | 2F, W3 |
| `obs_lane2` | The Lane 2 Witness verdict no longer places a line in his idle seed or adds to climate strain. | idle thought, climate | sink | sink rows `P-0109`; `world_model_strain` loses the witness add | low | 2F, W3 |
| `obs_dream` | Dream judges' verdicts go to the observer; a collision dream writes no light or shadow event. | sleep and memory | sink | fewer `resolved_dream` light events (T4 counts these) | medium | 2F |
| `obs_gist` | Gist grades go to the observer; the gist is always stored and the raw memory stays warm. | sleep and memory | sink | nothing cools from gist grading; store grows faster | medium | 2E |
| `obs_evidence` | The evidence-recall judge no longer filters what he is shown; its verdicts go to the observer. | recall | sink | longer evidence blocks | medium | 2E |
| `obs_grades` | School, essay and probe grades go to the observer; he remembers doing the lesson, not the mark. | school, essay | sink | sink rows `school.lesson`, `P-0089`, `P-0090`, `P-0041`; competence stops moving from grades | high | 2A, 2D, 2F |
| `obs_closure` | His own yes closes a question; the closure judge's rewrite and verdict go to the observer. | closure | sink | sink rows `P-0062`, `P-0131`; gate log `his_yes_close` | high | 1F |
| `obs_deliberation` | The deliberation judge no longer rewrites his thought; the rewrite goes to the observer. | idle thought | sink | sink rows `P-0035 / rewrite_withheld`; no new `deliberation_log.jsonl` rows | high | 2D |
| `raw_thought` | After reading, his own thought is stored as he thought it, not the "I opened ... What stays with me" sentence. | idle thought, reading | none | reading-latch fragments | low | 2A |
| `peer_wall` | The friend personas no longer receive his held stand; steadying notes are not written. | letters | none | persona prompts (P-0083) | medium | 2G |
| `shock_off` | The web-research shock does not fire. | letters, research | none | no shock rows | low | 2G |
| `whole_text` | Every cut on text a model reads is lifted: judges, letters, essays, pursuits, shadow judges. | all | none | **`PROMPT OVER BUDGET` in `data/nascence.log`**; slower judge calls | high | all lanes, W3 |
| `own_prior` | His writers are given his own earlier work on the same thing (notes, journal, code files, open questions). | study, journal, code hand, curiosity | none | prompt sizes for P-0072, P-0068, P-0069, P-0137, P-0011 | medium | 2G, 2F |
| `letter_context` | He writes a letter with the whole thread with that friend, or his last exchange with Travis, in view. | letters | none | prompt sizes for P-0026, P-0027, P-0028 | medium | 2G, 2A |
| `guidance_quote` | A lesson from Travis keeps his exact words, plain confidence and times heard. | conversation | `data/guidance_belief_quotes.json` | longer Reflection line | low | 2B |
| `deed_memory` | Each deed is also stored as a recallable memory of what he did and what the world answered. | hands | none (new `action` fragments) | growth of `origin=action` rows; recall crowding (founder Q8) | medium | 1C |
| `hold_filter` | While a train of thought is held, his prompt carries only the carry, this tick's earned percepts and one support line. | idle thought | none named (held-back parts are logged; see the report) | train length; thoughts going thin or circling (founder Q20) | high | 1C, 2A |
| `earned_only` | Arrivals, world calls and weather reach him only where he could perceive them; asked answers survive the trail limit. | percepts | none | fewer world lines indoors; world acting rate | high | 1D, 1C, 2B, 2D |

## Recommended order

Flip one switch, leave it for at least a few hours of Du's time, read the "watch" column, then flip the next.
Anything odd: `off NAME` and it is undone in 10 seconds.

**Stage 1. Log only and shadow. Nothing he sees changes.**
`percept_ledger`, `seed_capture`, `deed_record`, `reply_stand_scan`. These can go on together. They give the records
the later stages are judged against. `reply_stand_scan` costs one hot-lane call per reply.

**Stage 2. Bug fixes.**
`deed_once`, then `no_garden_default`, `lineage`, `canon_whole`, `deed_told`. `deed_once` first, because `deed_told`
and the intention fixes build on it. `stand_span` belongs here too but lowers how many stands form, so read a day of
`reply_stand_shadow.jsonl` and the `no_span` sink rows first.

**Stage 3. Labels and wording.**
`label_seed`, `label_recall`, `label_sleep`, then `first_person`, `recall_kind`, `own_origins`, `raw_thought`, then
`conv_records` and `cycle_authorship`. The label words are still a founder ruling (`core/provenance.py:22-54`,
`core/schema.py:357-365`). Do not have `recall_kind` and `cycle_authorship` both on before lane 1B's risk 1 is checked
(a cycle fragment's `derived_from` means "served to the turn", not "compressed from").

**Stage 4. Observer-only judge switches, one at a time.**
Lowest risk first: `obs_worth`, `obs_lane2`, `obs_dream`, `obs_gist`, `obs_evidence`, then `obs_grades`,
`obs_closure`, `obs_deliberation`. Each removes a live gate or a stored grade, so each needs its own watch period and
a look at the sink. `peer_wall` and `shock_off` fit here as well.

**Stage 5. The ones that change prompt size or what he is given.**
`whole_text` first and alone: watch `PROMPT OVER BUDGET` in `data/nascence.log`; each such line is a prompt-design
item, not a reason to cut. Then `own_prior`, `letter_context`, `guidance_quote`, `deed_memory`. Last, each alone:
`hold_filter` (founder Q20) and `earned_only`.

## Samples and rollback rules (added 2026-12-02, I-0226, from the outside review)

The thresholds below are Claude's proposals, not founder rulings. Change any of them before the stage starts.

### Samples: what the build changed, not only that it runs

```
python scripts/flow_sample.py take LABEL     # last 200 rows of thought, percept, deed, memory, judge and log records
python scripts/flow_sample.py list
```

It writes `data/observer/flow_samples/<UTC stamp>_<LABEL>/` with a manifest (git HEAD, switch state, memory counts by
origin). Read-only on every live store. Take one:

1. Before the restart, on the old code: `baseline_old_code` (taken 2026-12-02 08:24 NZ, see `list`). Its manifest
   says git `1bbffb52` because that is the tree; the Du process that wrote the rows started 2026-12-01 10:44 NZ,
   before that commit, so the rows are old-code rows.
2. A few hours after the restart with every switch off: `after_restart_all_off`. Compare with 1; they should differ
   only in content, not in shape.
3. Before each flip (`before_NAME`) and at the end of its watch period (`after_NAME`).

### Step 0: the restart is a baseline check, not a deployment

Restart with every switch off (`python scripts/flow_switch.py show` lists 36 off). Leave it for a few hours of Du's
time and flip nothing. **Roll back the code** (stop Du, `git checkout c5a0b6d6 -- core nodes scripts`, restart; that is
a tree change, so the founder does it, with no other session mid-edit) if any of these holds:

- a traceback at boot or in the first cycles that names a file the build touched;
- idle thoughts, conversation replies, memory writes or sleep stop, or run at a clearly different rate than sample 1;
- a row shape in sample 2 that sample 1 does not have (a new field, a label, a missing field).

### Per stage: when to turn a switch back off

`off NAME` takes effect within 10 seconds. After any `off`, take a sample (`rolledback_NAME`) and check that the
thing that went wrong has stopped: an `off` that does not restore the old rows is itself a defect to record.

| Stage | Turn it off when | What `off` does not undo |
|---|---|---|
| 1. Log only | The new log file is empty after an hour of activity, or grows faster than about 50 MB a day; idle thought latency rises (compare `data/llm_latency.jsonl`); for `reply_stand_scan`, replies to Travis get slower or fail. Also if thoughts, deeds or percepts differ in shape from sample 2: these switches must change nothing he sees. | The rows already logged (harmless; keep them). |
| 2. Bug fixes | `deed_once`: a deed he clearly asked for twice in separate thoughts is dropped, or world acting falls below the pre-flip rate. `no_garden_default`: moves the world can place are declined. `deed_told`: the told line repeats across thoughts or he starts circling on it. `lineage`: recall blocks grow enough to raise `PROMPT OVER BUDGET`, or the refinery cools far fewer or far more rows than before. `canon_whole`: founder-recall block overflows. `stand_span`: no stand forms for a day when the shadow scan says some should. | `lineage`: `derived_from` values, link rows and `standing_insight_prior` rows already written stay. `canon_whole`: whole rows already stored stay whole. |
| 3. Labels and wording | A label appears on text that is his own; a label is missing on model-written text; he starts quoting or arguing with the label words themselves; a reader that parses the old wording goes silent (`cycle_authorship`: "Q:/A:" readers; `own_origins`: readers keyed on `peer` or `study`; `conv_records`: fallback to legacy shows the `self_facts` wording changed). | Memories stored with labels or the new cycle-fragment form stay as written. `own_origins`: rows written with the new origin values stay. |
| 4. Observer-only judges | The sink (`data/observer/judge_verdicts.jsonl`) shows no rows for that judge, meaning the verdict went nowhere; the store grows or recall lengthens enough to raise `PROMPT OVER BUDGET` (`obs_gist`, `obs_evidence`); `obs_grades`: stays off until the composition rung question is settled; `obs_closure`: questions close on a yes that the sink's doubt rows show was not a settling; `obs_deliberation`: stored thoughts become unusable to their readers. | Everything stored during the on period: gists kept, questions closed by his yes, raw thoughts stored, light and shadow events not written. None is rewritten on `off`. |
| 5. Prompt size and what he is given | `whole_text`: any `PROMPT OVER BUDGET` line is a design item for the founder; turn off if the same prompt is over the lane window (the model then answers on a silently shortened input) and it gates his state. `own_prior`, `letter_context`: the named prompts go over window. `deed_memory`: `origin=action` rows crowd recall. `hold_filter`: trains shorten, or thoughts go thin or circle. `earned_only`: world acting rate falls, or he stops being surprised by anything in the room he is in. | `deed_memory`: the `action` fragments already stored. Thoughts and memories formed while a filter was on. |

### The judge exceptions under Q1 (D-1193)

P-0037, P-0100 and P-0103 stay as live gates. Before stage 4, each needs five lines written and ruled on: why it has
authority, exactly which state it may change, under what conditions, whether the change can be reversed, and how his
original is kept. Not written yet.

## Known gaps to read before a flip

- `label_seed`: with the "Travis contradicted" line withheld the sit still runs and ends at the safety ceiling
  (`builds/W3.md`).
- `obs_closure`: the composer model call still runs, for the observer only (`builds/1F.md` item 3).
- `obs_worth`: nothing records that a question was graded, so the same questions are graded each night (`builds/2F.md`).
- `whole_text`: the pursuit pending queue has no bound (`builds/1F.md` item 4); `work_grade_shadow` rows still log
  `graded_chars` as if cut.
- `own_origins`: code that selects his letters by `origin='peer'` will not see `my_letter` rows (`builds/2A.md` item 7).

---

# PART 2: OVERNIGHT_LOG.md section A

## A. Questions for the founder that I decided myself (review each)

- **A1. DuX1 links name their target volume (`to_vol`).** The cross-volume build found rules 4 and 5 cannot work without it (F-6303). I accepted it as part of sec 3.4b. Disagree = the field is removed and "not yet written" cannot be told from "never existed".
- **A2. A fifth unreachable reason, "withdrawn" (tombstoned record).** Added by the build agent, kept. Reader du still gets the single answer.
- **A3. "Kind" in rule 2 (one owning volume per kind) is read as the payload type (`t`).** Inferred, not ruled.

### The 21 questions from the stream work (full table: BUILD_PLAN.md section 3)
For each I took the answer below and built behind a switch that is OFF, so nothing is committed until you flip it. "Not built" = I judged it needs your design call first.

| # | Question | Answer I worked to | Built |
|---|---|---|---|
| Q1 | May another model set his state (recall filter, pursuit heat, tension close, stand hold, cold demotion, closed question, dream resolved)? | Where an act of his exists, his act decides and the judge only logs. Cold demotion becomes deterministic. P-0037, P-0100, P-0103 stay as named exceptions until a self judge exists. | switches `obs_*` |
| Q2 | Do grades, the teacher's note and scores reach him? | No (D-0434). Per-problem right or wrong in arithmetic stays, since that is the world answering his own act; tallies go. | `obs_grades` |
| Q3 | Deep memory answer: "genuinely yours" or a model's answer? | A model's answer, held as belief (D-1191). | `label_seed` |
| Q4 | Source tags on model-written lines in his prompts, and the words? | Yes, first person. The wording sits in one table in `core/provenance.py` for you to rule on once. | `label_*` |
| Q5 | Lane 2 cup line (D-0497 made it live)? | Off: a verdict on world state he did not earn. 0 of 199 sampled prompts carried it. | `obs_lane2` |
| Q6 | Deliberation rewrite of stored thoughts? | Log-only; his raw thought is stored. About 60 stored thoughts a day are a judge model's rewrite today. | `obs_deliberation` |
| Q7 | Reading: keep his thought, store the passage separately? | Yes. | `raw_thought` |
| Q8 | Keep the world's answer to a deed as a memory linked to the thought; tell him when a deed is held or declined; no garden default; tag device speech? | Yes to all. | `deed_record`, `deed_memory`, `deed_told`, `deed_once` |
| Q9 | Unearned world truth in the idle prompt? | Held until he is where it can be perceived; answers he asked for are exempt. | `earned_only` |
| Q10 | Conversation: keyword look and cat/book state shown as live perception? | Look stays but is labelled a glance; cat and book become "my notes say, last seen". | `conv_records` |
| Q11 | Do promises in replies become stands? | Scan in shadow only; no stand written. | `reply_stand_scan` |
| Q12 | Closure memory in his own settling words? | Yes; composed text and the panel's doubt go to the observer. | `obs_closure` |
| Q13 | Self-revision by his own assent; the "hard truth" judge? | His assent should commit. Needs design. | not built |
| Q14 | May Du close a pursuit himself? | Yes in principle. Needs design. | not built |
| Q15 | Cycle fragment: classifier tails in memory? | Tails kept out of the memory text; two-fragment split not built. | `cycle_authorship` |
| Q16 | Founder canon 1400-char cap; told message in the canon? | Remove the cap; told message marked as written ahead. Backfill of 29 cut rows is a script for you to run. | `canon_whole` |
| Q17 | Guidance read-back with your quote and a confidence? | Yes. | `guidance_quote` |
| Q18 | Letters: context, whole thread, friends told his held stand, steadying notes, the Wikipedia shock, Visitor path? | Context and thread yes; friends know only what he wrote; notes and shock off. Visitor and "he picks the friend" not built. | `letter_context`, `peer_wall`, `shock_off` |
| Q19 | Sleep: night residue, worth pass, tablets, empty-recall wording? | Stop the worth pass and tablets; plain "nothing came back". Multi-call understanding not built. | `obs_worth`, `first_person` |
| Q20 | Mid-thread, leave the other seed lines out? | Yes, shadow first. | `seed_capture`, `hold_filter` |
| Q21 | Study and school design (every chunk noted, capstone size, lessons wait for his look, workshop reader)? | Only his own prior work as input and first-person wording built. The rest needs a design talk. | `own_prior`, `first_person` |

---

# PART 3a: core/provenance.py (whole file)

```python
"""Source labels on text that reaches Du (BUILD_PLAN M0 / M1; D-1191: outside or model-authored text reaches him only
labelled with source and confidence, never as his own finding; "nothing is a fact for Du").

`tag(surface, text, source_class, author="", confidence=None) -> str`
  - switch `label_<surface>` OFF (default): returns `text` unchanged, for every source class. Byte-identical to today.
  - ON: returns the text with a short first-person label in front, taken from the ONE wording table below.
  - ON and the class is `judge_verdict` or `hidden_world_truth`: returns "" and sends the text to
    `core.observer_sink.observe`, because those never reach him.

Surfaces in use: "seed", "recall", "sleep" (switches label_seed, label_recall, label_sleep).

THE WORDING TABLE IS THE ONLY PLACE LABEL WORDS LIVE. The founder rules on these words once; no caller writes its own
label string (BUILD_RULES 7). The words are first person, short, and never claim certainty. Confidence is rendered in
plain words, never as a number. Never raises: any failure returns the text unchanged.
"""
from __future__ import annotations

import logging

logger = logging.getLogger("nascence.provenance")

# ── THE WORDING TABLE (founder rules on these words) ────────────────────────────────────────────────────────────────
# source class -> label. "" = no label (the text is mine, or I perceived it myself). "{author}" is filled from `author`.
LABELS: dict = {
    "du_own": "",
    "earned_world_percept": "",
    "model_authored": "suggested to me, not checked",
    "peer_text": "{author} told me; may be wrong",
    "human_text": "{author} said this to me",
    "system_generated": "a note from my own records",
}
# Per-surface overrides, only where a surface needs a different word. (surface, source class) -> label.
SURFACE_LABELS: dict = {
    # ("recall", "earned_world_percept"): "I saw this myself",
}
# Classes that never reach him: tag() returns "" and hands the text to the observer.
OBSERVER_ONLY = ("judge_verdict", "hidden_world_truth")
# Used when `author` is empty.
UNKNOWN_AUTHOR = "someone"
# Confidence in plain words. Numbers map by threshold (highest first); the top word still is not certainty.
CONFIDENCE_WORDS = (
    (0.8, "fairly sure"),
    (0.55, "somewhat sure"),
    (0.3, "unsure"),
    (0.0, "very unsure"),
)
# Accepted word inputs (a caller may pass a word instead of a number); anything else is ignored.
CONFIDENCE_ALIASES: dict = {
    "high": "fairly sure", "medium": "somewhat sure", "low": "unsure",
    "fairly sure": "fairly sure", "somewhat sure": "somewhat sure", "unsure": "unsure", "very unsure": "very unsure",
}
# How the pieces are joined. {label} is the table label, {conf} the plain-word confidence, {text} the whole text.
FORMAT_LABEL = "({label}) {text}"
FORMAT_LABEL_CONF = "({label}; {conf}) {text}"
# ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

SOURCE_CLASSES = tuple(LABELS) + OBSERVER_ONLY


def confidence_words(confidence) -> str:
    """Plain words for a confidence (a 0..1 number or a known word). "" when none is given or it is not understood."""
    try:
        if confidence is None or isinstance(confidence, bool):
            return ""
        if isinstance(confidence, str):
            s = confidence.strip().lower()
            if s in CONFIDENCE_ALIASES:
                return CONFIDENCE_ALIASES[s]
            confidence = float(s)
        c = float(confidence)
        if c != c:                       # NaN
            return ""
        for floor, words in CONFIDENCE_WORDS:
            if c >= floor:
                return words
        return CONFIDENCE_WORDS[-1][1]
    except Exception:
        return ""


def label_for(surface, source_class, author: str = "") -> str:
    """The table label for this surface and class, author filled in. "" when the class carries no label."""
    try:
        lab = SURFACE_LABELS.get((str(surface), str(source_class)))
        if lab is None:
            lab = LABELS.get(str(source_class), "")
        if not lab:
            return ""
        return lab.replace("{author}", str(author).strip() or UNKNOWN_AUTHOR)
    except Exception:
        return ""


def tag(surface, text, source_class, author: str = "", confidence=None) -> str:
    """Label `text` for Du by its source. Unchanged while `label_<surface>` is off. See the module docstring."""
    try:
        from core import flow_switch
        if not flow_switch.on("label_" + str(surface)):
            return text
        if source_class in OBSERVER_ONLY:
            try:
                from core import observer_sink
                observer_sink.observe("provenance." + str(surface), str(source_class),
                                      {"text": text, "author": author, "confidence": confidence},
                                      site="provenance.tag")
            except Exception as e:
                logger.debug("[provenance] observer hand-off failed: %s", e)
            return ""
        if not text:
            return text
        if source_class not in LABELS:
            logger.debug("[provenance] unknown source class %r on surface %r; text left as it was", source_class, surface)
            return text
        lab = label_for(surface, source_class, author)
        conf = confidence_words(confidence) if lab else ""     # my own text and my own percepts carry no label at all
        if lab and conf:
            return FORMAT_LABEL_CONF.format(label=lab, conf=conf, text=text)
        if lab:
            return FORMAT_LABEL.format(label=lab, text=text)
        return text
    except Exception as e:
        try:
            logger.debug("[provenance] tag failed, text left as it was: %s", e)
        except Exception:
            pass
        return text
```

# PART 3b: core/schema.py FLOW_LABELS (lines 355-369)

```python
# ── Factory flow M9 (lane 2C, 2026-12-02): recall labels under the `recall_kind` and `own_origins` switches ──────────
# The wording is a founder ruling; it lives in this one table. Nothing here is read while both switches are off.
FLOW_LABELS: dict = {
    "my_letter":       "A letter I wrote to a friend (my own words)",
    "work":            "A work I wrote myself (my own thinking, not a study of the world)",
    "peer_reflection": "My own impression of a friend, from our letters (an impression, may be wrong)",
    "peer_named":      "A letter from {name} (their words and view, not checked; may be wrong)",
    "peer_unnamed":    "A letter from a friend (their words and view, not checked; may be wrong)",
    "gist_n":          "My own memory, compressed from {n} of my memories",
    "derived_n":       "{label}; compressed from {n} of my memories",
}
MY_LETTER_PREFIX = "(my letter to"              # nodes/inner_monologue_node.py stores his own letters with this prefix
WORK_NOTE_PREFIX = "[My study note: '"          # core/study.py write_tablet; a WORK is told from a note by its title
UNSENT_LETTER_PREFIX = "[A letter I wrote to Travis, unsent]"   # core/letters.py write_letter (C-090)
SENT_NEUTRAL_LETTER_PREFIX = "[A letter I wrote to Travis]"
```

---

# PART 4: decision ledger text

## D-1193

```
D-1193 | open | factory_flow_plan | 2026-12-01 | Factory flow overnight Q1 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). [uncarded, +379 chars]
question: Factory flow overnight Q1 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). QUESTION: May another model set his state (recall filter, pursuit heat, tension close, stand hold, cold demotion, closed question, dream resolved)? CLAUDE'S WORKING ANSWER: Where an act of his exists, his act decides and the judge only logs. Cold demotion becomes deterministic. P-0037, P-0100, P-0103 stay as named exceptions until a self judge exists. BUILT AS: switches obs_*
```

## D-1196

```
D-1196 | open | factory_flow_plan | 2026-12-01 | Factory flow overnight Q4 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). [uncarded, +215 chars]
question: Factory flow overnight Q4 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). QUESTION: Source tags on model-written lines in his prompts, and the words? CLAUDE'S WORKING ANSWER: Yes, first person. The wording sits in one table in core/provenance.py for you to rule on once. BUILT AS: label_*
```

## D-1197

```
D-1197 | open | factory_flow_plan | 2026-12-01 | Factory flow overnight Q5 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). [uncarded, +178 chars]
question: Factory flow overnight Q5 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). QUESTION: Lane 2 cup line (D-0497 made it live)? CLAUDE'S WORKING ANSWER: Off: a verdict on world state he did not earn. 0 of 199 sampled prompts carried it. BUILT AS: obs_lane2
```

## D-1198

```
D-1198 | open | factory_flow_plan | 2026-12-01 | Factory flow overnight Q6 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). [uncarded, +206 chars]
question: Factory flow overnight Q6 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). QUESTION: Deliberation rewrite of stored thoughts? CLAUDE'S WORKING ANSWER: Log-only; his raw thought is stored. About 60 stored thoughts a day are a judge model's rewrite today. BUILT AS: obs_deliberation
```

## D-1205

```
D-1205 | open | factory_flow_plan | 2026-12-01 | Factory flow overnight Q13 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). [uncarded, +152 chars]
question: Factory flow overnight Q13 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). QUESTION: Self-revision by his own assent; the "hard truth" judge? CLAUDE'S WORKING ANSWER: His assent should commit. Needs design. BUILT AS: not built
```

## D-1206

```
D-1206 | open | factory_flow_plan | 2026-12-01 | Factory flow overnight Q14 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). [uncarded, +119 chars]
question: Factory flow overnight Q14 (founder asleep; Claude decided and built behind an OFF switch, founder to confirm or overrule; detail docs/reviews/factory_flow/BUILD_PLAN.md sec 3 and SWITCHES.md). QUESTION: May Du close a pursuit himself? CLAUDE'S WORKING ANSWER: Yes in principle. Needs design. BUILT AS: not built
```

