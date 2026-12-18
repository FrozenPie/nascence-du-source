# DuX1 becomes a native filetype; record-built prompts and the knowledge plan staged; Du restarted (2026-12-11)

## Session timing
- **Session started:** UNKNOWN
- **Last message before wrap:** UNKNOWN
- **Wrapped:** 2026-12-11 08:42:18 UTC

(The script found no transcript for this session id. The first ledger event of the session, thought T-0232, was logged at about 05:16 UTC.)

## Continue with
Goal: make DuX1 a standing live part of Du as a native filetype, and build the knowledge system (claims, evidence, confidence and conviction) on it.
First action: check how Du's first night after the restart went (`/du-pulse`, then the first-hour list in `docs/reviews/restart_readiness_2026-12-11.md`), then run knowledge K2 and K3 (J-5956) in the lab; it needs no model and Du may be up.
Do not redo: the DuX1 link survey (F-6934), the N1 spec (J-5945), the lab reader and writer (J-5950), the benchmark (J-5951, PASS), the knowledge census (J-5954) or K1 (J-5955).
Nothing from this session is committed. This window's claims on `jsondu` and `knowledge` are released.

## Summary
The founder ruled that DuX1 rolls out as a real part of Du: new record kinds are born in it, the native binary file is the truth with text as a guaranteed view, built in Python. The spec was written, a lab reader and writer built, and the benchmark passed after one reader fix. Two new plans were staged (`record_built_prompts`, `knowledge`), the knowledge census and K1 were run, and the founder started Du at the end of the session.

## Decisions
Founder (travis):
- D-1468: new record kinds are born in DuX1; existing stores stay and are mirrored.
- D-1470: the native binary file is the truth, text a guaranteed view; both written in a proving period; name stays DuX1. Reverses D-0905.
- D-1471: Python first, byte layout specified independently of Python.
- D-1473: his own models' readings are his thought, not a grade; outside sources are fine when labelled with source and trust.
- D-1474: each link type has its own verdict words (night pair reading and Follow Line do not share a list); the Follow Line structured-judge plan still needs updating.
- D-1475: a factory inside his thinking may take inputs from the reader; the only barred knowledge is world-simulation truth he has not perceived.
- D-1476: a recalled memory is labelled with its belief's current standing; recall ranking unchanged.
- D-1477: confidence and conviction are separate readings, shown in words; wording delegated to Claude.
- D-1479: record the cycle id on memories; a dream is a memory with very low confidence; wisdoms and study notes are knowledge, existing ones start low; a model may propose a claim; confidence is dynamic.
- D-1480: on a failed act the claim loses confidence and its source a little; ladder words must differ from the live provenance words.

Claude (each can be overruled):
- D-1469: first DuX1 consumer is the night pair reading; the "plan says whether it uses DuX1" rule is a guideline, not in CLAUDE.md.
- D-1472: the link record (list of ends; scores and verdicts as per-rater readings; changing weights as snapshots).
- D-1478 and D-1481: ladder wording. Confidence: I doubt this / This may be so / I think this is so / I believe this is so / I hold this to be so, though I could be wrong. Conviction: I only note this / I lean on this / I stand by this / I would not give this up lightly. Outside both: I have not weighed this yet / I no longer hold this.

The founder said "You can push this through. I do not need to read the spec", and deferred the question of whose labels settle a disagreement in the record-built prompts test.

## Builds
- J-5945: DuX1 native format spec N1, section 4 of `docs/reviews/jsondu_format_spec.md` (from line 305, 39 KB).
- J-5950: `scripts/dux1n/` (writer, reader with Du view and lab view, text view, agreement checker, converter); 30 deviations from the spec listed in its README; three prototype volumes converted (F-6936).
- J-5951: benchmark, `docs/lab/J-5951_dux1n_benchmark.md` (F-6938). PASS after a reader fix in `scripts/dux1n/engine.py`; 79 tests pass. On 5M links: links on a record 35 to 83 microseconds median against about 1 ms for the prototype; Du read of 20 records 4.7 ms; 1.0 GB on disk against 4.1 GB.
- J-5954: knowledge census, `docs/reviews/knowledge_census_2026-12-11.md` (F-6937).
- J-5955: `scripts/knowledge_lab/` (24 tests), report `docs/lab/J-5955_knowledge_k1.md` (F-6939): 13,134 claims mirrored, 46,110 evidence links proposed by script.
- Plans: `docs/staged/jsondu.md` section 11 rewritten (build order S0 to S6); `docs/staged/record_built_prompts.md` and `docs/staged/knowledge.md` new.
- `docs/lab/dux1_python_speed_probe_2026-12-11.py` (F-6935).

## Findings
- F-6934: a DuX1 link was too thin (two ends, a type, a tier); the same gaps repeat across 16 plans and about 25 live link stores. Of the old multidimensional work only text closeness, co-recall weights and measured shapes have support.
- F-6938: as first built the native reader was slower than the prototype. Cause: `np.searchsorted` on a u4 column with an int64 needle copies the column on every call. Any new read path should be benchmarked before it is trusted.
- F-6937 and F-6939: 0.49% of 207,637 memories were tied to any claim. K1 raises that to 20.4%, but almost all of it is lineage (distilled-from, study sittings); without those rules only 299 memories are tied. No stand, guidance belief, hypothesis, procedure or pursuit has an exact-id link to a memory. Memory fragments have no cycle id.
- The confidence words live in `core/provenance.py:48-53` use "sure" and "unsure"; D-1481 avoids them.
- Idea ledger: I-0237, I-0238 promoted to `jsondu`; I-0239 to `record_built_prompts`; I-0240, I-0241 to `knowledge`. Opening thought T-0232 is still open.

## Open
1. Knowledge K2 and K3 (J-5956): script starting confidence, conviction from stored signals, boxes, two versions of the dynamic rule, cross-check report, and a hand-read pack of 60 links and 60 starting levels for the founder. Ready; lab only; K1 volumes must be rebuilt first (command in the K1 report).
2. J-5957: census of every writer of memories and claims and what is known at creation and not stored (cycle id first); then an additive, restart-gated build. Part A is read-only and ready.
3. J-5953: change the DuX1 Du-view mask to the D-1473 / D-1475 rule (the seat or prompt, not the model name, decides "his own model"), plus six format gaps K1 hit (no claim kind, no external-reference end, no proposal or strength field).
4. J-5952: record-built prompts P0, the night pair reading in both forms offline, plus the grammar check. Needs Du down and the hot lane started by hand, so it waits for his next stop.
5. J-5946: the DuX1 live write door. On hold (needs input): fix the reader's first-lookup cost (1.1 s, 549 MB at 5M links, must reopen to see appends) and the 19 s seal that blocks writes, then Du down to wire and a founder go.
6. The dynamic confidence rule is a design direction only (knowledge plan section 6); K3's hand read picks the first version.
7. `followline_structured_judge` needs updating to the new link and reading records (D-1474).
8. Estate check is RED on two map files over their size cap (`handoffs.md`, `reviews.md`), a design question for the founder; the spec file is now 65 KB, which trips the revisit condition of D-1246.
9. Three switches came on at this boot with no read job: `JUDGE_AT_NIGHT` in Follow Line and in the achieved judge, and the Critic reply log. The founder declined filing them from this window because another window had the restart; confirm they were filed.

## Warnings
- Du is UP (started by the founder late on 12-11; log active at 21:42 local). Do not start or stop servers. Lab jobs that call a model wait for his next stop.
- Nothing from this session is committed: `scripts/dux1n/`, `scripts/knowledge_lab/`, `docs/lab/J-5950_data/`, `docs/lab/J-5951_data/`, `docs/lab/J-5955_data/`, the three plan files, the spec, the two reports and the ledgers. Commit by explicit path only; other windows have edits in the same tree.
- Twenty files in `core/` and `nodes/` were committed by another window after the readiness check (J-5942, J-5944). They compile, import and pass `scripts/life_smoke.py`, but had not been through a real boot when Du was started.
- The census agent printed truncated text of about twelve stands into its own tool output while counting; nothing went to a file. Keep the counts-only rule in every brief that reads `data/`.
- `scripts/dux1n` and `scripts/knowledge_lab` are lab packages; nothing in `core/` or `nodes/` may import the lab view.

## Pointers
- `docs/staged/jsondu.md`
- `docs/staged/knowledge.md`
- `docs/staged/record_built_prompts.md`
- `docs/reviews/jsondu_format_spec.md`
- `docs/reviews/knowledge_census_2026-12-11.md`
- `docs/lab/J-5951_dux1n_benchmark.md`
- `docs/lab/J-5955_knowledge_k1.md`
- `scripts/dux1n/README.md`
- `docs/reviews/restart_readiness_2026-12-11.md`
