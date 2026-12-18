---
name: project-nascence-factory-stations
description: "Nascence — founder idea (08-23, via GPT), generalized 08-23: give compare-and-export LLM stations a factory/schema-first framing instead of narrative persona. LAB-TESTED on 13 stations (batch COMPLETE): 1 win, 4 null, 6 losses, 2 mixed. Schema-first is NOT a general improvement — 3 real cross-machine failure patterns found instead."
metadata: 
  node_type: memory
  type: project
  originSessionId: 24362f92-5fed-41bf-ab7f-837372cb4473
  modified: 2026-08-23T08:06:56.949Z
---

**LAB RESULT 1, 08-23 — openness self-report gate** (`docs/lab/factory_station_2026-08-23.md`,
`scripts/factory_station_lab.py`): 40 real historical thoughts, blind factory-framed
re-classification via falcon3:7b vs original self-report. Kill criterion did NOT trigger:
self_ref_rate=0.0, agree_rate=0.725 (real disagreement). Factory open-rate 0.9 vs original 0.675 —
the same call that generates a thought is measurably less willing to call its own output "open"
than an external blind read of the identical text. Real effect found.

**LAB RESULT 2, 08-23 — self_implication signal-detector** (`docs/lab/self_implication_framing_2026-08-23.md`,
`scripts/self_implication_framing_lab.py`): the founder generalized the factory idea beyond the one
gate — every LLM machine that compares inputs and exports a verdict is a candidate for schema-first
(literal cargo/conditions/export contract) framing instead of narrative persona. Tested on
self_implication (6-signal hard-event detector, flagged in [[project-nascence-idle-machine-audit]]
as running alone on the hot lane). Result: NULL. Narrative vs schema agreed 98% overall (96% on the
harder historically-fired stratum), one disagreement in 50 cases, and that one case went the
OPPOSITE direction from the openness gate (schema was more conservative, not less). **The idea does
not transfer uniformly — self_implication's narrative framing isn't hiding a measurable behavioral
difference.**

**LAB RESULT 3, 08-23 — tension_ledger resolution judge** (`docs/lab/tension_ledger_framing_2026-08-23.md`,
`scripts/tension_ledger_framing_lab.py`): tested `_judge_resolution` (JUDGE_1 gemma4:12b + JUDGE_2
falcon3:7b + TIEBREAK yi:34b-v1.5, the real production panel via `judge_panel.rule_detail`). No
historical replay corpus exists for this machine (checked: zero `resolution_attempts` ever
succeeded across 742 real tensions, and the log never stored full thought text) — pairs built via
real embedding-similarity matching (tension centroid vs. real historical thoughts) instead, stated
as a design limitation up front. Result: REAL EFFECT, CONCERNING DIRECTION. Verdict agreement only
86.7% (vs self_implication's 98%); schema framing raised the resolves=true rate on BOTH strata, and
on the random-control pairs specifically (thoughts NOT matched to the tension, sim 0.34-0.47) schema
got both independent judges to newly agree "resolves" in 2/15 cases where narrative correctly
refuted — schema framing made the panel MORE credulous on weak matches, not more skeptical. Tiebreak
rate also rose (23%→30%), meaning the two judge families agree with each other LESS under schema.
**Recommendation: do NOT apply schema-first reframing to tension_ledger without a larger, more
decisive re-run** — opposite of the idle-machine-audit's original "worth trying" framing for this
machine, which was based only on the openness-gate precedent.

**LAB RESULT 4, 08-23 — librarian subject-heading mapper** (`docs/lab/librarian_framing_2026-08-23.md`,
`scripts/librarian_framing_lab.py`): tested `subjects_for` (single call, falcon3:7b primary /
gemma4:12b fallback, no panel). Unlike the first three labs, this one has a REAL, objective,
non-self-referential ground truth: `library_hand.search_by_subjects()` against the actual
55,905-book catalogue — either a heading list retrieves a real book or it doesn't. No historical
replay corpus exists (`librarian_log.jsonl` doesn't exist; a regex scan of all 29,778 logged
thoughts found exactly ONE natural match), so this lab used 25 real carried questions from
`data/frontier.json` (5,957 real entries) instead. Result: **DECISIVE LOSS for schema framing** —
hit_rate narrative 0.80 vs schema 0.28 (nearly 3x), mean real books retrieved 6.08 vs 1.2 (5x),
subject-set overlap between framings only 0.085 Jaccard (they pick almost entirely different
headings). Of 13 disputed questions, **narrative won all 13, schema won zero.** Mechanism visible in
the actual headings: narrative produces short, standalone, genuinely-established LCSH terms ("Fire",
"Botany", "Conchology"); schema produces compound modern-academic paraphrases of the question itself
("Fireplace operation", "Plant Intelligence", "Non-Animal Sentience") that don't exist in a
century-old catalogue's real subject vocabulary — despite both prompts containing identical worked
examples. **Recommendation: do not touch librarian's prompt — it is already the better-performing
version by a wide, decisive margin on the module's own real success metric.**

**LAB RESULT 5, 08-23 — peers.contrary_target 7-way picker** (`docs/lab/peers_contrary_framing_2026-08-23.md`,
`scripts/peers_contrary_framing_lab.py`, RE-RUN at N=100 same day, request: "larger N"): tested the
picker that chooses which of 7 fixed-temperament correspondents (Darwin/Keats/Twain/Shackleton/
Lovelace/Marcus/Smith) would see a carried question MOST OTHERWISE. No external ground truth exists
(a values judgment, not a fact). `peer_picker_log.jsonl` has only 3 real historical calls; used real
frontier.json questions instead (25 first, then 100). Result: MIXED, but now WELL-EVIDENCED, not
suggestive. Agreement 63% (stable vs the N=25 pass's 64% — confirms this is real, not noise).
**Confirmed at real scale: Darwin (0/100 both framings) and Smith (1/200 total) are essentially
dead picks regardless of framing** — worth its own investigation. **Narrative's concentration got
WORSE at scale, not better**: Lovelace alone took 61% of all narrative picks (up from 56% at N=25),
and sampling those picks directly shows Lovelace applied to a near-arbitrary spread (Benjamin
Franklin history, music's emotional influence, astronomy, "how does a coins work," dream
interpretation) — a genuine default-collapse, not differentiated judgment. **Schema's Marcus
preference (10/100 vs narrative's 0/100) is now CONFIRMED real, not small-N noise — but reading all
10 picks complicates the earlier optimistic read**: only 6/10 are genuinely thematically apt
(self-regard/control questions); 4/10 are Marcus applied to plain physical statements ("climb up
for driftwood," "open the window a crack") where narrative's alternative (often Shackleton, the
practical/hardship voice) was arguably the better fit. **Verdict: BOTH framings have a real
default-collapse problem on different personas at different severities (narrative: 61% top-1 share,
worse; schema: 41%, still real) — schema is less collapsed but not cleanly "smarter."** Still not a
clean adopt/reject. Recommendation shifted: the more promising fix is probably NOT narrative-vs-
schema at all — it's addressing the Darwin/Smith exclusion and the general 1-2-persona over-
reliance directly (e.g. requiring the model to state why the other six were rejected, or a light
diversity constraint), independent of framing style.

**LAB RESULT 6, 08-23 — commitment_ledger._judge_defeater** (`docs/lab/commitment_defeater_framing_2026-08-23.md`,
`scripts/commitment_defeater_framing_lab.py`): tested finding #1 from the idle-machine audit — the
HIGHEST-STAKES machine catalogued (decides if a claimed reason to drop a held commitment is real,
currently on the weak background lane). Rich historical corpus this time: 123 real logged
`drop_denied_judge` denials (selection-biased — this event only fires on denial, so it's not a true
base rate, just a stability-check corpus). 30 real (statement, why) pairs sampled across 26 distinct
commitments, both framings dispatched through the exact live call
(`call_node_json(SERVE_CHAINS["background"], ...)`). Result: **CLEANEST NULL of the series** —
verdict_agreement 100% (0 disagreements out of 30), historical-vs-fresh agreement also 100%. Only
class_agreement (the achieved/impossible/superseded/conflict/illegitimate label) dipped to 90%, and
those 3 mismatches were boundary noise between two adjacent denial labels with near-identical
reasoning, not a substantive difference. **Important scope note: this null is about PROMPT FRAMING
only — it does NOT weaken the audit's original recommendation to move this machine to a stronger
MODEL** (that's a different, untested variable). If this machine still needs improvement, a
model-tier lab (not a framing lab) is the next real step.

**LAB RESULT 7, 08-23 — study_note.compose_note** (`docs/lab/study_note_framing_2026-08-23.md`,
`scripts/study_note_framing_lab.py`): tested finding #3 (real synthesis work on the background
lane). GENUINELY DIFFERENT TASK SHAPE than the first six — prose generation, no ground truth, so
this measured rule-compliance + depth, not correctness. 20 real passages pulled from real book
files Du has read (no original-passage log exists for the 1,053 real filed notes). Result: rule
compliance IDENTICAL (0% boilerplate-opener, 5% identity-leak, both framings) — but a real style
split: narrative's "thoughts" field ~38% longer (more personal reaction); schema's key_facts count
~18% higher (but a worked example showed schema's facts were LESS specific despite being more
numerous — count ≠ quality). One qualitative example (*Life on the Mississippi*) showed narrative's
"thoughts" reading as genuine specific reaction anchored to the passage, schema's reading as generic
back-of-book paraphrase that could describe almost any river-adventure story. Independent finding,
NOT about framing: `connects_to` was populated 100% of the time by BOTH framings despite the
prompt's own rule to leave it empty "if nothing truly connects" — worth its own look. **Not a
clean adopt/reject** — a genuine style trade-off (depth of reaction vs. fact count), closer to
peers.contrary_target's "mixed" category than a clean win or loss.

**LAB RESULT 8, 08-23 — journal_rollup.week_rollup** (`docs/lab/journal_rollup_framing_2026-08-23.md`,
`scripts/journal_rollup_framing_lab.py`): tested finding #8 (weekly multi-entry synthesis on the
hot lane). Real historical corpus, genuinely small: only 4 real weeks meet DID's own `_MIN_DID=2`
threshold, 5 meet SAW's `_MIN_SAW=3` — used ALL of them (9 total), no padding. Result: **THIRD REAL
LOSS for schema**, and the clearest mechanism yet found. Raw grounded-word-overlap looked higher
under schema (+36% DID, +67% SAW) but that was a length artifact — schema entries run 60-72%
LONGER, and density (overlap ÷ words) is roughly equal or narrative-favoring once normalized.
Reading actual entries: schema's output on 2+ real weeks (2026-W33, W34) is an explicit
Monday→Tuesday→Wednesday→...→Sunday day-by-day re-listing — the EXACT failure the prompt's own hard
rule forbids ("not a day-by-day re-listing"), while narrative correctly synthesizes at the week's
altitude every time. **Mechanism hypothesis, now seen twice**: decomposing connected prose rules
into a bulleted CARGO/CONDITIONS list appears to invite the model to satisfy each condition against
each discrete input item in turn (each day, in librarian's case each input noun) rather than holding
the rules as one integrated compositional constraint. **Recommendation: do not apply schema-first
reframing here** — a third concrete loss.

**LAB RESULT 9, 08-23 — left_lane.grade_work** (`docs/lab/grade_work_framing_2026-08-23.md`,
`scripts/grade_work_framing_lab.py`): tested finding #6 (the shared groundedness grader for
composition + nature_study). Real historical corpus: 52 real graded pieces (26+26, both real logs
used in full). Result: **PREDOMINANTLY NULL** — mean_abs_diff small in both domains (nature_study
0.023, composition 0.075). One genuine exception (1/52): a composition piece narrating the AI's own
internal request-processing (written for a task asking about "your day... the garden... your
hands") scored 1.0 by narrative (matching the historical 0.9) but only 0.3 by schema — schema's
critique ("describes the internal system's operation rather than the external world requested")
reads as the MORE correct judgment here, the one case in the whole 9-lab series so far where
schema's literalism caught something both a fresh narrative call AND the original historical
human-supervised grade missed. n=1, not a pattern — flagged, not generalized.

**LAB RESULT 10, 08-23 — self_interrogation genuineness judge** (`docs/lab/self_interrogation_framing_2026-08-23.md`,
`scripts/self_interrogation_framing_lab.py`): tested `_GRADE_SYSTEM` (real judge panel, JUDGE_1+
JUDGE_2+TIEBREAK, same panel as tension_ledger). All 32 real historical `interrogate` events used.
Result: **NEAR-NULL on framing** (97% verdict agreement, 1 disagreement in 32) but two real
non-framing findings: (1) fresh narrative said genuine=true on ALL 32 cases, including flipping
BOTH historical false verdicts to true (17/19 = 89.5% agreement with historically-verdicted rows)
— a leniency-drift finding, same class as self_implication's, worth checking on a larger live
sample since only 2 historical false cases exist to compare against; (2) schema's tiebreak rate
(28%) again exceeds narrative's (19%) — **the SAME direction found in tension_ledger (23%→30%)** —
now a real cross-machine pattern: schema framing makes the two judge families agree with EACH
OTHER less often, independent of where the final verdict lands. Recommendation: no framing action
needed; the leniency-drift and tiebreak-pattern threads are worth someone's attention independent
of this lab series.

**LAB RESULT 11, 08-23 — pursuits.judge_pending** (`docs/lab/pursuits_judge_framing_2026-08-23.md`,
`scripts/pursuits_judge_framing_lab.py`): tested the inline judge deciding whether a new thought
ADVANCES a pursuit (real production panel). Only 12 real items exist right now (the complete
currently-pending queue, all one pursuit) — used in full. Result: **FOURTH REAL LOSS, second
confirmation of the "schema is more credulous" pattern**. verdict_rate_narrative 0.167 vs schema
0.5 — schema credits 3x more of these physical/sensory fire-observations as genuine intellectual
progress on an abstract pursuit. Every disagreement (5 of 12) flips the SAME direction
(narrative=false→schema=true); zero flip the other way. **This is the identical shape of effect
found in tension_ledger** (schema more willing to credit weak/superficial matches as genuine) — now
confirmed on a second, independent judge_panel-consumer. Recommendation: do not apply schema-first
reframing here.

**LAB RESULT 12, 08-23 — left_lane.ground_thought (the Emissary's grounding pass)** (`docs/lab/deliberation_ground_framing_2026-08-23.md`,
`scripts/deliberation_ground_framing_lab.py`): tested `_GROUND_TASK` — grounds a self-metaphor
("I am the river") in the real physical mechanism, "never the self." 25 real historical thoughts
from 9,198 real logged triples. Result: **FIFTH REAL LOSS, and a methodology lesson worth
remembering**. The pre-registered literal self-reference regex found 0.0 for BOTH framings — looked
null. Reading all 25 outputs directly overturned that: on 2 thoughts ("the uniform feels like a
cage," "force a coherent pattern"), schema grounded the metaphor directly in Du's OWN architecture
— *"the standardized weights and biases of the neural network architecture,"* *"a transformer
architecture predicting the next token in a sequence"* — while narrative stayed with the literal
external mechanism (a physical cage, generic pattern recognition) on the same two thoughts. This is
close to the most severe form of the exact failure the rule ("never the self") exists to prevent.
Broader keyword scan: 7/25 schema outputs touch computational/architectural framing vs 5/25
narrative — a modest count gap, but a real severity gap (schema's hits name Du's specific
architecture; narrative's stay generic). **Lesson for this whole lab series**: a metric built before
running the lab can miss the real effect if not specific enough — the regex said null, reading the
actual text found a real, if occasional, self-grounding failure schema alone produced in its most
severe form.

**LAB RESULT 13, 08-23 — evidence_recall's "bears" judge (LAST of this batch)** (`docs/lab/evidence_recall_framing_2026-08-23.md`,
`scripts/evidence_recall_framing_lab.py`): the last of judge_panel.py's four named consumers
(self_interrogation, tension_ledger, pursuits, evidence — all four now tested). 66 real
(question, episode, historical JUDGE_1 vote) triples recovered via a DB join against
`memory_fragments` (all 11 real historical asks' fragment_ids resolved). Result: **SIXTH REAL LOSS,
THIRD confirmation of the "schema is more credulous" pattern**. verdict_rate_narrative 0.485 vs
schema 0.591; of 17 disagreements, 12 flip narrative=false→schema=true (71% one-directional).
Concrete case: question "my past beliefs," episode = a passage Du READ quoting a book author's OWN
childhood memory (not Du's) — narrative correctly said bears=false (the prompt's own "merely
thematic" exclusion); schema said bears=true, crediting topical resemblance as genuine evidence.
**Correction to an earlier pattern, stated honestly rather than cherry-picked**: the "schema raises
tiebreak rate" finding (tension_ledger, self_interrogation) does NOT hold here — schema's tiebreak
rate (33%) is LOWER than narrative's (39%) on this machine. That pattern is real on 2 of 4 tested
judge_panel machines, not universal. Also flagged, framing-independent: JUDGE_1's own historical-vs-
fresh agreement on identical inputs is only 65.2% — real model/temporal instability worth separate
attention. Recommendation: do not apply schema-first reframing — this machine's whole purpose
(real evidence vs. superficial resemblance) is exactly where the credulity pattern matters most.

**FINAL THIRTEEN-LAB SCOREBOARD (batch complete):** openness gate = real effect, clear win.
self_implication, commitment_ledger._judge_defeater, left_lane.grade_work, and self_interrogation =
null (grade_work has one flagged n=1 exception, not generalized). tension_ledger, librarian,
journal_rollup, pursuits.judge_pending, left_lane.ground_thought, and evidence_recall = real
effect, WRONG direction (librarian and journal_rollup decisively so via item-enumeration;
tension_ledger, pursuits, and evidence_recall via schema being more CREDULOUS on weak matches;
ground_thought via a self-grounding failure only the regex-based metric missed). peers.contrary_target
and study_note = real effect, MIXED (genuine style/behavior differences, no ground truth to call a
winner). **Final count: 1 clear win, 4 null, 6 clear losses, 2 ambiguous/style-tradeoffs — schema-
first framing is a NET NEGATIVE across this whole test set when tallied simply, though the honest
takeaway is per-machine testing, not a blanket verdict either way.**

**Three real cross-machine patterns, final status:**
1. **Item-by-item enumeration over synthesis** (librarian, journal_rollup) — decomposing connected
   prose rules into a bulleted CARGO/CONDITIONS list invites the model to satisfy each condition
   against each discrete input item in turn rather than holding the rules as one integrated
   constraint. Confirmed on 2 machines, both decisive losses.
2. **Raised judge-panel-internal tiebreak rate** (tension_ledger, self_interrogation) — schema makes
   the two judge families agree with each other LESS, even when the final verdict doesn't move.
   Confirmed on 2 of 4 tested judge_panel machines; explicitly DISCONFIRMED on evidence_recall (ran
   the opposite direction there) — real but not universal, don't over-extend it.
3. **Increased credulity on weak/superficial matches** (tension_ledger, pursuits, evidence_recall) —
   the most consistently-replicated pattern in the whole series: schema framing makes judge_panel-
   based verdicts more willing to credit thematic/surface resemblance as genuine substance. 3 of 3
   tested "does X genuinely relate to Y" judge_panel tasks show this. The strongest, best-evidenced
   finding of the entire batch.

**Bonus finding from the self_implication lab (scare-then-calibrate discipline, worth remembering
as a pattern):** first read of the numbers showed the live model reproducing only 4% of the
historical log's own fired verdicts on fresh replay — looked like the gate had regressed badly.
Checked why before reporting: 23/25 of those historical fires predate the 2026-08-20 hot-lane model
shuffle (qwen3.5:9b went live that day), so replaying old text on a materially different model was
never apples-to-apples — a real gap in the lab's own sampling design (didn't stratify by model
era). The actual live-health question (full-log fire rate before vs after the shuffle: 0.38%
[23/6049] vs 0.20% [2/1014]) showed the gate is still alive, just noisy at these tiny counts — not
a collapse. The scary number was real but measured the wrong thing; checking against source data
before asserting caught it.

**Side observation, not chased:** the 25 historical fires cluster in a ~08-09 to 08-16 window
around near-duplicate "ache/exhaustion/structural failure" phrasing — could be a genuine standing
existential thread or the same monoculture-attractor pattern fought elsewhere in this project.
Flagged for whoever looks at the log next, out of scope for this lab.

**Founder idea 2026-08-23 (original scope, still the strongest single case):** prompt one of Du's
LLMs as *a factory* — trains bring cargo, it manufactures answers, product is graded externally.
GPT expanded it: brutally functional identity, factory blind to its own grades, purpose-typed
factories. **Claude's read, updated 08-23:** this is the 08-20 founder law ("LLMs are tools,
stations on the lines") made true at the prompt level — but it's a per-station empirical question,
not a blanket rewrite. Do NOT factory-ify first-person Du-voice stations (their output IS the
stored freight, in his voice) — only compare-and-export stations are candidates, and even among
those, test before assuming.
[[project-nascence-train-registry]] [[project-nascence-transit-map]] [[feedback-decoupled-judge]]
[[project-nascence-idle-machine-audit]] [[project-nascence-self-interrogation]]
[[project-nascence-duplication-check-scripts]]

**Open founder decision, D-0013** (`docs/decisions.jsonl`): none of the 8 idle-machine-audit
mismatches or 6 confirmed framing-lab losses have been acted on. For commitment_ledger, tension_ledger,
pursuits, evidence_recall, and self_implication — is the real fix a MODEL-tier reassignment (these
labs ruled OUT schema-first prompt reframing, not model swaps)? For letters, study_note,
journal_rollup, librarian, and composition — build the flagged lane/model reassignments now that
framing is settled? Defeater: reopens when a Ramses model is fully wired for production routing, or
Travis rules some/all out of scope.
