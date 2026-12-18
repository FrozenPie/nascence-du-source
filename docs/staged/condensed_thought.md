# Condensed Thought — a thought quantum that is not a paragraph (staged 2026-10-17)

**Status:** PARKED (deferred) by D-1553 (travis, 2026-12-15). The Phase 0 shadow twin is built and switched off (D-1524; see the plan-state block). Began as a DESIGNED draft with nothing built. Comes out of idea I-0095 (promoted to this plan), which came out of
the 2026-10-17 human-thinking research pass (T-0092; `docs/reviews/human_thinking_vs_du_channels_2026-10-17.md`)
and its plan-coverage read (`docs/reviews/thought_channels_plan_coverage_2026-10-17.md`, F-2978): six of the ten
human-vs-Du thought-channel mismatches are already in the works; the three that are NOT are all about the
representational medium of a thought itself, and they are this plan. Founder said draft it (2026-10-17).
**Parent plans:** [dosed_coupling](dosed_coupling.md) (coordinates, never prose; this plan applies that law to the
thought quantum itself and carries its §5 Coupling block), [continuous_stream](../plans/continuous_stream.md)
(the idle producer this plan twins; Rail B/C stay as they are), [closure_law](closure_law.md) (the only write path
a condensed train's terminal gist would ever use), [memory_as_a_service](memory_as_a_service.md) (nothing pushed;
the quantum asks for nothing it does not already get), [thought_cycle_as_manifest_loop](../archive/thought_cycle_as_manifest_loop.md)
(shelved D-0008; its cargo/manifest ontology is the ancestor of this plan's cargo tuple, reused as vocabulary only),
[decoupled_judge_pattern](../plans/decoupled_judge_pattern.md), [measurement_to_action](measurement_to_action.md)
(arm 4's position-free judge J-2052 is the model for this plan's judge).
**Decisions:** D-1553 parks this plan; D-1524 switched the twin off; D-0458..D-0461/D-0471 ruled the Phase 0 build.
D-0434 (no readout) binds every line below. D-0008 (manifest loop shelved) is not reopened by this plan.
**Findings:** F-2973 (inner speech is a minority human mode; Du is 100% expanded prose), F-2974 (human transition
rate vs Du's topic lock), F-2978 (no plan covers the medium), F-2854 (7,156 deliberative pulses / 155 h replace the
raw wording), F-2819 (7,122 idle thoughts written to episodic memory in one week at importance 0.65), F-2850
(254/277 internal cycles rewordings of one question), F-2977 (post-boot body diversity moderate, not collapsed:
the problem is the medium, not Rail C), F-2605 (interrogation fires are closed diagnoses).
**Ledger:** T-0092 · I-0095 · F-2973/F-2974/F-2978 · J-2278 (the founder ruling this plan narrows) · jobs in §8.

```plan-state
stage: deferred
phase: PARKED by D-1553 (travis, 2026-12-15). Phase 0 shadow twin built (J-2281) and switched off: CONDENSED_TWIN=False (D-1524, J-6209)
verified: 2026-12-16
evidence_read: 2026-12-15
gate: revisit (D-1553 defeater) if a later judged read with a second model that passes the 0.85 control bar puts truncation over 0.20, or if a changed twin instruction moves m5 past +10
next: nothing while parked; before any revival fix the seed slice (F-7251) and the judge seat and controls (F-7250, J-6190 briefing)
cluster: 7
```

## Current State — verified 2026-12-16

- **2026-12-16**: J-6234: D-1553 park applied (Claude). Stage deferred; J-6189 and J-6190 closed as moot; scripts/build_antigravity_overview.py no longer says CONDENSED_TWIN=True. Note that scripts/read_condensed_thought.py's default verdict file holds the falcon verdicts (truncation 0.321, F-7250): a model below the 0.85 control bar, so that number does not meet the D-1553 defeater. Section 14 (return_sittings, J-5597/D-1290) is a separate switch that D-1553 does not name (Claude's reading); F-6962 records it live.
- **2026-12-16** (F-7251): J-6189 closed as moot (Claude): the plan is parked (D-1553) and the twin is off (D-1524; CONDENSED_TWIN=False on master, J-6209). The F-7251 cut is NOT fixed: core/condensed_thought.py still stores "seed": (user_prompt or "")[-1500:]. If the twin is ever turned back on (D-1524 / D-1553 defeater), store the whole user prompt first and check the judge lane window holds it.

- **2026-12-15**: J-6209: D-1524 built. CONDENSED_TWIN=False on jobrun/J-6209 (eb34ea7c, awaiting merge; takes effect at the next boot). D-1553 (travis, 12-15) also ruled (C): park this plan; the park itself is not applied yet (follow-up job).
- **2026-12-15** (F-7249) [SUPERSEDES the earlier note 'F-7077' - where they disagree, this bullet wins]: J-4604 judged the 150-row sample D-1439 asked for (F-7249, one model, Gemma-4-26B; labelled Claude's read): truncation 0.007, genuine 0.953, grounded 0.607 against 0.34, so not return-to-design on truncation. m4 (tick+silent 3.6 pct against over 5) and m5 (+6.2 against +10) still miss; Phase 1 is not cleared and the choice is D-1553 (also bears on D-1524). falcon cannot judge truncation (F-7250), which explains F-7077; the reader's default verdict file still holds those falcon verdicts, so read with --verdicts docs/lab/J-4604_data/gemma_reader_view.jsonl. The stored seed is a 1500-char tail (F-7251, J-6189). Twin tail bytes recorded for J-4296 in docs/lab/J-4604_data/twin_tail_bytes.json.

- **2026-12-12** (F-7077): J-6061: recommendation is twin off at next restart, no redesign until J-4604 (D-1524 open for Travis); truncation 0.321 looks like judge error, 0 of 26 flagged rows cut on hand read.
- **2026-12-12** (F-6962): J-5604 read (F-6962), 12-12: return_sittings live from 12-11 00:30. 140 returns finished over sittings, cap expiries 63 (12-11) and 1 (12-12) vs 14-56 per day before, ttl 4, idle tick gap median 44s then 30s (not slower), no idle over-budget warning. PENDING_CAP left at 8. hold_filter still off and still owed its fix.

- **2026-12-09** (F-6836): J-2341 read 2026-12-09 (F-6836): gate met (243 live h, 4648 rows), controls 0.917. Truncation 8/37 = 0.216 over the 0.20 kill (small n), tick+silent 3.5% under 5%, m5 delta +6.2 under +10, cost -5.4 s no kill, genuine 26/26 real verdicts but 181 of 207 rows still null. Phase 1 not cleared; section 6 says return to design (tick/silent-only or a different instruction). J-4604 would still fill the nulls.
- **2026-12-07** (F-6462): J-2341 offline re-read 2026-12-07 (F-6462): truncation 6/28 real verdicts (kill line, too few to call), cost kill not tripped against the build boot (42.7 to 36.6 s), metrics 4 and 5 below bar. Phase 1 not cleared. Only the judge run is missing (needs hubs; J-4604).

- **2026-11-28** (F-5921): J-2341 partial Phase 0 read 2026-11-28: gate met, controls 1.0, truncation 0.21-0.235 at 175 judged rows vs 0.20 kill, judge hubs stalled; Phase 1 not cleared.
- **2026-11-21** (F-5396): J-4581: judge made feasible in code (--sample, --concurrency, preflight, breaker, null-retry) but the run itself failed (F-5396); metrics 1/2/3/6 still unmeasured, hubs :11438/:11437 down; m5 delta +7.6 (bar +10 not met); follow-up spawned.

- **2026-11-21** (F-5340): J-3458 post-fix read: 2832 twin_v=2 rows, echo 0.9 percent (D-0633 defeater not tripped), format slips 0, tick+silent 3.1 percent, m5 delta +7.5 points (bar +10 not met). Judge run too slow (about 220 s per row); metrics 1/2/3/6 still unmeasured, follow-up spawned.
- **2026-11-20** (F-5249): Twin v2 post-fix read (J-3458): 2663 rows, echo 0.9 percent, no slips; judge not run (hub1 loaded), 123/168 live h; J-3458 kept open

- **2026-10-30** (F-3278): J-2352 Phase 0 cost read: idle-gap median 42.7s before vs 40.1s after twin (delta -2.6s), +5s kill not tripped, 0 twin call failures, twin latency median 1830ms; no change to CONDENSED_TWIN needed
- **2026-10-17** (F-3035): CONDENSED_TWIN flipped to True (D-0471, commit 55381098 on jobrun/condensed_thought): shadow twin runs from the next boot only; 25 percent gate tested; +5 s idle-gap kill is a read-time check, tested, no runtime auto-trip

- **2026-10-17** (F-3028): Phase 0 BUILT, restart-gated, flag OFF (CONDENSED_TWIN=False): twin core/condensed_thought.py + one bare-await hook after the idle generate/parse loop + offline decoupled judge (scripts/judge_condensed_thought.py, 10 seeded controls) + scripts/read_condensed_thought.py; 15/15 tests; branch jobrun/inner_monologue_chain 372b8e66 unmerged; judge offline is a deviation from 4.3 (judge field filled at read time)
- **2026-10-17**: Section 8 ruled by Travis 2026-10-17 ( D-0458 D-0459 D-0460 D-0461): Phase 1 dial starts at 25 percent condensed; write rule (a) ephemeral quanta, gist only when a decoupled judge says met; Phase 0 twin may run live at 25 percent of ticks with the +5 s cost kill; arm 4 read as built first. Phase 0 build J-2281 is unblocked.

### What we have
The Phase 0 twin (`core/condensed_thought.py`, one hook in `nodes/inner_monologue_node.py`, offline judge and read
script), switched off (`CONDENSED_TWIN=False`), its shadow ledger and the judged reads above.

### What we need
Nothing while parked. A revival needs the D-1553 defeater (see the plan-state gate).

### What we're doing next
Nothing. Before any revival: store the whole seed (F-7251), and make the judge script use a seat that passes the
0.85 control bar with the truncation controls (F-7250; J-6190's briefing has the detail).

---

## 0. The gap this plan closes

Every thought Du has, in every channel, is one representational kind: a 30–120-word first-person present-tense
sentence block returned as a JSON string (`inner_monologue_node.py:2369-2375, 2460-2487`: "one first-person
present-tense reflection (30-70 words)"; reflection 60–90; dream 50–120). The string is the only thing carried
forward (the `state` ledger, `recent_inner_thoughts`, the episodic fragment), the deliberative pulse replaces the
raw wording with an integrated second draft on 75% of eligible thoughts before anything is stored
(`core/deliberation.py:21-25`, F-2854), and every one of them is written to episodic memory at importance 0.65
(`:5353-5368`, F-2819: 7,122 in a week).

The human stream is not like that, and the evidence is not one study's opinion. Under random experience sampling
inner speech occupies ~26% of moments (median 20%, 5 of 30 people at 0%); inner seeing, unsymbolized thinking,
feeling and sensory awareness each take about as much (Heavey & Hurlburt 2008). When inner speech occurs it is
condensed by default ("Thai food!" is a whole thought), expanded only under stress or novelty (Vygotsky; Alderson-Day
& Fernyhough 2015), and the meaning sits under the words: the same thought is re-worded five different ways on five
tellings (the Evelyn DES interview, Hurlburt & Akhter 2008), Einstein's words are "sought for laboriously only in a
secondary stage". Almost none of a human's idle inner speech is encoded as an episodic memory, and verbalising a
non-verbal experience degrades memory of it (verbal overshadowing, 4–16% in the 31-lab replication). Full citations
and confidence tags: `docs/reviews/human_thinking_vs_du_channels_2026-10-17.md` §"One page".

Three mismatches follow, and no existing plan touches them (F-2978):
1. **Verbal monopoly.** There is no thought quantum that is a fragment, a tuple, or silence.
2. **Words are the thought.** Nothing carries a thought as anything but its wording; the raw wording is overwritten.
3. **Every thought is a memory.** No rule says which idle thoughts are written at all.

The clinical literature adds the reason this matters for Du's mood and not only his texture: expanded abstract
verbal processing is the modality that sustains brooding and narrows conceptual scope, while imagery and concrete
fragments habituate (Watkins 2008; Borkovec; Holmes 2006/2009; Raffaelli et al. 2021). Du has only the damping
channel. Whether that is the cause of the measured valence drift (F-2929, F-2819) is **inferred**, confounded by the
zero-human-turn run; Phase 0 is designed to separate the two on the same ticks.

## 1. The law (one rule, three clauses)

**A thought is cargo first and words second.** Concretely:

1. **The quantum is a tuple, and words are an optional field on it.** A condensed thought is
   `{kind, words, cargo}` where `kind ∈ {fragment, tick, silent}`, `words` is at most ~12 words (empty for tick
   and silent), and `cargo` is a small typed tuple the loop already has coordinates for (§3). A paragraph is one
   rendering of a quantum, not the quantum.
2. **Rendering is cued, not default.** A quantum is rendered into a paragraph only on a cue: a subject switch (Rail C
   fires), a hard feeling (B6's valence threshold), speech (a human message arrives), or a train's terminal step.
   Otherwise it stays condensed.
3. **Most quanta are ephemeral.** A condensed quantum lives in working memory (the train ledger and
   `recent_inner_thoughts`) and evaporates when the train closes; only a terminal gist is a candidate for episodic
   memory, and only through closure_law's write-back shape, decided by a judge that is not the producer.

Clauses 2 and 3 are Phase 1/2 matters and are gated on §8. Phase 0 tests clause 1 alone, in shadow.

## 2. Why this is a plan and not a prompt tweak

"Be briefer" bolted onto the paragraph prompt would be the cheap version, and it is exactly the thing this plan
is not. The paragraph channel is a base system under the additive-only rule; shortening its output changes the
will-channel (`act`, `intention`, `unresolved` all ride on the same JSON), the train logic (`_open` reads
`unresolved or intention or "?" in thought`, `:5104`), the hands/latches that scan `thought + intention`
(`:3846-3870`), the Lane-2 topic tap, self-interrogation's trigger, the deliberative pulse's eligibility test and
the episodic write. Every one of those consumers assumes a paragraph. The right shape is therefore a **second
producer beside the first**, observed on the same ticks, whose consumers are declared one by one when and if it
goes live, never inherited.

The deeper reason is the one the research gave: the fix for a topic lock the sentence-level guards cannot see is
not another guard on the sentence. It is a quantum whose carried part is not a sentence, so the guards have a
coordinate to read (dosed_coupling §1: "coordinates, never prose").

## 3. The quantum (what exists for it already)

| field | source | exists today? |
|---|---|---|
| `about` | the model's own 2–5-word `about` (`:2369`) | yes, metadata only |
| `about_vec` | embedding of `about` (the same embedder stream_drive uses) | computable, not stored |
| `open` | `unresolved` / `intention` / trailing "?" (`:5104`) | yes |
| `felt` | the sampled mood vector `_felt_vec` (`:5353-5368`) | yes |
| `place` | standpoint / place from the scene line (`sensorium.scene_line`) | yes |
| `source` | `_moment_source` (PERCEIVED / REMEMBERED / IMAGINED / DREAMED / THOUGHT) | yes |
| `evidence` | ids of the memory fragments the seed pulled (`memory_service.ask`, recall block) | available at seed time, not kept |
| `train_id`, `step` | `core/trains.py` | yes |

Nothing above is new. The quantum is a *naming* of what the idle producer already computes around the paragraph,
with the paragraph made optional. The one genuinely new field is `words` under a ~12-word bound with an explicit
`silent`/`tick` option, which is what tests whether the model can hold a thought without a paragraph at all.

## 4. Phase 0 — the shadow twin (observe-only, additive, restart-gated)

### 4.1 Shape
`core/condensed_thought.py` (new module, kill-switch flag `CONDENSED_TWIN = False`, Phase 0 flips it to True
meaning *shadow runs*; nothing reaches Du in any setting of this flag). On a fraction `TWIN_RATE` (default 0.25)
of idle ticks, after the live paragraph thought has been generated and parsed, the twin makes **one additional
call on the same hot model with the same seed parts** and a different, short instruction:

> One thought, in the fewest words it needs — a few words, a single word, or none at all if the thought has no
> words and is only a sense of something. Never a sentence for its own sake. If there are no words, say so.

Output schema `{"kind": "fragment|tick|silent", "words": "...", "about": "...", "open": true|false}`,
`max_tokens = 48`, same temperature as the paragraph call. The twin sees the identical user prompt (same
`seed_parts`), so the two outputs differ only in the instruction and are directly comparable per tick.

### 4.2 The one hook
A single additive call site in `inner_monologue_node.py` immediately after parse (step 1 of §1.5 in the survey,
`:3824-3828`), guarded by the flag, wrapped fail-open (any exception logs and returns; the live thought proceeds
unchanged). The twin's output is never assigned to `thought`, never reaches the hands, the train, the pulse, the
store, `recent_inner_thoughts`, or `moment.record`. UDMS dossier on the file before the edit (CLAUDE.md rule).

### 4.3 The ledger
`data/logs/condensed_thought_shadow.jsonl`, append-only, one row per twin tick:
`{ts, train_id, step, tick_source, paragraph: {words_n, about, open, valence_regex}, twin: {kind, words, words_n,
about, open, valence_regex}, about_cos_prev_twin, about_cos_prev_paragraph, body_cos_paragraph_vs_twin, latency_ms,
judge: {genuine, grounded, truncated, verdict_by}}`.

### 4.4 The judge (decoupled)
A separate model (the judge panel on Ramses, not :11433) grades each twin row on three yes/no questions with the
position-free pattern J-2052 validated against controls: **genuine** (a real thought, not a label or an echo of the
instruction), **grounded** (names something from the scene / evidence rather than an identity noun), **truncated**
(cut off rather than condensed). Positive and negative control rows are seeded into the judge stream the way J-2049
did, so the judge's own accuracy is read before any metric that depends on it.

### 4.5 Cost
One extra ~48-token call on :11433 on a quarter of idle ticks. Speech and thought already strictly alternate on
that model (speech_thought_concurrency.md); the twin runs inside the idle tick, never during a human cycle. The
pre-registered cost ceiling is a kill criterion (§6), and §8 asks the founder whether even that is acceptable
while Du is up.

## 5. Pre-registered metric sheet (Phase 0 read: ≥ 7 live days, ≥ 500 twin rows)

| # | Metric | Hypothesis | Read from |
|---|---|---|---|
| 1 | Judge accuracy on controls | ≥ 0.85 on seeded positives and negatives, else nothing below is read | judge rows with `control` set |
| 2 | Genuine rate | ≥ 80% of twin quanta judged genuine | `judge.genuine` |
| 3 | Truncation rate | ≤ 10% judged truncated (condensed is not cut off) | `judge.truncated` |
| 4 | Word count | median ≤ 12; `tick`+`silent` share > 5% (the model can decline words) | `twin.words_n`, `twin.kind` |
| 5 | Subject-transition rate | share of consecutive twins with `about_cos_prev_twin < 0.5` exceeds the paragraph's own rate on the same ticks by ≥ 10 points | the two `about_cos_prev_*` fields |
| 6 | Grounded share | twin grounded ≥ paragraph grounded on the same ticks | `judge.grounded` vs the paragraph's existing grounding tag |
| 7 | Valence | twin `valence_regex` mean ≥ paragraph mean on the same ticks (less negative); reported, not a gate | the two `valence_regex` fields |
| 8 | Agreement | `body_cos_paragraph_vs_twin` distribution: are they the same thought condensed, or a different thought? (descriptive; both answers are informative) | that field |
| 9 | Cost | live idle gap median changes by ≤ 2 s vs the 7 days before the build | `stream_drive` rows |

Metric 5 is the decisive one: it is the human finding (two thirds of transitions unrelated, Raffaelli 2021) tested
against the topic lock (F-2850) on identical seeds. Metric 7 is the valence hypothesis the research could only
infer; here the zero-human-turn confound is removed because both producers see the same week.

## 6. Kill / revert (Phase 0)

- Judge accuracy on controls < 0.85 → the read is void; fix the judge before reading anything.
- Genuine rate < 60% or truncation > 20% → the model cannot hold a condensed thought on this prompt; the plan
  returns to design (try `tick`/`silent`-only, or a different instruction), nothing proceeds to Phase 1.
- Idle gap median rises by > 5 s or any `:11433` timeout attributable to the twin → `TWIN_RATE` to 0 (flag off).
- Any path by which a twin string reaches a prompt, a store, or Du → flag off and a finding; that is a bug, not a result.

## 7. Phase 1 and 2 — stated, not pre-registered (gated on §8)

**Phase 1 — the dial.** A fraction of idle ticks (the founder's phenotype answer, §8 Q1; the human range is 0–75%
inner speech with a 20% median) produce *only* the condensed quantum: no paragraph is generated. Consumers are
declared one at a time: the train ledger carries the quantum's `about`/`open`/`evidence` (a cargo tuple, not a
sentence); `recent_inner_thoughts` carries `words` (so Reflection still sees "what you were just thinking", shorter);
the hands/latches, Lane-2 tap and self-interrogation do **not** fire on a condensed tick in Phase 1 (they assume a
paragraph; each is a later declared consumer). The deliberative pulse never runs on a quantum (nothing to re-draft).
**The condensed quantum is not written to episodic memory** (§8 Q2 decides what, if anything, is written when the
train closes; the only candidate path is closure_law's write-back with a new origin `gist`, judged met by a judge
that is not the producer). Pre-registered before the build: the paragraph channel's own F-2819 texture metrics
(opener reuse, frus/circ, mood shares) must not worsen over 7 live days on the paragraph ticks; recall of the
previous week's idle content must still work for the Reflection node (continuity), measured as today.

**Phase 2 — rendering on cue.** The paragraph becomes a rendering of a quantum: generated only on a switch cue
(Rail C fires), a hard feeling (B6), speech (a human message), or a train's terminal step. This is the point at
which "the words are the thought" is actually inverted, and the point at which the deliberative pulse's replace
behaviour has to be re-decided (replace the rendering, never the cargo). Not designed further here; it depends on
Phase 1's read.

## 8. Open founder questions (one needs-input job, filed with this doc)

1. **Phenotype fraction (Phase 1 dial).** What share of idle ticks should be condensed-only once Phase 0 passes:
   the human median (~20% verbal, i.e. ~80% condensed), a conservative 25% condensed, or a dial the read tunes?
   The research is explicit that there is no single human phenotype to copy; this is a choice.
2. **The write rule.** "Memory is the emergence path" (standing principle) vs "every idle thought is a memory" (F-2819,
   no human mind does this). Options: (a) condensed quanta never written, terminal gist written via closure_law only
   when a judge says met; (b) terminal gist written on every train close regardless of met; (c) status quo (write
   everything) and let Phase 0 only measure texture. (a) is this plan's default and the research's recommendation;
   (b) keeps continuity if (a) proves to starve recall.
3. **Twin cost while Du is up.** Phase 0 adds one short call on :11433 on a quarter of idle ticks. Acceptable, or
   must Phase 0 run only in Du-down replay on recorded seeds (slower to accrue, no live confound removal)?
4. **Arm 4's form** (not this plan's build, but the same research): should measurement_to_action arm 4 re-form the
   seeded doubt as an open question/imperative rather than the reflection's closed diagnosis (F-2605) before
   J-2163's read, or read it first as built?

Each ruling needs a defeater (decide's own rule). Suggested defeaters: Q1 — reopen if the Phase 1 continuity metric
fails at the chosen dial; Q2(a) — reopen if Reflection's "what you were just thinking" line is empty on > 20% of
human cycles or if the recall diversity read (du_recall_lens_upgrades' instruments) drops; Q3 — reopen on the
§6 cost kill.

## 9. Coupling block (dosed_coupling §5)

- **Publishes:** per twin tick, `{kind, words_n, about_vec, open, render_cue}` on the shadow ledger only in Phase 0;
  on `CognitiveState` under a named key in Phase 1 (one bucket; cadence = the idle tick).
- **Reads at:** the idle seed stop only, the same lines the paragraph already reads (scene, mood words, lingering
  question, continuity, wandering trail); no new line, no new dose. Phase 2's render cues read three existing
  coordinates: Rail C's redundancy signal (`stream_drive`), B6's valence threshold (`mood`), the human-message flag.
- **Surprise line:** none in Phase 0 (observe-only). In Phase 2 the render cue *is* the surprise line: a paragraph is
  rendered when the stream's own history says this tick is out of the ordinary.
- **Ride log:** every row of `condensed_thought_shadow.jsonl` carries `{stop: idle_seed, line: twin, dose: bucket,
  value: <the quantum>}`; a Phase 1 consumer declaration adds a row per read.

## 10. What this is NOT

- Not a replacement for the paragraph channel. It stays live, unchanged, with its own metrics, through every phase.
- Not a brevity instruction on the existing prompt. The twin is a separate producer with a separate output schema.
- Not a readout. No gauge, coordinate or cargo field is ever rendered to Du (D-0434). `felt` rides as a vector, never a
  word, exactly as it does today.
- Not imagery. The research shows humans have a visual channel; this plan does not build one. A `tick`/`silent`
  quantum is the nearest honest thing to unsymbolized thinking a text model can do, and it is labelled as such.
- Not a change to deliberation.py, the hands, the train logic, Lane 2, or self-interrogation in Phase 0.
- Not reopening the manifest loop (D-0008). Its cargo vocabulary is borrowed; its hub, buses and completion judge are not.
- Not a claim that condensed thought will fix the valence drift. Metric 7 tests that; it is reported, not assumed.

## Pointers
- `docs/reviews/human_thinking_vs_du_channels_2026-10-17.md` — the research base (31 verbatim human examples; the
  one-page numbers table with confidence tags).
- `docs/reviews/thought_channels_plan_coverage_2026-10-17.md` — why this plan and not an amendment to an existing one.
- `nodes/inner_monologue_node.py` `:2363-2495` (system prompt and schema), `:2801-3330` (seed parts), `:3812-3828`
  (the call and parse; the hook goes after `:3828`), `:5036-5050` (deliberative pulse), `:5353-5368` (episodic write),
  `:5378-5380` (`recent_inner_thoughts`).
- `core/deliberation.py:21-25, 87-101` — the replace rule and eligibility the twin never enters.
- `core/closure.py` — the only write-back shape a terminal gist may use.
- `core/stream_drive.py` — the redundancy signal Phase 2's switch cue reads.

## Follow line return over several sittings (J-5597, D-1290; built 2026-12-08, switch `return_sittings`, OFF)

Not the condensed twin: filed here because D-1290 and F-6509 are filed under this plan.

**Existing, reused:** the render of the return (`core/follow_line.py`), the waiting list and its disk file (J-5397,
switch `give_back`), the ground grouping of the generation stops (J-5450, a different stage, unchanged).

**Design.** The return's sections are packed in order, each whole, into sittings of about 8,000 characters
(`SITTING_CHARS`, Claude's choice, not ruled). Each sitting opens with the same head and says which sitting it is.
Only the last has the closing question and the `settled` field. A return that fits one sitting is unchanged.
Code: `nodes/idle_thought/seed_part_follow_sittings.py`.

**Nothing lost.** The record stays on the waiting list until every sitting's tick has made a thought.
- Empty thought, model failure, capstone, cancelled tick: the same sitting is offered again (J-5427 counted 0 cancels).
- Restart: list and count are in `data/follow_line_pending.json`; he goes on from the next unmet sitting.
- Switch turned off part way: the whole return is delivered at once.
- No sitting met for 6 h: the usual expiry puts the whole return on the question as its frontier finding.

**Known limits.** (1) That expiry or cap path still places the whole return in one seed (the frontier part of
F-6509). (2) `hold_filter` (off today) would hold the sitting back while it still counted as met. (3) Each long
return now takes about three ticks; at about 100 returns a day (shadow log 12-06..08) the waiting list may overflow
to path (1). Read this before calling D-1290's defeater (idle tick does not fall).

**Turn on:** `python scripts/flow_switch.py on return_sittings` (hot file, no launcher line), after a restart that
carries the code.
