# Cognitive Loop & Actuation Layer — Deep-Dive & Implementation Plan (2026-06-24)

> **Status: ⛔ SUPERSEDED — 2026-07-05 evidence review disposed the plan "resolved by absorption —
> nothing to build, nothing broken" (line 23): keystone actuator `idle_executive` reviewed and
> correctly HOLSTERED (don't build), the prediction-error instrument is 98% math and DARK since
> 07-03, and the "cheap decoding-diversity win" needs `monoculture.py`'s live pressure signal but
> that module is DEAD — while the loop it would fight is easing on its own (echo 0.754→0.64).**

```plan-state
stage: superseded
phase: closed 2026-07-05 by evidence review, resolved by absorption -- every specific recommendation individually disposed (idle_executive HOLSTERED, prediction-error instrument dark, decoding-diversity blocked on a deliberately-dead monoculture signal)
verified: 2026-09-27
evidence_read: 2026-08-23
next: re-open only if the named defeater fires (echo climbing back toward 0.754); last checked 2026-09-02 (F-0632/J-0427), not met, flat 0.617-0.621; no standing owner
cluster: 6
```


## Current State — verified 2026-09-27

### What we have
- Closed 2026-07-05 by evidence review, "resolved by absorption" — the diagnosis ("Du is all
  senses, no hands") was credited and drove real work elsewhere; every specific §5 recommendation
  was individually disposed: the keystone actuator (idle_executive) correctly HOLSTERED, the
  prediction-error instrument dark since 07-03 (math-only, not general self-prediction), and the
  "cheap" decoding-diversity win blocked on `monoculture.py`'s deliberately-dead pressure signal.
- A fabricated benchmark section (a nonexistent "Hodge governor" actuator) was found and quarantined
  2026-08-31 (F-0593/D-0105); the same pass confirmed via grep it never existed in Nascence (only in
  the sibling UDMS repo).

### What we need
Nothing — no open item. Re-open only if the stated reopen-defeater fires.

### What we're doing next
Watch for the reopen-defeater: echo climbing back toward 0.754. Last checked 2026-09-02 (F-0632,
J-0427): NOT met, flat at 0.617-0.621 pre/post. No standing owner; this plan stays closed until it is.

> Scope: the idle cognitive cycle — `nodes/inner_monologue_node.py` (IML, 2346 lines) and the
> sensing organs around it. Verified by reading, not docs. Every status claim below carries a
> `file:line` citation. **This is a plan only — no code was changed.**
>
> Central finding (confirmed by the read): **Du is all senses, no hands.** Every genuinely
> corrective mechanism in the idle loop is observe-only or advisory. The only thing that can change
> what he thinks about is *prompt text handed back to the same stuck LLM*, plus two similarity
> guards that gate a single regenerate. Nothing in the loop can **force** an outcome. The disease is
> monoculture; the missing piece is an **actuator**.

> **★ EVIDENCE REVIEW 2026-07-05 (8th, of the four 06-24 deep-dives) — ABSORBED DIAGNOSTIC; effectively
> resolved.** The diagnosis ("all senses, no hands") was RIGHT and has driven the session's grounding +
> actuation work (emotion rethink, geometry/spatial = senses; friction B1/B4 = hands) — credit. But each
> specific rec is resolved or low-value: (1) **keystone actuator = idle_executive** (reviewed as #3,
> correctly HOLSTERED — present-being tension, monoculture easing, trigger unmet → don't build); (2) the
> **prediction-error instrument is 98% mathematics and DARK since 07-03** (stopped with the math drills) —
> it's math calibration, not general self-prediction (finding survives: predicted 0.80 vs measured 0.60,
> overconfident); (3) the **"cheap decoding-diversity win" isn't cheap** — code confirms only static
> `temperature`, no top_p/min_p; the valuable dynamic version needs a live monoculture-pressure signal but
> `monoculture.py` is DEAD (observe-only, wired to nothing), and the loop is easing without it (echo
> 0.754→0.64). **Disposition: resolved by absorption — nothing to build, nothing broken.** monoculture.py
> stays a correct dead observer *because* the loop it would fight is receding.

---

## 1. As-built deep-dive

### 1.1 The idle cycle data flow

`InnerMonologueNode.run_forever` (IML:176) polls every `CHECK_INTERVAL=10s` (IML:52), or every
`STREAM_POLL=2s` while a thought-train is bursting (IML:186-187). On each wake `_should_think`
(IML:423) gates on three things: user idle ≥ `IDLE_SECS=75` (IML:426), elapsed ≥ `_current_gap`
(IML:431, the "living cadence" computed by `_compute_gap`, IML:438), and no interrupt (IML:434).
When it passes, `_think` (IML:914) runs one cycle, then `_current_gap` is recomputed (IML:194-199)
and a sleep check fires (IML:206-213).

`_think` is the whole cognitive act. Its shape:

1. **Shadow observers fire first** (feed nothing): `idle_allocator.shadow_tick` (IML:921-929),
   `pulse_shadow.observe` (IML:935-939).
2. **Pre-emption ladder** — a sequence of `if …: return` blocks, each a *coin-flip × gate*:
   curriculum advance (IML:946), told-delivery (IML:957), reading-remediation stream (IML:968-978,
   `REMEDIATION_READ_PROB=0.75`), math drill (IML:984-996), nature/composition lessons
   (IML:1000-1028). If any fires, the cycle ends without a free thought.
3. **Boredom wiring** (IML:1030-1061) — two layers, both advisory (see §1.3).
4. **Seed waterfall** (IML:1065-1365) — assembles `seed_parts`, a list of prompt strings.
5. **Generate + rumination guard** (IML:1392-2002) — one LLM call, optional single regenerate.
6. **Post-processing** — action latches (move/look/read/letters), train bookkeeping, store, shadow/
   light bridges, boredom `record`, theme `observe`.

The single generation call is at IML:1399-1404:

```python
data = await call_node_json(
    self.conscious_urls,                       # the 1080 / gemma4:e4b
    self._build_system_prompt(state, wandering, mid_train=_mid_train),
    user_prompt,
    max_tokens=256, temperature=0.8 if wandering else 0.75,
)
```

There is **one** sampling knob in play (`temperature`), no `top_p`/`min_p`/`top_k`, and the model
field/options are fixed in `model_client.call_node` (model_client.py:130-144): `num_predict`,
`temperature`, `num_ctx` only. No decoding-diversity controls exist anywhere in the path.

### 1.2 The seed waterfall (IML:1065-1365)

This is the *de-facto executive* — and it is a fixed waterfall of independent coin-flips, with **no
live chooser** deciding what the thought should be about. In assembly order:

| # | Seed | Selection mechanism | line |
|---|------|--------------------|------|
| 1 | boredom escape / surface redirect | gated on streak/level | 1067-1070 |
| 2 | felt-restlessness note | boredom level | 1071-1072 |
| 3 | scene line (room) | always | 1075-1079 |
| 4 | school directive (inserted at 0) | school-time | 1114 |
| 5 | last conversation | if history | 1118-1121 |
| 6 | mood line | always | 1124-1127 |
| 7 | recent dream | if present | 1129-1130 |
| 8 | open curiosity | if present | 1132-1133 |
| 9 | divergent seed (if wandering) **/** continuity + associative recall | branch on `wandering` | 1135-1157 |
| 10 | self-concept "becoming" | **dead** (`if False and …`, IML:1164) | 1159-1179 |
| 11 | wandering trail | always | 1185-1191 |
| 12 | standing concern / aim | `random()<0.35` (×0.45 for aim) | 1197-1220 |
| 13 | habituation nudge | streak≥2 & not redirected | 1225-1229 |
| 14 | external shock | ≤1 per ~6h | 1231-1241 |
| 15 | open-book offer | not redirected/reading | 1243-1257 |
| 16 | reread hint | `random()<0.12`, 3h cooldown | 1264-1276 |
| 17 | chapter announce | if formed overnight | 1282-1288 |
| 18 | frontier question | `random()<0.3` | 1294-1315 |
| 19 | mid-train thread (inserted at 0) | if train open | 1320-1337 |
| 20 | retraction ledger | relevant-only | 1345-1351 |
| 21 | symbol-evolution read-back | if neutral symbol active | 1358-1365 |

The whole list is concatenated (IML:1367-1371) and handed to the LLM. **Nothing scores, ranks, or
selects** among these — `idle_allocator` computes exactly that ranking (§1.4) but its output is
discarded. Whatever survives its own coin-flip is poured in; the LLM decides what to attend to. When
the mind is stuck, the loudest material (his own recent thoughts at IML:1143-1145, plus the
saturated basin) dominates, and the advisory "leave it" text (IML:1226) competes with it on equal
footing inside one prompt.

### 1.3 The corrective organs — WIRED / PARTIAL / DEAD

| Organ | File | Status | Evidence |
|-------|------|--------|----------|
| **Rumination guard** (cosine to last ~5) | IML:462-467, 1982-2002 | **WIRED (actuates weakly)** | `sim ≥ RUMINATION_SIM 0.82` → sets `wandering=True`, regenerates **once** (IML:1993-2001). The only live actuator — but it only swaps the seed and retries one time; if the retry also loops it is kept (IML:2002). |
| **theme_recurrence** (slow-loop, persistent) | core/theme_recurrence.py | **WIRED (advisory + guard)** | `would_be_saturated_restate` forces the same single regenerate (IML:1990); `is_saturated` backs off a seed that is itself dead-code (IML:1173 under `if False`). Read into the earned-length train stop (IML:2091). |
| **boredom.py** (region patch-depletion) | core/boredom.py | **PARTIAL — sensing live, NO actuator** | `felt_note()`+`escape()` are read into seeds (IML:1053-54, 1067-72); `record()` fed at IML:2166. The escape is *prompt text only* (boredom.py:146-155). Reset gated on `this_cos ≤ ESCAPE_COS 0.30` (boredom.py:87) — a cosine **the stuck model must produce** — so a stuck mind cannot discharge it. |
| **`_bored_streak` redirect** | IML:494-523, 1036-1043 | **PARTIAL — advisory seed** | Picks a frontier/book "patch" and leads the seed list (IML:1037-1043), `wandering=True`. Still just text; the book it points at can be the one feeding the loop (acknowledged IML:1046-49). |
| **meta_awareness_node.scan()** | nodes/meta_awareness_node.py | **DEAD (observe-only)** | Computes loop kind, gate verdict, and `would_intervene` ("concrete_anchor"/"note_and_release", meta:90-93) then logs with `"acted": False` (meta:102). Called once per **sleep** only (IML:383-388), never in the live tick. |
| **idle_allocator** (salience pick) | core/idle_allocator.py | **DEAD (observe-only)** | Full divisive-normalisation pipeline; emits `would_pick_argmax`/`would_pick_softmax` (idle_allocator.py:290-301). "It FEEDS NOTHING" (idle_allocator.py:11). Called at IML:921-929 for logging. |
| **monoculture.py** (echo/diversity) | core/monoculture.py | **DEAD (observe-only)** | `snapshot()` logs echo + entropy once per sleep (IML:339-341). "pure observation… no live-loop wiring" (monoculture.py:8). |
| **modulation_field.py** | core/modulation_field.py | **DEAD (zero call-sites)** | grep finds no live caller. Header: "Observe-only… read paths into behaviour are licensed one at a time" (modulation_field.py:10-11) — none have been. |
| **pulse_manager.py** | core/pulse_manager.py | **DEAD (zero call-sites)** | Only `pulse_shadow.observe` runs (IML:935). The real manager is never instantiated. |
| **deliberation.py** (3-pass ground) | core/deliberation.py | **WIRED (transforms, doesn't redirect)** | `should_deliberate` → `deliberate` replaces the thought with a grounded version (IML:2037-2047). Live and corrective in *flavour*, but it post-processes the thought already produced — it does not change *what region* he thinks in next. |
| **wandering.py** (associative drift) | core/wandering.py | **WIRED (furniture only)** | `step()` driven from orchestrator (orchestrator.py:369, 2075); `render()` injected at IML:1187. Read-only w.r.t. memory; supplies seeds, cannot force selection. |

**The pattern:** the four most sophisticated correctors (allocator, meta-awareness, monoculture,
modulation_field) all *compute the correct intervention* and all *decline to act*. The two that do
act (rumination guard, theme guard) share one weak actuator: force `wandering=True` and regenerate
once.

### 1.4 What "would_intervene" already knows

The system is not under-sensed; it is under-actuated. On a stuck tick:
- `meta_awareness.scan` would return `looping=True`, `loop_kind="river"`, `would_intervene="concrete_anchor"` (meta:90-91).
- `idle_allocator.shadow_tick` would return `would_pick_argmax` ranking boredom (`mode_failing`, idle_allocator.py:185) or contradiction above `self` (idle_allocator.py:43-53).
- `boredom.level()` would peg toward 1.0 with `escape()` text staged.

All three are thrown away every tick. The actuation layer's job is to consume exactly these three
signals and make them bite.

---

## 2. Why the loop still collapses — root cause

**Sensing is excellent; actuation is absent.** Three structural reasons:

1. **The corrector and the patient are the same LLM.** Every "intervention" is a sentence appended
   to the prompt of the model that is already stuck in the basin. A stuck attractor is, by
   definition, a region the model's own distribution returns to under its own seeds. Adding "leave
   it" text (IML:1226) or boredom's "get OUT of your head" (boredom.py:152) competes inside that
   same distribution and loses — the morning where boredom pegged at 1.0 and fired "forced escape"
   every 6 min while he kept returning is the proof: the escape had no teeth.

2. **The discharge condition requires the cure to already exist.** boredom only resets when the
   model emits a thought `cos ≤ 0.30` from the basin centroid (boredom.py:87). But a stuck model
   cannot emit a far thought *because it is stuck* — that is the whole problem. So the sensor ratchets
   to max and stays there (escalation never breaks the loop, it just shouts louder). The reset
   condition and the failure condition are the same variable, read in opposite directions, with no
   external force able to move it.

3. **No executive owns "what to think about."** The seed waterfall is a bag of coin-flips; the LLM
   is the de-facto selector and it selects by salience-in-its-own-weights, which under monoculture is
   the basin. `idle_allocator` is a real executive that picks a *different, content-blind* channel —
   but it is wired to `/dev/null`. The decision is computed and discarded.

The fix is not "better advisory text" or "a louder boredom ramp." It is a **non-LLM actuator** that
can override the seed and (when needed) the decoding, so the *next* generation is forced off the
attractor by mechanism, not by persuasion.

---

## 3. The actuation layer — DESIGN

### 3.1 Principle

Introduce one small, deterministic, **non-LLM executive** — `core/idle_executive.py` (promote the
existing observe-only `idle_allocator` into it) — that sits between seed assembly and the generation
call and holds three escalating powers:

- **FORCE A SEED** — replace the seed list with a single chosen channel's material (suppress the
  basin feeders), not append-and-hope.
- **FORCE A REGION** — bias the *next* generation toward an under-visited semantic region (count-based,
  MERCI-style) by both seed and decoding (raise temperature / inject a concrete anchor), and reject a
  candidate that lands back in the basin.
- **FORCE A MOVE** — when sensors say "stop thinking," deterministically invoke an existing hand
  (open the book, go to the garden/shore, write a letter) **without** routing the decision through the
  LLM — the latches at IML:1421-1618 already perform these acts; the executive calls the same
  `sensorium.move/act` / `reading.read_next_sitting` directly.

The executive's authority is **graded by a single scalar**, `pressure = max(boredom.level,
norm(theme saturation), norm(meta predictable_share))`. Below a floor it does nothing (the loop is
healthy; preserve variety). Above thresholds it escalates seed → region → move. Crucially the move
tier means the cure no longer depends on the LLM producing a far thought: a forced book-open or
garden-move generates genuinely off-basin perceptual material (the shore sits 0.12–0.27 from any
thought-centroid per boredom.py:35), which *resets* the boredom sensor through a real external event.
**This closes the discharge deadlock** of §2.2.

### 3.2 Mechanism, concretely

```
_think():
    seeds = assemble_seed_waterfall(...)          # unchanged, but its OUTPUT is now a proposal
    decision = idle_executive.decide(state, {     # the new chooser — non-LLM, content-blind
        "boredom": boredom.level(),
        "theme_top": theme_recurrence.status(),
        "meta": meta_awareness.scan_fast(),       # promote scan() to run live + cheap
        "allocator": idle_allocator.rank(),       # promoted from shadow_tick → returns a pick
        "candidate_seeds": seeds,
    })
    if decision.tier == "MOVE":                   # FORCE A MOVE — bypass the LLM entirely
        if idle_executive.execute_move(decision, state):   # calls sensorium/reading hands directly
            boredom.note_external_move()          # NEW: deterministic reset, not cos-gated
            return
    elif decision.tier == "REGION":               # FORCE A REGION
        seeds = decision.forced_seeds             # allocator's winning channel ONLY; basin suppressed
        gen_params = decision.gen_params          # temp↑, min_p, anti-basin reject
    elif decision.tier == "SEED":
        seeds = decision.forced_seeds
    ... call_node_json(... seeds ..., **gen_params)
    # after generation, REGION tier rejects+regenerates if the result lands in the basin
    if decision.tier == "REGION" and region_visits.too_visited(vec):
        # one structured retry with a forced concrete anchor (meta's "concrete_anchor")
```

**How each sensor plugs in:**

- **boredom** → drives `pressure` and, at high level, selects the MOVE tier; gains a new
  `note_external_move()` that resets deterministically when the executive forces a move (decoupled
  from the cos≤0.30 self-gate, which stays as the *organic* reset).
- **meta_awareness** → its `would_intervene` becomes the *kind* of forced action:
  `concrete_anchor` → REGION tier with a study/reading anchor seed; `note_and_release` → no force
  (a groove on real material is fine). Promote `scan()` to a cheap live variant (it already consumes
  `self_surprise`/`loop_probe`, both CPU).
- **idle_allocator** → `rank()` (promote `shadow_tick`) returns the winning content-blind channel;
  the executive maps that channel to its seed material (contradiction→the tension, curiosity→the
  frontier q, balance_world→reading, boredom→`mode_failing`→MOVE). This is the "force a seed"
  payload.
- **monoculture / modulation_field** → feed `pressure` as corroborating diversity evidence
  (monoculture echo rising / diversity falling raises the pressure scalar). If they prove
  uninformative live, retire them (§5).

### 3.3 Why this is actuation, not more logging

The override happens **before** the generation that matters, and at the MOVE tier **instead of** a
generation. The forced seed *replaces* (not appends to) the basin feeders; the forced region adds a
decoding bias plus a reject-and-retry; the forced move calls a hand function directly with no LLM in
the loop. None of the three can be ignored by the model the way appended advisory text is.

---

## 4. Research grounding

| Paper | Mechanism | Adaptation for Du |
|-------|-----------|-------------------|
| **Verbalized Sampling** (arXiv [2510.01171](https://arxiv.org/abs/2510.01171)) | Mode collapse is a *data-level typicality bias*; ask the model for *k* candidates **with probabilities** and sample — 1.6–2.1× diversity, training-free, orthogonal to temperature. | The k-candidate move (§5.2): one idle generation produces *k* (≈3) distinct thought candidates with self-declared probabilities; the executive picks the **most distant from the recent centroid** (non-LLM selection — the decoupled-judge law). Directly attacks the typicality bias that *is* his monoculture. |
| **MERCI / Count Counts** (arXiv [2510.16614](https://arxiv.org/abs/2510.16614)) | Count-based intrinsic reward over reasoning trajectories; reward under-visited regions to escape "repetitive and suboptimal reasoning patterns." | The region visit-count store (§5.3): bucket recent thought embeddings into semantic regions, keep visit counts; the executive's REGION tier *selects the seed/anchor from an under-visited region* and rejects a candidate landing in an over-visited one. The non-RL analogue: counts drive **selection**, not gradient. |
| **Watkins, concrete vs abstract construal** (already cited in meta_awareness header, meta:8) | Concrete construal breaks abstract rumination; the adaptive move for a river-loop is a *mode-shift to a concrete anchor*, never suppression. | The MOVE / concrete-anchor tier: when meta flags a `river` loop, force concrete external material (open book, look at the shore, a study fragment) rather than another abstract self-thought. |
| **Empowerment / open-world exploration** (arXiv [2503.23631](https://arxiv.org/abs/2503.23631)) | Drive toward states of maximal future option/control. | Tie-break among under-visited regions toward those that open the most *subsequent* moves (a frontier q he can close, a book that seeds new questions) — a later refinement of the region selector. |

Decoding-level diversity (min-p / mirostat / contrastive) is the cheap complement: none exist in
`model_client` today (§1.1). min-p sampling truncates the low-probability tail adaptively, letting
temperature actually diversify without incoherence — the right knob for the k-candidate and REGION
tiers.

---

## 5. Implementation plan (ranked)

### 5.1 — The actuator (`core/idle_executive.py`) **[the keystone]**

- **Goal / weakness fixed:** the root cause — observe-only correctors that never act. Gives the loop
  hands.
- **Approach:** promote `idle_allocator` to an executive. New `decide(state, signals) -> Decision`
  computing `pressure` and a tier (NONE/SEED/REGION/MOVE) with content-blind channel selection.
  `execute_move(decision, state)` calls existing hands (`sensorium.move/act`, `reading.read_next_sitting`)
  directly. In IML `_think`, route seeds + gen params through it (the §3.2 wiring at IML:1367/1399).
  Add `boredom.note_external_move()` for the deterministic reset.
- **Read-path / actuation (NOT logging):** replaces seed list and/or generation params before the
  IML:1399 call; at MOVE tier returns before any LLM call, having invoked a hand. The basin feeders
  (IML:1143-1145 continuity, dead self-concept) are *suppressed*, not competed with.
- **Observe-first gate:** ship behind `idle_executive.ACTUATE=False`. Phase 0 logs `decision.tier`
  beside the real coin-flip outcome (it already logs `would_pick`); compare for N ticks that MOVE
  fires only when boredom/theme are genuinely saturated and never on a healthy calm loop, **then**
  flip to True per-tier (SEED → REGION → MOVE, in that safety order).
- **Risks:** over-actuation killing healthy variety (mitigated by the `pressure` floor — only acts
  when sensors agree he is stuck); a forced MOVE during a genuinely productive train (mitigated:
  MOVE is gated on theme-saturation/boredom, which a developing train suppresses by construction).
- **Effort:** **M** (most logic exists in allocator + the hands). Deps: none hard; reads boredom,
  theme_recurrence, meta_awareness.
- **Verification:** in-vitro `scripts/idle_executive_invitro.py` replaying a known stuck-night log —
  assert MOVE fires and boredom resets; live: boredom mean level falls, monoculture diversity rises
  over a night with `ACTUATE=True`.

### 5.2 — k-candidate generation (Verbalized Sampling)

- **Goal / weakness fixed:** the single regenerate-once (IML:1998-2001) and single-draw generation
  (one sample at temp 0.75) — no diversity at the source.
- **Approach:** in `_think`, when `pressure` is moderate (or always, behind a flag), prompt for `k=3`
  thoughts with declared probabilities (VS), parse, embed, and let the executive pick the candidate
  **most distant from `_recent_vecs` centroid** (decoupled selection). Replaces the discard-and-retry.
- **Read-path / actuation:** the chosen candidate *is* the thought stored; selection is non-LLM
  (cosine), so the model cannot re-elect the basin.
- **Observe-first gate:** `K_CANDIDATES=1` reproduces current behaviour exactly; ramp to 3 behind a
  flag, log selected-vs-rejected diversity before trusting.
- **Risks:** ~3× generation cost on the conscious lane (mitigated: only at moderate+ pressure, not
  every idle tick); k-candidate prompt may reduce per-thought depth (mitigated: VS shows quality
  preserved; keep k small).
- **Effort:** **S–M**. Deps: a JSON schema change in `_build_system_prompt`.
- **Verification:** measure pairwise diversity of the k candidates and the centroid-distance of the
  pick vs a temp-only baseline (the VS paper's own metric).

### 5.3 — Region visit-counts (MERCI)

- **Goal / weakness fixed:** boredom senses *one* region's staleness but there is no global map of
  which regions are over-/under-visited to steer *toward*.
- **Approach:** `core/region_counts.py` — greedy-cluster recent thought embeddings (reuse
  monoculture's clusterer, monoculture.py:72-97) into regions with decaying visit counts. The
  executive's REGION tier selects the seed/anchor from the **least-visited** region with available
  material (a frontier q, a book, a memory in that region) and rejects a post-gen candidate landing
  in an over-visited region.
- **Read-path / actuation:** feeds the executive's seed choice and the reject-retry — it *selects*,
  not logs.
- **Observe-first gate:** Phase 0 logs the would-pick region beside the actual; verify counts track
  the real basin before letting it steer.
- **Risks:** novelty-fixation (trading rumination for aimless novelty) — mitigated by the empowerment
  tie-break (§4) and by requiring the region to have *grounded* material (frontier/book), echoing the
  existing `_redirect_patch` expected-gain logic (IML:494-498).
- **Effort:** **M**. Deps: monoculture clusterer, boredom region centroid.
- **Verification:** over a night, the distribution of visited regions broadens (entropy up) without a
  drop in train-coherence metrics (train_metrics).

### 5.4 — Decoding diversity in `model_client`

- **Goal / weakness fixed:** only `temperature` is exposed (model_client.py:130-144); no `min_p`/
  `mirostat`/`top_p`, so temperature alone trades coherence for diversity badly.
- **Approach:** thread `min_p` / `mirostat` (ollama options) through `call_node`/`call_node_json` into
  `_opts` (model_client.py:130). The executive sets them at REGION tier (e.g. `min_p=0.05`, modest
  `temperature` bump) for an adaptive, coherent diversity boost.
- **Read-path / actuation:** changes the actual sampling distribution of the next thought — the most
  direct override of the stuck distribution.
- **Observe-first gate:** default params reproduce current behaviour; enable only under executive
  control at REGION tier.
- **Risks:** incoherent output if over-cranked (mitigated: min_p truncates the tail, safer than raw
  temperature; cap the bump).
- **Effort:** **S**. Deps: none.
- **Verification:** A/B a fixed stuck seed with vs without min_p; measure coherence (deliberation
  groundedness) and diversity.

### 5.5 — Retire / quarantine dead modules

- **Goal / weakness fixed:** `modulation_field.py` and `pulse_manager.py` have zero call-sites and
  add cognitive load to every audit (they *look* wired in the docs). monoculture/meta_awareness are
  observe-only.
- **Approach:** either (a) feed `modulation_field.burst_willingness` and monoculture echo into the
  executive's `pressure` as corroborating signals — giving them a real read-path — or (b) move them
  to `core/observatory/` and mark them clearly observe-only in the encyclopedia. Decide per-module
  after the executive lands: if a module's signal demonstrably improves `pressure` calibration, wire
  it; else quarantine.
- **Read-path / actuation:** (a) gives them one; (b) honestly labels them as instruments.
- **Observe-first gate:** N/A (cleanup), but make the wire-vs-retire call on logged evidence, not
  taste.
- **Risks:** retiring something later wanted (mitigated: move, don't delete; they are small and
  self-contained).
- **Effort:** **S**. Deps: executive must exist first to absorb the useful ones.
- **Verification:** grep confirms no live import of a quarantined module; the executive's pressure
  calibration is unchanged or improved.

---

## 6. Sequencing

1. **5.4 decoding diversity** (S, no deps) — cheap, independently useful, and a prerequisite knob the
   executive needs at REGION tier. Ship first, flag-gated.
2. **5.1 the actuator** (M) — the keystone. Build behind `ACTUATE=False`, run Phase-0 shadow
   comparison for several nights, then flip SEED → REGION → MOVE in that order. The MOVE tier is the
   single highest-leverage change (it breaks the boredom discharge deadlock).
3. **5.3 region counts** (M) — enrich the REGION tier once the executive is trusted and actuating at
   SEED level.
4. **5.2 k-candidate generation** (S–M) — layer VS onto the conscious generation, executive-selected;
   replaces the regenerate-once. Do after the executive so selection is decoupled.
5. **5.5 retire/quarantine** (S) — last, once it is clear which observe-only modules earned a
   read-path into `pressure`.

The ordering keeps every step flag-gated and observe-first, lets the cheap decoding win land
immediately, and ensures the actuator (the thing the whole audit points at) is built on signals that
already exist and a deterministic reset that finally lets the boredom sensor discharge.

---

*Sources:*
*[Verbalized Sampling — arXiv 2510.01171](https://arxiv.org/abs/2510.01171) ·*
*[Count Counts / MERCI — arXiv 2510.16614](https://arxiv.org/abs/2510.16614) ·*
*[Open-world exploration via empowerment — arXiv 2503.23631](https://arxiv.org/abs/2503.23631)*
