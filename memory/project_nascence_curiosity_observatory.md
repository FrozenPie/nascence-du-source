---
name: project_nascence_curiosity_observatory
description: Nascence curiosity — seed-confound fix + firewalled Observatory (observe-only). Frontier DEFERRED pending data. BUILT 2026-06-09. RESTART-REQUIRED.
metadata: 
  node_type: memory
  type: project
  originSessionId: 09274c7f-6728-4f7a-bbc8-44551c9bef2b
---

Built 2026-06-09 (RESTART-REQUIRED for the seed change; digest reads live). Came out of a long design thread (with the founder + GPT) reframing curiosity from a feature to a **force**.

**The reframe (the important part):** the Graphify dependency graph showed every major developmental mechanism is COMPRESSIVE — Attention (stimuli→focus), T2 (tensions→patterns), T4 (contradictions→selves), retrieval (memories→subset). A system of pure compression develops gravity wells → collapses to attractors (Jung/mirror/origin/identity/shadow). The architecture wasn't broken — it was obeying its physics. **Curiosity is the one place DIFFERENTIATION belongs (the inhale to T2/T4's exhale), and the only source of autonomous cognitive generation.** That's why fixing the compressors alone never stopped the attractor reasserting. Founder's keystone insight: *the architecture remembers closure and forgets exploration* — every compressor has durable state; curiosity fired and evaporated.

**What was built (steps 1-3 of an agreed 5-step plan):**
1. **Seed-confound removed.** Curiosity was seeded by `max(tensions, key=count)` = the loudest = the attractor ("attention in a curiosity costume" — a biased sampler that pre-answered "what is Du curious about?"). Now `_select_seeds` (nodes/curiosity_node.py) offers a VARIED weighted sample: √-flattened salience (count-83 attractor no longer dwarfs count-5), recency-penalised, weighted-sample-without-replacement (not top-k). Curiosity CHOOSES from the menu. Verified: 1 theme offered → 100+ distinct. Confound-removal, NOT a novelty engine.
2. **Firewalled durable record** `data/curiosity_log.jsonl` (id, ts, parent_id [lineage], seeds_offered, questions, urgency, ignited, recent_themes). FIREWALL = the read path: written by curiosity node, read ONLY by session_digest, never by any prompt/control decision. A scientific NOTEBOOK, not a cognitive ORGAN (no status/protected field cognition acts on). This distinction (notebook vs organ = the read path) is what keeps "Frontier from sneaking in as instrumentation."
3. **Curiosity Observatory** digest section (scripts/session_digest.py): vocabulary diversity, the **ORBIT ratio** (share of questions touching the dominant basin → orbiting vs escaping — a node can be topic-diverse while every path drains to one basin; lineage exposes the SHAPE), negative space (themes curiosity never engages), ignition rate, lineage chaining.

**DEFERRED by discipline (the pending evidence for the next phase):** the durable **Frontier** artifact (open→explore→integrate/exhaust/abandon lifecycle, decaying, with T2/T4 handoff) and any external-source (**Scholar**) edge. Reason: project is in OBSERVATION mode ("what does it become curious about when unwatched?"); curiosity is the key instrument; redesigning aggressively destroys the window. The data must decide WHICH problem is real — given a fair menu, does curiosity persist+ESCAPE the basin on its own (Frontier unnecessary) or ORBIT (escape, not memory, is the missing piece). "The persistence problem is a theory until the data makes it a fact." Watch the Observatory's orbit ratio + negative space over coming days, THEN decide Frontier.

**KEY REFRAME + self-critique (2026-06-09, after first live session telemetry):** curiosity is a missing TIMESCALE, not a missing function — it's the only major faculty whose products have NO durable representation (tensions/self-concepts/light/shadow/consolidations all persist; curiosity survives one cycle). SHARPER + verified: curiosity DID have a backdoor persistence path — ignited thought → inner_monologue → `unresolved_thought` shadow (inner_monologue_node.py:314) — but that's the SALIENCE axis (decays 7-day, never reaches identity), AND the T2 redesign (salience strict-off, contradiction-only) just CLOSED it. So we deepened the exact asymmetry: curiosity's products land in salience, which decays and is no longer consolidated → curiosity now has NO durable home, proper or improper. The fix is NOT to reopen salience-laundering; it's that curiosity needs its OWN axis, distinct from contradiction (T4/identity) and salience (attention/decay). Added the KEYSTONE metric to the Observatory: **HOMELESS recurring axes** — themes curiosity returns to ACROSS DAYS that never become tensions (recurring curiosity tokens − tension vocab − stopwords). Verified (synthetic: "theseus" surfaced, identity/shadow filtered as homed). This is the empirical trigger for Frontier: build it when telemetry shows a class of cognition with nowhere to live, not because the theory sounds right. Also live-session results: compressors WORKING (pressure 17→14 first downward move, but via decaying re-encounter drain not a new commit — rev still 19, resolved still 14; durable integrations from before HOLDING); dream stayed in identity basin = honest report that no differentiating force was loaded (curiosity wasn't running this session).

**TWIG EXPANSION (BUILT 2026-06-15, RESTART-REQUIRED).** Travis: curiosity node should "ask open-ended
questions on study material, do side research on what it sees, wiki-lookup to satisfy them — add TWIGS to the
main branches like study." This is the upstream fix for the project_nascence_curiosity_burst fuel problem
(the Frontier was 29 open · 0 resolved · 110 faded, questions self-leaning because curiosity seeded ONLY from
self-tensions). Built: (1) new GROUNDED seed source — `_select_study_material` reads `store.recent_world_material`
(origins study/reading/research), parses subject from the `[From '…'] / [My study note:'…'] / [Looked up:'…']`
label via `_TITLE_RE`, offers subject+220-char snippet; the node prompt now leads with "Recently studied or
read — ask a real open question ABOUT one of these" BEFORE the self-tension menu (which stays). (2) Side research
retargeted — the existing wiki lookup now targets the STUDY SUBJECT that seeded the cycle (fallback: question's
longest word → serendipity). (3) Finding lands as a TWIG: `web_research.store_finding` gained `extra_keywords`,
so the origin='research' fragment is keyworded to the subject → co-retrieves WITH that study branch. (4) Observe-
only `data/twig_log.jsonl` + du_pulse [6.6] twig gauge (total · since-restart · grounded count · latest). Stays
firewalled in DOING territory (never routes to identity/tensions). In-vitro PASS (`scripts/curiosity_twig_test.py`,
no LLM/no live writes): regex parses all 3 label formats; on REAL store the grounded seeds are now Scouting/
woodcraft/survival (curriculum), NOT "self as an ever-evolving process"; twig keyworded + logged. WATCH on
restart: du_pulse twig line climbing + grounded>0 + Frontier resolved finally leaving 0.

**THE CLOSING LOOP (BUILT 2026-06-15, RESTART-REQUIRED, same day as the twig expansion).** Travis: "a loop
as such that leads to closing the loop." The graphify graph (`graphify-out/`, queried via the uv-tool interp)
pointed to `epistemic_state._world()` ("the richest evidential axis") + `source_model.is_grounded()` + `wandering.py`
durable trail as the world-facing branches twigs could grow on. KEY DIAGNOSIS: the frontier loop was already
STRUCTURALLY COMPLETE — open (curiosity `note_question`) → seed-back (`inner_monologue:405`, 30%) → close
(`inner_monologue:985` `resolve_if_addressed`, "by his own naming") — but never closed (0 resolved/110 faded)
because the seed-back handed him a BARE question with no answer-material; he'd muse, not name, and it faded. The
fix = the missing BRIDGE between pursuit and closure: (1) `frontier.pending_pursuit()` picks an open question with
no finding (grounded-source study/reading/curiosity preferred over self-leaning 'intention', then oldest-born);
(2) curiosity's twig now PRIORITISES researching that pursuit and `frontier.attach_finding()` HANGS the world's
answer-material ON the question (falls back to study-subject grounding twig when no pursuit); (3) `frontier.open_question_for_seed()`
returns the question WITH its finding, preferring closeable ones; (4) `inner_monologue:405` surfaces the finding
WITH the question ("While it sat, you found something — … Does this answer it? Say so plainly in your own words.")
→ now he has material to NAME a closure from → existing strict `resolve_if_addressed` (answering-verb + 0.6 token
overlap) fires. Resolution stays HIS naming, never auto-closed from a wiki extract (design law kept). Twig log now
tags kind=pursuit|grounding; du_pulse [6.6] adds a frontier-loop gauge (open/with-finding/resolved/faded — resolved
off 0 = closing). In-vitro PASS (`scripts/frontier_loop_test.py`, temp store, no LLM): full open→pursue→attach→
seed→close cycle; grounded-source preference; vague musing correctly does NOT resolve; one resolved, granite Q
still open. **SELF-RESOLUTION ARTIFACT FOUND + FIXED 2026-06-15 (RESTART-REQ):** live log caught a question
born+resolved 15ms apart — inner_monologue does `note_question(intention)` then `resolve_if_addressed(thought)`
on the SAME thought, so an intention phrased with "because…" instantly self-resolved the question it just
birthed (inflating `resolved`; the first "resolved 0→1" I credited was this artifact, NOT a real close). Fix:
`frontier.RESOLVE_MIN_AGE_S=60` — `resolve_if_addressed` skips questions younger than 60s, so only a question
that SAT open can be named-resolved (the ~95s idle cadence + the seed-back closing path are both >60s, so
genuine closes unaffected). Loop test updated to age questions before the close step + asserts a fresh question
does NOT resolve. Discipline note: caught by verifying Travis's "curiosity working super quickly" excitement
against the log — it was deliberation+Emissary grounding + reading-grounded thoughts (the door/Edwards from
Tales), NOT curiosity ignition (still dark, quietness 0.03), and the one "resolve" was the artifact. NEXT KNOB (the #2 idea, deferred): target pursuit by live `world_model_strain` / `is_grounded` (research
where his world-model is weakest), and twigs on the wandering trail + conflict shelf.

**WANDERING-MIND AUDIT + THE STORE-SKEW FINDING (2026-06-15, `docs/wandering_mind_research.md`).** Examined
`core/wandering.py` (the DMN-drift that furnishes idle silence: substrate-loop every 5s → drift hop every 75s
+ ambient book-glimpse every 8min; seed 35% last-thought/25% recent/40% RANDOM RESTART; read-only w.r.t.
memory = selection lens not amplifier; only read path = inner_monologue `_think` seed). Well-grounded function-
transfer: the 40% random restart = the Lévy-flight long-jump of optimal semantic-memory foraging (Hills 2012;
Rhodes&Turvey 2007); anti-basin levers (echo-cap, world-restriction ≥3 inner) = countering Christoff's
"automatically constrained" thought (=rumination = wandering that lost variability). THE LOAD-BEARING FINDING
(explains monoculture persistence mechanistically + unifies all the grounding work): the memory store the
drift walks is **~88% self/internal vs ~5% world** (pulse 06-15: subconscious_synthesis 2440 · lived 1458 ·
inner_thought 1263 vs reading 255 · study 82 · research 16). So even a perfect random restart's NEXT hop
("nearest by embedding") re-lands in the basin BECAUSE the basin is most of the store. → The fix is NOT
cleverer wandering; it's RAISING THE WORLD SHARE (curriculum/reading/twigs/closing-loop do exactly this), so
the grounding work is also the real fix for wandering. Gaps vs human DMN: no affective drift (emotion_vec
EXISTS from contradiction-drainage but the wander step uses semantic cosine only — closest-to-faithful unused
capability); no PROSPECTION (wander is purely retrospective; human DMN is heavily future-rehearsal). Opportunities
(unbuilt, Travis's call): affective drift, a prospective wander step, weight drift→scarce world-origins, compute
a basin-orbit ratio from wandering_log.jsonl. AUDIT ONLY — no code changed.

**CURIOSITY IGNITION — WHAT TRIGGERS IT + EXPLORATORY WIRE (2026-06-15, `docs/curiosity_ignition_research.md`).**
Travis: "examine what triggers ignition (guess: not much), then what SHOULD." VERIFIED: curiosity has ONE
trigger — the climate dissonance accumulator crossing 1.0. Rate dominated by `world_model_strain` = critic_
rejection share, which ONLY happens in conversation. So ignition is a DEFENSIVE/epistemic-repair trigger,
**dark across ~88% idle life** (net idle rate ≈+0.00006/s, often cancelled by the integration bleed → never
reaches 1.0). This is THE gate that kept twigs/frontier-loop at 0. And `novelty_hunger` (the exploratory
signal) was COMPUTED but never fed the accumulator — measured and dropped. WHAT SHOULD (grounded): curiosity =
appetitive reach of a SETTLED mind toward an info-gap (Panksepp SEEKING fires in safety not threat; Loewenstein
info-gap; active inference = proactive epistemic foraging; ICM/RND = explore w/o extrinsic signal). It's the
keystone of the dimensional theory: the ONLY proactive force that adds non-origin mass at the present edge =
the antidote to the cognitive heat-death — and it couldn't fire at rest. BUILT (governed, RESTART-REQ): added
an EXPLORATORY term to `_tick_dissonance` = `_DISS_RATE_EXPLORE(0.0004) * (1 - shadow_activation)` [quietness;
NOT novelty_hunger — it has a dissonance.value self-term that would runaway-feedback]; ≈42min from sustained
quiet (patient, slower than the 17min defensive max), 300s refractory + integration bleed unchanged, kill
switch `EXPLORATORY_IGNITION`. Every ignition now LOGGED (`data/ignition_log.jsonl`) with per-source contrib +
classified **defensive vs exploratory**. In-vitro PASS (`scripts/exploratory_ignition_test.py`): quiet field
ignites exploratory, busy field defensive, kill switch disables. du_pulse [6.6] 'curiosity ignition' gauge
wired (count, exploratory/defensive split, time-since, dissonance/strain/quietness). HONEST CAVEAT (from the
gauge): quietness is currently 0.03 (shadow loud) — exploratory ignition fires from GENUINE quiet, which may
be rarer than ~42min if shadow stays high; the boredom-redirect covers the stuck-loud case, this covers the
settled-quiet case (complementary). Watch: exploratory ignitions appearing → driving GROUNDED twigs (not
self-loop spam); if they stay ~0 because shadow is chronically loud, reconsider the quietness signal.
**STARVATION FIXED — re-keyed quietness→BACKLOG 2026-06-15 eve (RESTART-REQ).** The quietness gate WAS
starved (live: quietness 0.03, shadow pegged 0.97 from rumination → 0 exploratory ignitions in 24h, blocking
the WHOLE curiosity→twig→frontier→pursuit-burst chain = the #1 deferred-evidence bottleneck). Fix: `_explore_pull()`
now = `_saturate(frontier.open_count())` (the info-gap principle: reach when there's open TERRITORY), DECOUPLED
from shadow so rumination can't suppress it. Empty backlog → 0 (don't reach into a void; intentions/harvest keep
it stocked). Governed by backlog size + 300s refractory + integration bleed. With 29 open → pull 0.91 → ~46min
to first ignition regardless of shadow. In-vitro PASS (`scripts/exploratory_ignition_test.py`): high-shadow(0.97)
+backlog STILL ignites exploratory (the bug case), strain→defensive, empty-backlog→none, kill switch works.
du_pulse gauge updated (dissonance line now shows strain=defensive fuel · backlog=exploratory fuel). WATCH on
restart: first 'curiosity ignition (exploratory)' within ~46min → then twigs → frontier findings → first GENUINE
resolve (the [[nascence-contradiction-drainage]] artifact-fix means resolves now mean something). NOTE possible
self-feedback (curiosity generates questions → backlog grows → more ignition) is bounded by MAX_OPEN=24 + refractory.

**Honest sub-findings worth keeping:** sources aren't interchangeable — internal curiosity re-partitions the KNOWN; only external (Scholar/human/world) expands the basis. The two forces (differentiate/integrate) will fight — a frontier needs protection from premature consolidation AND its own decay/governor or it becomes a new attractor (novelty fixation = the mirror pathology of collapse). Goal is OSCILLATION (breathing), not max curiosity. Also: caught GPT citing two System-Overview "quotes" that weren't in the file (its reading was grounded — "Empirical mode (current)" / "intersection not initiation" are real — but two epigrams were confabulated; verified by grep). Overview updated to Build 0.3.26. Related: [[project_nascence_t2_consolidation]], [[project_nascence_t4_deliberation]], [[feedback_my_failure_modes]]. Social Consequence witness still task #15.

**SCHOLAR↔CURIOSITY EDGE BUILT 2026-06-16 (RESTART-REQ) — closing the deferred register's last clean buildable.**
The curiosity CLOSING loop (curiosity_node._write_output: pending_pursuit → look up → attach_finding) only ever
hit Wikipedia (`web_research.lookup`) — and lookup AUTO-falls-back to a RANDOM article on a term-miss. Found the
sharp failure: `term_from_question` needs a word ≥6 chars, so 'how does a lamp work' (lamp=4) yields NO term →
a RANDOM Wikipedia article got attached to that specific open question (noise, not an answer). Fix: external
FIRST but targeted-only — new `web_research.lookup_targeted` (no random fallback; `lookup` now = targeted or
random, unchanged for the grounding-twig path) → on a miss, consult the SCHOLAR (`scholar.consult_sync`, NEW sync
hot-lane parametric lookup mirroring web_research's blocking-urllib, think:false, fail-open). His OWN knowledge
answers his OWN question. PROVENANCE DISCIPLINE kept (the Scholar's law): the testimony is attached to the
frontier question PREFIXED "(from my own knowledge, not yet verified)" and is EPHEMERAL — NOT persisted as a
durable origin='research' external-fact memory (only the Wikipedia path does store_finding). So it expands what
he can reach (the sub-finding above: Scholar = a basis-expanding source) without becoming durable false-fact.
In-vitro PASS (targeted no-random; consult_sync parses + strips think + frames + fail-open). twig kind='scholar'.
This was the last cleanly-buildable non-evidence-gated item; most of the deferred register is now observe-only
instruments (§A) awaiting runtime — i.e. the natural restart inflection.
