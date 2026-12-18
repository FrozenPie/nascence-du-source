# Straddle actioned, 2026-11-20 (session label `straddle-regate`)

Scope: fold the V2 straddle findings into the overlap report (done: `## V2 addendum: straddles and retractions` appended to `_OVERLAP_AND_PATTERNS.md`), re-gate affected open jobs, and check the closed jobs. Nothing committed, no decision ruled, no jsonl hand-edited, no data/ write, no server touched. Ledger writes went through `job_queue` (`ct.locked`, `load/find/save`, `ct.log_event kind=job_gated`) and `findings_log.py record`.

Method: commit times by `git show -s`; "carrying boot" = first `Background nodes started` line in data/nascence.log after the commit (the changes are restart-gated); rows counted read-only with `job_gate.count_rows`. New gates use `since_ts` = carrying boot epoch, which is later than or equal to the commit epoch and is the earliest moment the change could be live. Where a gate only had `since_boot` it now has a fixed `since_ts` as well.

Findings recorded: F-5272 (verified, the verification and two refutations), F-5273 (inferred, J-2499), F-5274 (inferred, J-2222), F-5275 (verified, J-3385 ground_outcome split). New job: J-4490.

## Claims that did not survive
- 94fb5212 (J-4142 num_predict) is not a straddle for the raw-HTTP judge stations. It changes `call_node` only when `think=True`; `left_lane.py:312` bypasses `call_node`, judge_panel and lane2 do not use it. So J-3915, J-4001, J-4319 are not affected by it. [V, diff + grep]
- 0febd220 (J-3217) is not a straddle for J-2320, J-2340, J-2326: it drops stale turns on human cycles only; their rows are internal cycles with the gate on (486/486 gate_on True). [V diff, I for the rest]
- J-3936 was claimed to straddle, but its own report already counted only rows after the 11-14 14:14 boot (104 rows, 50 real). Closure stands. [V]

## Open jobs re-gated (10 changed, through the job_queue code path)
| Job | Old gate (have/need) | New gate (have/need) | Why |
|---|---|---|---|
| J-3385 | deliberation_log source=emissary, 150 rows, since_ts 11-13 23:21 (270/150) | same, since_ts 1794618927 (11-14 14:15) (212/150) | Grounder input 1a260e89 (11-14 00:40) carried from 14:15. F-5275: 0 nulls on both sides, but ok answers 214 of 647 after vs 1,134 of 1,563 before. Gate file is not the real denominator (ground_outcome.jsonl); gate cannot express that, so file kept. |
| J-3880 | none (not_before 11-24) | dream_log.jsonl, 60 rows, since_ts 11-14 14:15 (34/60) | Recall cue and dream-close commits all landed after the 11-13 23:21 boot the report assumed. 60 arcs is about 10 nights at about 6 arcs per night. not_before left in place. |
| J-3360 | dream_rest_shadow.jsonl, 20 rows, since 11-02 (73/20) | same, since_ts 1794790897 (11-16 14:01) (19/20) | Closure gate enforce a392c8e0 (D-0793) and P2-P5 carried from 11-16 14:01. Rest_close rows 39 before / 18 after. Gate cannot name closure_shadow, so file kept. |
| J-4319 | commitment_achieved_shadow, 1 row, dynamic since_boot (8/1) | same, since_ts 1794894332 (11-17 18:45) (55/1) | J-4083 deed gate (can say not_achieved) carried from 11-17 18:45. Rows 43 before / 55 after. Post verdicts: fulfilled 5, not_fulfilled 9, unclear 39, error 2, so fulfilled about 9 percent and unclear 71 percent: the D-0888 conclusion holds on post rows, though all 5 fulfilled are post-change. rows=1 kept so it stays met; do not read "met" as new evidence. |
| J-2492 | live_hours 336, since 10-29 18:37 (371.6/336) | since_ts 1794942950 (11-18 08:15) (30.2/336) | Cat AVAILABILITY_STEP flip 4f80b716 carried from 11-18 08:15. Not_before 12-04 unchanged. |
| J-2498 | live_hours 336, since 10-29 18:37 (371.6/336) | since_ts 1794942950 (30.2/336) | Same flip; the stand-off and fight read depends on her presence. |
| J-3545 | guidance_classify_log, 300 rows (69/300) | same rows, match cand_path!=None, since_ts 1794036821 (11-07 20:33) (4/300) | Only rows with the J-3060 fields are the post-fix population; 61 of 69 predate. The 300 target is unreachable at the present rate (4 rows). |
| J-3551 | guidance_pole_gate_log, 30 rows (1/30) | same, match kind!=opposite_pole_candidate, since_ts 11-07 20:33 (1/30) | 7ef7153d (11-20, log-only) writes kind=opposite_pole_candidate rows into this very file; they would have counted toward the 30. Old rows have no kind key, so the exclusion keeps them. |
| J-4471 (re-read of J-2222) | guidance_classify_log domain=self record=final, 44 rows, all history (24/44) | same, since_ts 11-07 20:33 (3/44) | The 24 rows were the pre-same-lesson population J-2222 read. The title asks for 20+ same_lesson-checked rows; the 44 and the missing `same_lesson!=None` match are left as built (kept rows/match). |
| J-4490 (new) | spawn pinned since_boot to the current boot 11-20 12:18 (0/60) | since_ts 1794942950 (11-18 08:15) (8/60) | Spawn CLI cannot set since_ts; fixed via the code path. |

## Open jobs left alone
- J-2121, J-3597, J-3940: gates already count from the 11-20 12:18 boot, after every change on the list.
- J-3915 (gate: verdict=True, 12/50) and J-4001 (gate since 11-14 14:14, 3,391 rows): all rows are after b8ea5ff9/716fa46b already (log starts 11-14 14:17, 15:41), and 94fb5212 does not reach them.
- J-2320, J-2340: J-3217 is orthogonal to internal-cycle rows. J-2340 check (b) keeps the caveat its own report states.
- J-2269 (gate counts kind=tick, 1,724/600; metaphor verdicts not expressible), J-2319 (live hours 391.9/168): changes are comments, additive status keys and a shadow-only wonder arm (b8025cea). Inferred orthogonal; not re-gated. J-2269 was in_progress in another session at read time.
- Gates that cannot express the real measure (file kept, only since_ts moved): J-3385 (real denominator is ground_outcome.jsonl) and J-3360 (real evidence is closure_shadow rest_close). No job was skipped for lack of any usable since_ts.

## Closed jobs: 32 checked (13 + 19), 1 re-read job spawned, 1 existing re-read re-gated
| Job | Decision |
|---|---|
| J-2499 | Might change: 139 of 147 ledger rows predate the cat flip, which cuts presence about a third, and the D-0507 co-location defeater depends on presence. F-5273 (inferred) -> **J-4490** (plan cat_overhaul, gate cat_tom_ledger 60 rows since 11-18 08:15, now 8/60). |
| J-2222 | Might change: 45 of 51 self rows and 5 of 6 pole forks predate the same-lesson check and classify fail-open fix. F-5274 (inferred) -> existing re-read **J-4471**, re-gated (no second job). |
| J-3936 | Unaffected: report already counted only rows after 11-14 14:14 (V). |
| J-3938 | Unaffected: report already split at the first non-conflicting_sources row 11-14 18:04 and gave both shares (54 and 63 percent). |
| J-3902 | Unaffected: 183 rows after the carrying boot, 24 before (before deferred logging); the one deferred row is 11-16, so 1/183 = 0.55 percent against 0.5 percent. Far under 10 percent either way. |
| J-3589 | Unaffected: essay_lesson_log path=sectioned on 5 of 5 rows before 11-14 14:15 and 9 of 9 after. Verified by count. |
| J-4021 | Unaffected: the 13 pre-change rows lack fields, the 79 post rows (all with n_world_items 8) are what the analysis used. |
| J-2265 | Orthogonal: checks classify/final pairing and orphans, not rates; the 11-06 and 11-20 changes add keys only. |
| J-2104, J-3912 | Orthogonal: read guidance_injection_log and the recount log; the guidance changes on the list touch classify and the pole gate. |
| J-2326 | Orthogonal: seed-displacement rate and world_alt share; none of the listed changes touch the seed path (inferred). |
| J-2664 | Orthogonal: memory_edges commits (11-14 stream projection, 11-18 shadows) are flag-gated or observe-only; row floors met on 6,069 rows (inferred). |
| J-2453 | Orthogonal: finding is localised to stage:downscale; night.py 11-20 cf7b2719 is an observe-only edit log, lane2 commits are comments and additive keys (inferred). |
| J-3953 | Orthogonal: read entries 11-14..19, all after the 002bacf9 reword's boot; ec605362 (11-20 journal felt line) post-dates them and does not change the question. |
| J-4006, J-3536, J-4076 | Not on the straddle list; no cited code file changed after their windows (J-4006, J-3536, J-4076 cite none). Not re-counted. |
| J-3457 | Orthogonal: lane2.py 11-16 commits are comments and status keys; its follow-up J-4480 already exists. |
| J-3500, J-3506, J-3353, J-4360, J-4441, J-4320 | Each question starts after a named commit; later commits to the cited files are prompt-wording (peers 11-14, study_note 11-17), observe-only (sleep_phase0) or archive hardening (frontier 11-20). Inferred orthogonal; J-4320 compares post-11-18 rows only and 94fb5212 only reaches think calls. |
| J-2068, J-3436, J-3624, J-2629, J-3504, J-3287, J-3506, J-2191, J-3781 | Not on the straddle list and cite no core/nodes file with a post-window commit I could tie to the measure. Listed as not re-checked beyond that file-level pass. |

## Skipped and why
- J-2121: re-gated nowhere, already post-change. J-2269/J-2319: see above.
- No gate for "same_lesson!=None" or "closure_shadow after enforce" was added where doing so would change rows/file; those are noted for a later pass.
- Loose end for a skill suggestion (not filed): `job_queue.py spawn` cannot take `--since-ts`, so a spawn that must count only post-change rows needs a second step through the code path.
