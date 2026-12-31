# Knowledge K1: claims mirrored and evidence links proposed by script (J-5955, 2026-12-11)

Plan `docs/staged/knowledge.md`, phase K1. Lab only. Du was down. No model call, no server, no file under `core/` or
`nodes/` changed, nothing written under `data/`. The stores were read with `sqlite3.connect('file:...?mode=ro',
uri=True)` and `open(..., "r")`. This report holds ids and counts only; his text is in the volumes and nowhere else.

- Package: `scripts/knowledge_lab/` (`stores.py` read-only access, `mirror.py` claim readers, `rules.py` join rules,
  `build.py` volumes and counts). Tests: `python -m pytest scripts/knowledge_lab/tests -q` (24 pass, about 3 s,
  fixture stores generated in temp directories).
- Build: `python -m scripts.knowledge_lab.build --data C:/Nascence/data --out <temp folder> --stats <file>
  --copy-to docs/lab/J-5955_data --max-mb 20` (112 s). Its console output: `docs/lab/J-5955_data/k1_build_output.txt`.
- Counts and the manifest (every volume file with size and SHA-256): `docs/lab/J-5955_data/k1_stats.json`.
- **The volumes are 35.84 MB, over the 20 MB limit, so they are not in the repo.** They are rebuilt by the command
  above from the live stores (the build is deterministic except for the volume uuid and the write time).

## 1. What was written

Three sibling N1 volumes, all records `by: script`, `visibility: lab`, `status: candidate`; a Du reader opened on
them counts 0 blocks, 0 links and 0 readings.

| Volume | Records | Size |
|---|---|---|
| `schema.dux1n` | 3 `LINK_TYPE/1` blocks (`K1_EVIDENCE/1`, `K1_MIRROR_OF/1`, `K1_GROUP_EVIDENCE/1`; state candidate, lab_only) | 2 KB |
| `k1_claims.dux1n` | 13,134 `CLAIM/1` blocks | 12.0 MB |
| `k1_evidence.dux1n` | 42,583 `EXTERNAL/1` stubs (42,407 memories, 176 epochs), 46,775 links, 55,458 readings | 25.5 MB |

A claim record: id `claim:<store>:<home id>`, `src` = `<home path>#<key>=<home id>`, body `kind`, `store`, `home`
(path, key, id), `text`, `source` (where the home row has one), `signals` (the numbers and counters the home row
already keeps: confidence, entrenchment, reaffirmed, drop_denied, rung, weight and so on, for K2), `home_ts`.
A proposed link: one per (claim, memory) pair, body `proposal: true`, `class`, `strength`, `rules`, and `weak: true`
for class C. One reading per rule that proposed the pair: `rater: script:<rule>`, `method: <rule>/1`,
`verdict: proposed`, body `why` (the rule's one line), the class, and `bridge` / `dt_s` / `window_s` where the
join used a timestamp. No rule says "for" or "against": that is for a reader in K3.

## 2. Claims mirrored per store

| Store (home) | Kind | Claims | With a source kept |
|---|---|---|---|
| `world_substrate.json` inferences | hypothesis | 11 | 11 (own inference, object id) |
| `commitment_active.json` | stand | 205 | 205 (cycle id) |
| `guidance_beliefs.json` | guidance_belief | 244 | 244 |
| `identity_estate.json` nodes | estate_node | 677 | 677 |
| `memory_fragments` origin consolidation | wisdom | 1,524 | all (origin; source record where one exists) |
| `memory_fragments` origin gist | gist | 2,273 | all |
| `memory_fragments` origin understanding | understanding | 630 | all |
| `memory_fragments` origin standing_insight | standing_insight | 467 | all |
| `memory_fragments` origin understanding_from_guidance | guidance_understanding | 45 | all |
| `memory_fragments` source_type study_note | study_note | 5,265 | all (book, first sitting) |
| `procedures.json` | procedure | 19 | 0 (the row has none) |
| `capability_beliefs.json` | capability_belief | 17 | 0 (the row has none; no text either) |
| `frontier.json` questions with a finding | frontier_finding | 437 | 437 |
| `pursuits_active.json` | pursuit | 1,274 | 1,274 (cycle id; open_source on 396) |
| `memory_themes.current_stance` | theme_stance | 46 | 0 (the row has none) |
| **Total** | | **13,134** | |

Every row count equals the census (`docs/reviews/knowledge_census_2026-12-11.md` section 1). 0 duplicate home ids,
0 missing stores, 0 records refused by the writer.

## 3. Links proposed, per rule and strength class

Class A = exact id or an edge that already exists. Class B = same cycle or moment (an id on the claim names a cycle
or an observation). Class C = time window or text with no id on either side; the weakest, flagged `weak` on the link.

| Rule (rater `script:<rule>`, method `<rule>/1`) | Class | Joins on, in one line | Links | Memories | Claims |
|---|---|---|---|---|---|
| `row_names_fragment` | A | a field of the claim's home row holds the memory's fragment_id | 168 | 168 | 168 |
| `distilled_from_link` | A | `memory_links` distilled_from row, claim fragment to this memory | 26,650 | 26,540 | 2,740 |
| `derived_from_column` | A | the claim fragment's `derived_from` column lists the memory | 11,904 | 11,745 | 2,163 |
| `study_note_sitting` | A | the study note and the reading memory share an `encounter_id` | 13,598 | 12,927 | 4,534 |
| `frontier_edge` | A | `memory_edges` edge from the memory to the question holding the finding | 395 | 131 | 226 |
| `cycle_edge` | B | `memory_edges` says the memory was made from the claim's cycle | 15 | 7 | 15 |
| `cycle_light_lived` | B | the claim's cycle has one light event; nearest lived memory from 5 s before to 60 s after it | 786 | 542 | 786 |
| `hypothesis_observation_moment` | B | a supporting observation's timestamp; an observe/look activity event within 5 s names the memory | 19 | 13 | 11 |
| `pursuit_thought_text_equal` | C | an entry of the pursuit's thoughts list equals the whole content of a thought memory | 1,002 | 1,001 | 541 |
| `guidance_first_ts_window` | C | nearest lived memory within 60 s of the belief's `first_ts` | 212 | 212 | 212 |
| `procedure_evidence_ts` | C | nearest memory within 5 s of a procedure evidence entry | 44 | 43 | 19 |

Evidence links (`K1_EVIDENCE/1`), one per pair, by the best class that proposed the pair: **A 44,043, B 809,
C 1,258, total 46,110** (the rule rows sum to 54,793 because 8,683 pairs were proposed by two rules, mostly
`distilled_from_link` and `derived_from_column` together).

Two other link types, not counted as evidence:

| Rule | Class | Type | Joins on | Links |
|---|---|---|---|---|
| `estate_home_id` | A | `K1_MIRROR_OF/1` | the estate node's id ends in the id of the stand or guidance belief its source names | 447 |
| `guidance_understanding_text` | C | `K1_MIRROR_OF/1` | the guidance-understanding fragment contains the belief's whole principle text | 37 |
| `theme_member_epoch` | A | `K1_GROUP_EVIDENCE/1` | the theme row lists the epoch (a group of memories, not one memory) | 181 |

Size of the timestamp step, absolute gap in seconds (median / 90th percentile / largest): `cycle_light_lived`
14.2 / 25.7 / 57.8; `hypothesis_observation_moment` 0.02 / 0.10 / 0.41; `procedure_evidence_ts` 0.12 / 0.81 / 4.41;
`guidance_first_ts_window` 33.8 / 52.1 / 60.0.

## 4. Share of memories tied to a claim

207,637 memory fragments. A memory is tied when it sits at the evidence end of at least one `K1_EVIDENCE/1` link.

| | Memories | Share |
|---|---|---|
| Before: census method (a fragment id named in a claim-store row, or an edge to a question), recomputed here | 1,019 | 0.49% |
| After, class A only | 41,319 | 19.90% |
| After, classes A and B | 41,479 | 19.98% |
| After, classes A, B and C | 42,407 | 20.42% |
| Of those, memories that are not themselves claim fragments | 41,691 | 20.08% |
| Not linked, counted only: memories inside the time span of an epoch a theme lists | 81,449 | 39.23% |

The recount of the census method gives the census number exactly (239 named + 780 by edge, union 1,019), so before
and after share one fragment count. The rise from 0.49% to 19.9% is almost all three rules the census did not count
as ties: `distilled_from_link`, `derived_from_column` and `study_note_sitting`. Without those three, class A ties
299 memories (0.14%; it is below the census figure because K1 counts only questions that hold a finding).

## 5. Claims with no evidence

2,680 of 13,134 claims (20.4%) have no proposed evidence link of any class. 484 of them are copies of another
claim (`K1_MIRROR_OF/1`) and could inherit its evidence; that was not done.

| Store / kind | Claims | Best A | Best B | Best C only | None |
|---|---|---|---|---|---|
| hypothesis | 11 | 0 | 11 | 0 | 0 |
| stand | 205 | 0 | 123 | 0 | 82 |
| guidance_belief | 244 | 0 | 0 | 212 | 32 |
| estate_node | 677 | 139 | 0 | 0 | 538 (447 mirror a stand or belief) |
| wisdom | 1,524 | 1,520 | 0 | 0 | 4 |
| gist | 2,273 | 2,273 | 0 | 0 | 0 |
| understanding | 630 | 10 | 0 | 0 | 620 |
| standing_insight | 467 | 467 | 0 | 0 | 0 |
| guidance_understanding | 45 | 0 | 0 | 0 | 45 (37 mirror a belief) |
| study_note | 5,265 | 4,534 | 0 | 0 | 731 |
| procedure | 19 | 0 | 0 | 19 | 0 |
| capability_belief | 17 | 0 | 0 | 0 | 17 |
| frontier_finding | 437 | 244 | 0 | 0 | 193 |
| pursuit | 1,274 | 0 | 664 | 238 | 372 |
| theme_stance | 46 | 0 | 0 | 0 | 46 (all have group links) |

No stand, guidance belief, hypothesis, procedure or pursuit has a class A link: F-5294 still holds. What they have
is a cycle id (stands, pursuits), an observation id (hypotheses) or only a time (guidance, procedures).

## 6. Limits of the N1 writer met (none patched; `scripts/dux1n/` was not edited)

No import or test of `scripts/dux1n` broke during the run, and the writer refused no record.

1. **No claim kind and no block-type registry.** A claim is a `block` of type `CLAIM/1`. Nothing declares or checks
   that type's body, so the home pointer, kind and source are a convention of this package only.
2. **A link end must be a record id.** The memories live in SQLite, not in a volume, so each one named had to be
   minted as an `EXTERNAL/1` stub: 42,583 of the 144,816 records in the evidence volume.
3. **"Proposal" and the strength class have no field.** `status` has candidate / established / withdrawn only, so
   `proposal`, `class`, `strength` and `weak` sit in the body of the link and the reading, where no reader of the
   format filters on them.
4. **A verdict word needs a link type.** "proposed" is not one of the five built-in words, so three link types were
   declared in a `schema` volume. Left in state candidate, their roles are not checked by the writer (`_validate_link`
   returns before the role test for an unregistered type); the tests of this package check the roles instead.
5. **An end in another volume is not checked.** The claim end carries `vol: k1_claims`; the writer cannot see that
   volume, so a link to a claim that does not exist would be accepted.
6. **Size and time.** 144,816 small records take 25.5 MB (about 176 bytes each, segments plus the cold export) and
   the whole build 112 s, most of it sealing. With `proving` on, the text journal would add to that; it was off.
7. A JSON null is refused, so every absent field is dropped from the mirrored row (`mirror.clean`); the home row
   remains the truth for "was this field null".

## 7. What could not be mirrored or joined, and why

- **Guidance quotes.** Of 372 captures, 0 occur inside a lived memory, so there is no quote join. The file
  `guidance_source_ids.jsonl` has 3 rows with a fragment id and a cycle id but no belief id, so they cannot be
  attached to a belief. Guidance has only the class C time rule.
- **Stand cycles.** 86 of the 146 distinct stand cycles have a light event; 82 stands have no proposal. The stand
  ledger (17,639 events) was not mirrored: events are not claims.
- **Understandings.** 620 of 630 have an empty `derived_from` and no `distilled_from` row.
- **Theme stances.** A theme names epochs, and an epoch is joined to memories only by its time span. That would
  tie 81,449 memories through 99,600 pairs; it is counted in section 4 and not written as links.
- **Study notes.** Only the first sitting's `encounter_id` is on the note; later sittings are in the note file and
  in 75 source records, not read here. The 11,057 `relates_to` rows join note to note and were not used.
- **Pursuits.** The 3,067 `established` items are kept inside the pursuit's claim body, not as claims of their own.
- **Not in plan section 1, not mirrored:** tensions (290), per-reply epistemic grades, source records as claims,
  the object graph, room-item beliefs, garden knowledge, symbol tablets, peer models, teacher grades, the recall wager.
- **Capability beliefs** have no text and no id that reaches memory: mirrored with their numbers only.

## 8. What to hold against these joins

1. **Most class A links are lineage, not support.** 29,882 of the 46,110 pairs say "this gist or wisdom was distilled
   from that memory" (the two lineage rules); with the study sittings it is 43,480 pairs and 41,028 of the 42,407
   tied memories. The source of a retelling
   is not independent evidence that the retelling is so. K3's hand read should score those three rules apart.
2. `row_names_fragment` on a frontier finding (29 links) names the memory that asked the question, not one that
   bears on the finding. The reading's `field` says which field matched.
3. `cycle_light_lived` ends in a timestamp step (median 14 s). One in ten lived memories shares its second with
   another, and the rule takes only the nearest, so it can pick a sibling.
4. `hypothesis_observation_moment`: the activity event's target matched the object id in 0 of 31 checks, so the
   last step is time only (within 0.41 s in every case).
5. `guidance_first_ts_window` reaches a lived memory near the moment the belief row was made; with 57 memories
   marked as the founder's own words in the whole store, that memory is most likely his reply, not what he was told.
6. `pursuit_thought_text_equal` finds the thought the pursuit already keeps a copy of: a member, not a test.
7. Every reading says "proposed". Nothing here says a memory is for or against a claim.
