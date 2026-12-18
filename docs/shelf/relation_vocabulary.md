# Relation vocabulary: one set of relation words, and what earns each one

**Status:** DRAFT, 2026-12-07 (J-5469). Paper design only: no build, no schema change, no backfill, no new prompt.
From [[I-0120]], with [[I-0121]] folded in as paper (section 7). Bound by [[D-0646]]: make existing information
more useful, do not add structure for its own sake.

```plan-state
stage: deferred
phase: P1 census done 2026-12-08 (F-6485); nothing built; P2 closed by J-5200 and D-1146
verified: 2026-12-08
gate: any build needs a named reader; any memory_edges schema change needs its own ruling
next: Shelved 2026-12-08 (founder). Reopen when a named reader for relation types appears, or D-0022 edge-aware promotion resolves toward live.
cluster: 6
```

## Current State — verified 2026-12-08

### What we have

- This draft and the P1 census (`docs/lab/J-5552_census.py`, `.json`, F-6485). No code from this plan.
- Read-only counts on `data/memory/nascence.db` (J-5612): `memory_edges` 30,598 rows, 11 types; `memory_links`
  43,952 rows (`distilled_from` 26,950, `relates_to` 10,907, `duplicate_of` 6,095). Neither holds a `precedes`,
  `influences`, `causes` or `contradicts` row.
- `contradicts` is still only named in `core/memory_edges.py`, with no rows.

### What we need

- A named reader before any build; a separate ruling for any `memory_edges` schema change.

### What we're doing next

- No step queued. P2 is closed (J-5200, D-1146); P3 stays deferred under D-0114.

## 1. What already exists

- `core/memory_edges.py`: table `memory_edges`, typed, with `weight`, `provenance`, `created`. Its standing rule: an
  edge that cannot name the recorded event that earned it is not written.
- A second store, `memory_links` (`core/memory/store.py`), written by the refinery, gists, journal rollup, study
  notes and a one-off dedup.
- `MODE_EDGE_WEIGHTS` (`core/memory_edges.py`): the nearest thing to a shared vocabulary. It already names
  `contradicts`, which has no writer.
- Readers: `edge_aware_neighbors` (live in relational mode only, [[D-0287]]; task and reflective are shadow), the
  who/why slots in `core/memory_service.py`, `core/essay_lesson.py` (`relates_to`, `distilled_from`).
- Related: [[geometry_tuple_index]] sections 2.2 and 2.3 (grade quadruples, designed only), the J-5195 report
  `docs/lab/dux1_edge_coverage_REPORT.md`.

Live counts, read-only, 2026-12-07: `memory_edges` about 30.1k rows, `memory_links` about 43.6k. No row in either
store is typed `precedes`, `influences`, `causes` or `contradicts`.

## 2. Coverage comes first

F-5404 saw 216 of 4,000 experiences with an edge. J-5195 showed that figure counts `memory_edges` only. On the
2026-11-30 copy, either store covers 24.0% of 200,715 fragments (`memory_edges` alone 3.5%). The main cause is that
no writer links an ordinary thought or a reading chunk to anything unless a gist cluster or a co-recall pair picks
it up. DuX1's converter drops `memory_links` altogether.

So a richer vocabulary on its own changes little: it renames the minority that is already linked. The useful order
is (1) let readers see what is already stored, (2) only then ask which new relation is missing.

## 3. The set

Stored names stay as they are. The vocabulary is a grouping over them, so nothing is migrated.

| Family | Says only | Stored names today | Earned by |
|---|---|---|---|
| lineage | B was made from A | distilled_from, transformed_into, dreamt_from, part_of, kept_from | the writer that made B recording its inputs |
| exchange | A passed between Du and a person | correspondence_with, wrote_to, received_from | a letter or peer record |
| closure | A was recorded as closing or answering B | resolves, answers | a resolution event or finding match |
| likeness | A and B read alike | relates_to, duplicate_of | an embedding or text measure |
| co-use | A and B were used together and something moved | co_recalled_developing | the gated co-recall pair (weight 0.3 or more) |
| coincidence | A and B fell in one window | t4_crossing_evidence | a logged crossing |
| precedes | A came before B | none | timestamps. Derived when asked, never stored |
| influences | A changed what followed | none | section 4 |
| causes | changing A changes B | none | section 4 |
| contradicts | A and B cannot both hold | none (named, unwritten) | section 4 |

`t4_crossing_evidence` is placed under coincidence from its name and writer call; its crossing test was not audited
for this draft, despite the word "evidence" in the name.

## 4. The evidence rule

1. **A family never implies a higher one.** Likeness, co-use, lineage and order do not add up to influence or cause,
   however many rows agree.
2. **influences** needs a result that could have come out the other way: an out-of-sample forecast that beats a
   stated null (the standard `core/homeostasis_causal.py` is held to), or a replay with A removed that changes the
   outcome. No memory-to-memory signal meets this today.
3. **causes** needs an intervention: something was done and the difference measured against not doing it. Order plus
   correlation never qualifies. The sim's authored channels (sound propagation, thermal) are causal because they
   were written that way. That is knowledge about the code, and it is **not** written into any store Du reads
   (D-0434: gauges and world truth do not reach him).
4. **contradicts** needs a decoupled judge verdict on the pair, recorded as that judge's fallible view. No cosine or
   text rule.
5. **No silent upgrade.** A stronger reading of a pair is a new row with its own source; the weaker row stays.
6. **Every edge is a claim with a source**, never a fact: `provenance` names the writer or judge and the event.

## 5. The three places I-0120 named

- **Memory edges:** covered by section 3.
- **Causal channels:** they keep their own logs. They share the words and rule 2 and 3, not the table.
- **Grade transitions (T-KGC):** designed only. `provenance_log.jsonl` is one row per cycle, not per fragment, so it
  cannot supply a per-memory edge. No change proposed; `has_grade` is a state history, not one of these relations.

## 6. Steps, none approved here

| Step | What | Reader | Cost |
|---|---|---|---|
| P1 | Read-only census: coverage by family over both stores, by origin and month | founder; decides whether P2 is worth it | one script |
| P2 | Shadow: would relational recall reach anything more if it also walked `memory_links`? | `associative_recall.shadow_compare` | no model, no schema change |
| P3 | `contradicts` judge on a small candidate set | `memory_service` why slot, which already asks for it | model calls; needs Du down or a spare lane |

**P1 done 2026-12-08 (J-5552, F-6485;** `docs/lab/J-5552_census.py`, `.json`**).** Either store covers 23.9% of 204,611
fragments and 36.8% of what recall served the voice path (10-30 to 12-07); the relational edge walk can follow a
neighbour for 4.0% of those. **P2 is not to be run:** J-5200 already tested it offline (more reach, usage proxy below
its bar) and [[D-1146]] ruled no `memory_links` shadow arm.

[[D-0114]] deferred the `contradicts` builder until edge-aware recall resolved toward live. D-0287 made relational
mode live on 2026-09-27, so that defeater has arguably fired. It is Travis's ruling; this draft does not reopen it.

## 7. Relationships as objects (I-0121), paper only

Would add per edge: a validity interval, counts of evidence for, against and from interventions, an evidence tier,
and a revision chain. `edge_id`, `weight`, `provenance` and `created` exist. Four times stay distinct: when it held,
when it was written, when it was re-read, how long its influence ran.

Not proposed for build. No reader would use any of these fields today, the table has a unique key on
(source, target, type) that a revision chain would have to change, and with no influence or intervention signal the
counters would be empty. If wanted later, a side table keyed on `edge_id` (the shape `memory_edge_flags` already
uses) avoids touching the table. Either way it needs a separate ruling.

## 8. What would show this draft is wrong

- P1 finds coverage is high where recall actually looks: then coverage is not the first problem.
- A real consumer needs `influences` and a cheaper signal than rule 2 predicts as well out of sample.
