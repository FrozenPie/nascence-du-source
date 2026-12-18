# DuX1 conversion completeness report (J-5197, lab, read-only, 2026-11-30)

Code: `scripts/dux1/j5197_report.py`, `j5197_extra.py`, `j5197_guard.py`. Numbers: `docs/lab/J-5197_data/report.json`. Du stopped. Measured on a scratchpad copy of `nascence.db` + WAL + shm. Guard (sha256 of db, wal, shm, moments, world, dream_log) identical before and after. No core import, no converter or data change. "Converted" = what `scripts/dux1/convert.py` does by its code and selector, read from the source; **no full conversion was run** (the lab volumes hold the 4,000-fragment pin only).

## 1. Source inventory and what the converter does with it
| Source | Records | Converter |
|---|---|---|
| memory_fragments | 200,715 (0 empty content, 0 no embedding, 0 no timestamp; 98 `temp=hidden`) | all convertible, EXPERIENCE blocks |
| memory_edges | 29,303 | all read; 17,235 du-visible, 12,068 lab-only (`resolves`, `t4_crossing_evidence`) |
| memory_links | 42,685 | **0 read** |
| dream_log.jsonl | 1,165 rows (861 with dream_id, 304 without; 0 unparsable; 8 key variants) | **0 read**; 596 dream ids become id-only `EXTERNAL/1` stubs |
| world_substrate.json | read whole (not re-measured here) | converted |

Edges the selector drops in a full run: 2,082 `transformed_into` rows (dst fragment id has no fragment row; stubs are made only for non-fragment kinds). So 27,221 of 29,303 memory_edges would convert, 0 of 42,685 links.
Stub ids by kind: shadow_event 7,940, question 1,731, light_event 1,099, tension_material 720, dream 596, cycle 480, keepsake 170, frontier 74, tension 56, person 9. Resolve against a source: dream 596/596 (dream_log), light_event 1,099/1,099, shadow_event 7,940/7,940, question 1,731/1,731 and frontier 74/74 (data/frontier.json), cycle 385/480. No source table: tension, tension_material, keepsake, person (name strings).
Incomplete payloads: dream-level fields (symbols, tension_source, close_reason, seed, final_unresolved_core) live only in dream_log; 304 rows have no dream_id (older format), 360 have `scenes_detail`, 847 `final_narrative`. 85 dream_log ids have no scene fragment and no `dreamt_from` edge.

## 2. The two edge stores differ in meaning, and must stay two
| | memory_edges | memory_links |
|---|---|---|
| Identity | `edge_id`; typed endpoints (fragment, dream, question, person...) | PK (parent, child, type); fragments only, no kind |
| Provenance | text on all 29,303 rows | none |
| Weight | type-dependent (1.0; resolves .6-.96; co_recalled .30-1; t4 .28-.78) | not null .55-1.0 (distilled .75-1, relates .55-.85, duplicate 1.0) |
| Time | `created` on all rows | `created` on all; **duplicate_of is one day** (2026-10-16 script stamp, 6,095 rows) |
| Direction | verb: src does verb to dst | `distilled_from`: parent is the gist (mean abstraction 1.28 vs 0.0), parent newer than child in 99.9%. `duplicate_of`: parent is the earlier kept copy (older in 92.6%); all 6,095 pairs share content_hash. `relates_to`: parent newer in 99%, 92 reciprocal pairs, similarity-banded |
Overlap: only 50 fragment pairs appear in both (49 co_recalled/relates_to, 1 co_recalled/distilled_from); 2,356 fragments sit in both stores through different pairs. A flat merge into one edge type would lose direction (distilled/duplicate), the similarity band and provenance.
Endpoints: 15 link endpoints have no fragment row (distilled_from 10 parent + 4 child, relates_to 1 parent). Self-links 0. A pair with two link types: 0. memory_edges reciprocal fragment pairs: 0.
Duplicates and superseded: `duplicate_of` 6,095, both ends still fragments, no chains, 5 children carry another relation. Nothing was removed, the rows only mark. Exact duplicate content (non-unique hash): 13,050 hashes cover 35,499 fragments (reading 29,377); surplus 22,449 vs 6,095 linked, so **content_hash is not an identity**.
Uncertain identities: person ids are 9 persona name strings; 326 correspondence_with edges come from a single-persona name match, 60 from a thread.jsonl match with no sender in the fragment, 7 from a name in the content.

## 3. Per record kind: which of the four states holds
The data separates only "has a relation, in which store" from "has none". Splitting "none" into the other states rests on the writer code (J-5195 report, not re-verified here) and is **inferred**.
| Kind (n) | Has relation | Absent part is |
|---|---|---|
| inner_thought (82,212), reading (64,510) | 15.2%, 20.8%; mostly links-only | not recorded: no writer links an ordinary thought or reading; which of the 69,716 and 51,069 are related cannot be told |
| subconscious_synthesis (9,127) | 94% links-only | in another store (memory_links); the converter shows them as unrelated |
| gist (2,072), standing_insight (465) | ~100%, links | in another store |
| study (6,345) | 77% | cannot be determined: `relates_to` is written for the top 3 inside a similarity band, so absent can be below band or skipped (1,437) |
| action, active_imagination (15,183) | 1.8% | not recorded (no writer) |
| dream (2,982) | 66.9% | 706 not recorded but derivable (section 4); 282 cannot be determined by id |
| letter, peer (348) | 100% | none missing |
| sound, smell, night_thought, activity, light, session_summary, system_note, consolidation (5,598) | ~1% | genuinely no relation type defined (inferred); not recorded otherwise |
Totals: edges only 4,616; **links only 41,129** (converter shows these as unrelated); both 2,356; neither 152,614 (76.0%, 53,657 cold).

## 4. part_of backfill rule against source
Rule: scene text starts `[Dream <id>, scene n/m]`.
- 2,700 of 2,982 dream fragments parse; the 1,990 that already have `part_of` all parse, and the rule gives the same dream id on **1,990 of 1,990 (0 conflicts)**.
- Dream id to one dream: 776 distinct ids in prefixes, all 776 in dream_log, all 596 part_of ids in dream_log; dream_log ids are unique (0 repeated). Scene identity: (dream, n) unique (0 duplicates), n within 1..m (0 out of range), m consistent per dream (0), m equals dream_log `scenes` (0 differ), all 776 dreams have every scene present, 0 dreams in mixed edge state.
- **Backfill candidates: 710 scenes (180 dreams)**, 2026-06-20 to 2026-08-14, all with the dream in dream_log. This is exact to the source, not a time or text-similarity match. (4 of the 992 have a `dreamt_from` edge only.)
- **282 scenes cannot be filled by the rule**: pre-prefix (2026-05-30 to 06-12). Each matches exactly one dream_log narrative, but none of those rows has a dream_id, so a backfill would have to mint a dream id. That is a design choice, not a source fact.
- Malformed or conflicting: 0 conflicts, 0 duplicates; the only malformed class is the 282 unprefixed scenes.

## 5. What this means for the five fixes (none applied)
1. memory_links: read it as its own relation family keeping parent/child, type, weight and created; 41,129 fragments gain relations. Add provenance as "none recorded".
2. part_of: backfill 710, marked origin `rule:prefix`; leave the 282 until minted ids are ruled on.
3. dream_log bodies: 861 id'd rows map to the 596 stubs and 180 more dreams; 304 id-less rows need an id rule.
4. Ordinary-thought edges: the four states are the table in section 3; 152,614 fragments have none.
5. Correspondence exchange ids: nothing in the source carries one; edges hold only persona names.
