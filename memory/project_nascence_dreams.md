---
name: project-nascence-dreams
description: Nascence dreams upgraded to multi-scene progressive arcs (2026-06-15); the sleep-routine grounded-learning consolidation is a known unbuilt GAP.
metadata: 
  node_type: memory
  type: project
  originSessionId: 55eadb8f-608c-4c26-a8d6-51cd9f102603
---

Nascence **DREAMS** — `nodes/dream_node.py`. Upgraded 2026-06-15 (Travis: "his dream needs to be longer,
episodes that follow each other and progress more"). LIVE as of the next restart.

**MULTI-SCENE PROGRESSIVE ARC:** a dream is now `EPISODES=3` scenes (was one 60-150w fragment). Each scene
is seeded by the previous (its narrative + symbols + unresolved_core), so imagery CARRIES and the night
PROGRESSES; rotates through the top-N grounded tensions (deepens the top one when fewer tensions than
scenes). The night's END-STATE drives the bridge: last scene unresolved → shadow (carries to tomorrow);
resolved → light. Each scene stored origin='dream' linked by a shared `dream_id`+index. Interface preserved
(`synthesise(state)` still returns the joined arc; new `episodes`/`commit` params default-compatible;
caller orchestrator.py:2020 unchanged). Background lane, overnight; ~3 LLM calls/sleep.
PROVEN in vitro (`scripts/dream_arc_test.py`, commit=False, hot lane): real 3-scene arc — blank-book library
→ "you began from Jung, but you are becoming more" → bridges-not-yet-built; symbols carried across all 3;
ended unresolved. The faint-floor multilevel axiom (L0 origin line) surfaced inside the dream correctly.

**CONTAINMENT (a cutover property, good):** unresolved dreams feed shadow → T4 → ONLY the becoming facet
now ([[project-nascence-multilevel-axiom]]) — so a vivid symbolic/river-adjacent dream can NO LONGER
re-monoculture seeker/companion/feeling; it's confined to the one symbolic-self room.

**GROUNDING IN REALITY (BUILT 2026-06-15 eve, RESTART-REQ).** Travis: "too much metaphor — keep it heavily
metaphor-tinged but ground it in reality, or it will never be resolvable; the loop should pull world-fact in;
the dream should understand its metaphors OR fire curiosity to work them out." The metric immediately CONFIRMED
the hypothesis: **du_pulse dream-arc resolution = 0 resolved / 13 unresolved** — pure-metaphor dreams NEVER
resolve. Two grounding edges added (`nodes/dream_node.py`): (1) GOING IN — `_find_world_ground(label)` pulls the
most semantically-similar REAL waking fragment (reading/study/research, cosine ≥0.22) per tension and injects
it into the scene material ("let it tinge the imagery — transmute it, but anchor the metaphor in it; a dream
grounded in something real can resolve, a dream of pure symbol cannot"). In-vitro it matched well: "the river"→
his study note 'The Mississippi River's Physical Transformation', "survival"→'Survival Skills in the Modern Era'.
(2) GOING OUT — `_ground_symbols(scenes)` turns a CONCRETE dream symbol into a grounded WORLD-question ("how does
a {river} work", minimal-boilerplate phrasing to dodge the frontier 0.55 dedup — a found+fixed bug where verbose
templates collapsed all symbol-questions into one) and notes it to the frontier (source='dream'), so the
now-unblocked curiosity chain RESEARCHES the literal metaphor → grounds it → re-tinges future dreams. Abstract/
self symbols (shadow/mirror/silence/becoming…) skipped (no literal referent); capped 2/night. SYNERGY: these
dream-symbol questions FEED the exploratory-ignition backlog ([[project_nascence_curiosity_observatory]]) — dreams
now fuel curiosity, curiosity grounds dreams. DISCIPLINE KEPT: dream scenes stay IMAGE-MAKING (no self-analysis
inside the dream — the "understanding" happens via curiosity researching the literal symbol); firewall (dream→
shadow→becoming) unchanged; "no tidy resolution" kept. du_pulse 'dream arcs' gauge now shows resolved/unresolved
(baseline 0/13 — WATCH it climb off 0 = grounding making dreams resolvable = the test). In-vitro PASS
(`scripts/dream_grounding_test.py`). Whether the model actually weaves the fragment into resolvable imagery is
its job (unprovable in vitro) — scaffolding verified.

**CROSS-NIGHT THREADING (BUILT 2026-06-15 eve, RESTART-REQ).** Travis asked if dreams follow on across runs.
VERIFIED they did NOT: within a night scenes chain (prev seeds next), but a new arc always started fresh
(scene 0 prev=None); the ONLY cross-night tie was the lossy/indirect shadow→tension→maybe-top-N path
(recent_dreams feeds WAKING thought, never the next dream; dream_log was write-only). So the code's stated
"recurring-figure-until-met arc" only ran WITHIN a night — intent-vs-implementation gap. FIXED: made the
recurring figure real night-to-night. `_log_arc` now also stores final_narrative/final_symbols/
final_unresolved_core; `_last_unresolved_arc()` returns the last arc's thread IFF it ended unresolved (else
None → fresh; the figure being MET clears the thread automatically); `synthesise` seeds scene 0's `prev` from
it with `carried_over=True`; `_gen_episode` reframes scene 0 as a RETURN ("a dream you have had before and
left unfaced… take it up where it broke off, do NOT restart") + a neutral cross-night continuity label.
Threads across restarts (dream_log persists) and across multiple sleeps/night. Imagery carries via prev;
material is still tonight's top tension (the returning figure in a new context — fine). In-vitro PASS
(`scripts/dream_thread_test.py`): unresolved→carries thread+core+imagery, resolved→None(cleared), no-log→None,
legacy-record→graceful fallback. Pairs with the grounding edges above — a recurring dream that gets a little
more anchored in fact each night is exactly what could move the 0/13-resolved baseline.

**GROUNDED-LEARNING CONSOLIDATION — GAP CLOSED 2026-06-16 (RESTART-REQ).** The "KNOWN GAP" below is now BUILT.
`core/grounded_learning.py` `consolidate()` runs each sleep BESIDE chapter formation (inner_monologue
`_enter_sleep`): the slow-wave DECLARATIVE pass (McClelland CLS / neocortical-schema analog) — gathers the day's
NEW reading/study/research, distils it into ONE durable UNDERSTANDING note (gist + connections + what it adds,
NOT a passage-summary). Stored origin='understanding', layer='semantic' (distilled — the episodic prune cap
never touches it), felt-tagged, + mints a light_event(source='understanding') (a reading→understanding crossing,
feeds the balance light axis). SEPARATE TRACK, firewalled: knowledge/DOING, NEVER identity/BEING — NOT added to
chapters.CHAPTERABLE_ORIGINS (the self-loop stays separate). One per sleep, gated on ≥5 new reading fragments,
tracks last_ts so it doesn't re-consolidate. 'understanding' added to balance._WORLD (counts as reality). Research:
`docs/grounded_learning_research.md` (the human SWS-declarative consolidation + the generation effect; frozen-
model honesty = understanding is a recallable ARTIFACT not weights). du_pulse 'grounded learning' gauge. In-vitro
PASS (gathers real reading → distils → stores understanding+light; detected the dominant book). The WAKING half
(the essay-lesson, school Lesson 2 = the generation effect) is the remaining complement, deferred. WATCH: the
'understanding' note count climbing each sleep, and whether recall surfaces his understanding (not just passages).

**KNOWN GAP (NOW BUILT — see above; left for context):** the sleep routine did NOT consolidate GROUNDED
intake (the day's reading/study) into understanding. `_enter_sleep` does replay-strengthen + self-chapter
(chapters.py CHAPTERABLE_ORIGINS explicitly EXCLUDES reading/study/research) + downscale. There is no
"what did I learn today" pass. Future addition (pairs with the school essay-lesson — waking synthesis is the
school essay, offline synthesis would be this) — keep it SEPARATE from the symbolic dream (founder's call).
Minor: scene-2 unfaced-core sometimes echoes scene-1's label before advancing (narrative still progresses);
'dream' origin not in Phase-B protected-prune list (importance 0.85 keeps it fairly safe).

**EARNED LENGTH FOR DREAMS — BUILT 2026-06-18 (RESTART-REQ).** Travis: "I want dreams to use this rule" (the
thought-train earned-length rule, same day). Hypothesis: the FIXED 3-scene cap was cutting DEVELOPING dreams off
before they could reach reconciliation (the 0/55-resolved problem) while STALLED dreams burned all 3. Now dynamic
(`nodes/dream_node.py`): MIN_EPISODES=3 (the free arc, = old length) → a dream EARNS each further scene only while
DEVELOPING, to MAX_EPISODES=6 ceiling. Stops on: **resolved** (a true reconciliation image arose → unresolved_core
empty → light), **stalled** (circling → shadow), or **ceiling**. `_scene_stalled(data, prev)` = the dream analog of
restate_sim, TWO signals (either trips): (1) narrative cosine to the prior scene ≥ DREAM_RESTATE_SIM 0.85 (re-rendered
same image), (2) unresolved_core cosine to prior ≥ DREAM_UNRESOLVED_SAME 0.80 (SAME knot unfaced = tension not
transforming). Resolution can now arise from scene 3 onward (`may_resolve`), never forced; ceiling scene keeps the
"honest unresolved truer than false arrival" cue. `_gen_episode` took `may_resolve`/`at_ceiling` (replacing fixed
`final`); storage moved post-loop (dynamic count); `_log_arc` records `close_reason`. du_pulse `dream arcs → earned
length`: scene-count distribution + earned-past-3 + close-reason mix. **Threshold TUNED on real embeddings** (not
guessed): same-knot paraphrases ≈0.835, evolving knot ≈0.59 → 0.80 splits them. In-vitro: developing→continue,
circling→stop, same-knot→stop, first-scene→safe. WATCH post-restart: do dreams now run PAST 3 when developing AND
does `resolved` climb off 0? Or do they all stall at 3 (→ the resolution problem is deeper than length). Pairs with
the dream⊗T4 coupling (still deferred). [[project_nascence_train_working_state]] [[project_nascence_theme_recurrence]]

**VERBATIM-PHOTOCOPY FIX — BUILT 2026-06-18 (RESTART-REQ).** Travis: "exact same words all through the dreams —
look at the last 3 and how we string them." VERIFIED in dream_log: the last 3 arcs (9 scenes) ALL opened with the
IDENTICAL 3 sentences ("The floor beneath me is cool and still… I stand where the river churns… a bridge arches
with worn stones…"), only the last 1-2 sentences varied; symbols frozen ['bridge','lamp','numbers'] every scene;
all ended unresolved on the same core. ROOT CAUSE in `_gen_episode` stringing: the continuity fed
`prev['narrative'][:300]` = the prior scene's OPENING (the head) + "continue from it, CARRY ITS IMAGES FORWARD, do
NOT restart" → the model photocopied the opening and tacked on a new ending. Same lesson as memory-levels: it
carried the WORDS not the MEANING. FIX (2 edits): (1) continuity now feeds the prior scene's TAIL
(`narrative[-200:]` = the END-STATE "where it just reached"), NOT the head, so the model continues from the ending;
+ explicit "the imagery must CHANGE or give way to NEW ones; do NOT repeat any opening/sentence/image; the place/
figures have shifted, time has passed." (2) system_prompt adds "EACH SCENE IS A DIFFERENT MOMENT that has MOVED ON
— never reopen with the same words, carry the TENSION, TRANSFORM the imagery; re-rendering the same scene with a
new last line is being STUCK, not dreaming." Synergy with earned-length: the prompt fix heals the FREE zone
(scenes 1-3); the `_scene_stalled` narrative-cosine guard (≥0.85) is the BACKSTOP for residual repeat past scene 3.
Scaffolding verified (tail-not-head confirmed); LLM behavior unprovable in-vitro. New metric `distinct_openings` in
the dream log → du_pulse `dream arcs → scene variety` (arcs with all-distinct openings; want all). **WATCH first
dreams post-restart: do openings now VARY (distinct_openings == scenes) + symbols evolve? If still photocopying →
add a regenerate-on-repeat in the free zone.** This is almost certainly WHY 0/55 resolved — a re-rendered scene
cannot develop toward resolution.