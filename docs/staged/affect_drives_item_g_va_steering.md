# Affect Drives Item G: valence in retrieval (sub-path 2) before any activation steering (sub-path 1)

> Status: DEFERRED (parked). Sub-path 2 parked by D-1555 (travis, 2026-12-14): `VALENCE_RANK_SHADOW` off from the next restart after the J-6194 merge; reopen once a text-tone estimator passes. Shadow ranker (J-4403) and its rows kept. Sub-path 1 ruled NO (D-0862). Parent: `docs/plans/affect_drives.md` Item G.

```plan-state
stage: deferred
phase: sub-path 2 parked (D-1555): VALENCE_RANK_SHADOW=False, commit 1856be75 on jobrun/J-6194, takes effect after merge and next restart
verified: 2026-12-16
evidence_read: 2026-12-14
next: Nothing to do until a text-tone estimator reaches r 0.7 against hand labels (J-5087 line), or a later read shows useful tone-appropriate top-5 changes; G1 stays unbuilt (D-0862)
cluster: 6
```

## Current State — verified 2026-12-16
- **2026-12-16**: J-6250 (Claude): ROADMAP badge changed from shadow to deferred to match D-1555 (commit ec2dfeda); commit 1856be75 (flag off) is now on master.

- **2026-12-15**: J-6194 (Claude) applies D-1555 (travis, 2026-12-14): sub-path 2 PARKED. VALENCE_RANK_SHADOW set False in core/memory/store.py (commit 1856be75, branch jobrun/J-6194, restart-gated; unmerged at time of writing). core/valence_rank_shadow.py and data/valence_rank_shadow.jsonl are kept. Reopen if a text-tone estimator reaches r 0.7 or better against hand labels, or a later read shows the current term changing top-5 membership in a useful share of retrievals with tone-appropriate items.
- **2026-12-15** (F-7257): J-6161 (Claude): the close / reword / new-signal choice is the founder's (D-0862, D-0961 both his; D-0961's revisit condition has not fired), opened as D-1555 with Claude recommending close. F-7257: the term changed top-5 membership in 17 of 1189 v2 rows, a best-case signal at the same weight could have changed up to 570. Flag left on, nothing graduated. Apply job J-6194 waits on the ruling.

- **2026-12-14** (F-7194): J-5319 (F-7194): decoupled blind labels done on 20 negative + 20 positive retrievals. Term changes top-5 membership in 1 of 20 per half (neutral for neutral); stored valence is mood at encoding, not text tone. NOT graduable, nothing flipped. Follow-up J-6161 decides close / reword / new signal.
- **2026-12-08**: Plan truth check AUD-06: read of data/valence_rank_shadow.jsonl finds 967 v=2 rows, 55 with mood_valence above 0.3, so the F-6232 statement that no positive-mood row exists is out of date.

- **2026-11-30** (F-6232): J-5289 read of 389 v2 shadow rows (F-6232): term is sign-safe on negative mood (3 congruent / 0 opposite-sign promotions vs v1's 7x opposite-sign) but nearly inert (bonus <= 0.025); all strong-mood rows negative so elation side untested; no negative-spiral pattern; decoupled hub labels not obtained (Du up). Not graduable; nothing flipped.
- **2026-11-26** (F-5708): J-4940: shadow bonus v2 sign-sensitive built on branch jobrun/J-4940 (restart-gated merge); v1 evidence restarts

### What we have
- Sub-path 2 shadow ranker is built: `core/valence_rank_shadow.py` (J-4403, D-0862 part 1), hooked in `core/memory/store.py` behind `VALENCE_RANK_SHADOW` (False since J-6194, D-1555). While on, it logged to `data/valence_rank_shadow.jsonl`; the rows are kept.
- D-0862 ruled: bounded valence term in retrieval behind shadow YES; activation steering NO (sub-path 1 is not to be built). The raw `valence` column exists (`core/memory/store.py:713`).
- Naming drift: this plan says flag `VALENCE_RANK`; the code flag is `VALENCE_RANK_SHADOW`.

### What we need
- Reopen condition (D-1555): a text-tone estimator reaching r 0.7 or better against hand labels (J-5087 line), or a later read showing the current term changing top-5 membership in a useful share of retrievals with tone-appropriate items.

### What we're doing next
- Nothing on sub-path 2 while parked. G1 stays unbuilt per D-0862.

## 1. What it is
Affective retrieval is flattened: `felt_text()` -> MiniLM loses sign and magnitude (core/memory/store.py:708-714 says so).
The raw `valence` scalar column exists.
- G2 (first, M): add a numeric term `|valence_query - valence_fragment|` to the retrieval ranker, shadow-ranked first.
- G1 (last, L): inject a valence direction into generation activations scaled by `mood.current_valence()`
  (arXiv 2510.11328 / 2604.03147). Needs hidden-state access the local backend may not expose; identity-drift risk HIGH.

## 2. Where G conflicts with D-0434
- G1 conflicts. D-0434: Du learns he is wrong only by losing; gauges never reach him, even rendered in body words. Steering
  takes a gauge (`mood.current_valence`) and acts on his output without his knowledge and without any consequence he can
  lose to. It is not a readout (he sees nothing), but the tone of his speech is set by a number upstream of him. It also
  needs a decoupled judge (a steered output scored by the affect system is circular). Treat as outside D-0434 unless the
  founder rules otherwise. This plan's posture: do not build G1.
- G2 mostly does not conflict. No readout, no injected line; he simply meets different memories, as in human
  mood-congruent recall. Edge: current mood becomes a hidden selection pressure on recall, so dread could bias recall toward
  dread (a spiral). Mitigate: bounded weight (term capped to a fraction of the score), a cap on negative congruence, and an
  opposite-valence floor so incongruent items still surface.

## 3. Dosed coupling (D-0149)
- Loop published: the existing mood valence tuple `(valence, ts)`, read per query; no new publisher.
- Dose: a bounded additive term (cup), not a re-ranking mode; capped weight; no mesh with affect-driven drives.
- Habituation guard: the opposite-valence floor plus a monitored congruence rate.
- G1, if ever: dosed per generation, probability-gated, never continuous, with a kill flag; held behind its decide.

## 4. Shadow-first plan (G2)
Locate the ranker first (shared hot path; udms dossier before editing). Shadow-log both orderings for about 3 days to
`data/valence_rank_shadow.jsonl` (query, mood valence, top-k with and without the term, rank deltas).
Graduation: manual review of 20 retrievals shows sign-appropriate memories (a dread query stops pulling elation);
congruence rate within a band; no rise in negative-spiral signals; judged by a decoupled reader. Test: a -0.8 query ranks a
stored -0.8 fragment above a +0.8 one with identical text embedding. Flag `VALENCE_RANK`, default off.
After G2 proves the scalar is load-bearing, G1 would need its own plan and decide; not staged here.

## 5. Obligations
G2 is ranker code, not a prompt: no SEEDS change; confirm no new prompt site. G1 needs hidden states, which local Ollama
backends do not expose cleanly, so G1 likely means a different backend: out of scope.

## 6. Order and risk
Third. G2 is M effort and depends on Item A (live, holding) having shown the scalar matters. Risk: G2 medium (spiral, hot
path); G1 high (identity drift, D-0434 conflict).

## 7. Open decides
One decide with two parts: mood-congruent retrieval and its weight cap; activation steering ever. Id in the job note.
