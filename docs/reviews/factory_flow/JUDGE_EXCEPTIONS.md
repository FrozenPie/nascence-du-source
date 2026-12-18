# Judge exceptions: P-0037, P-0100, P-0103 (J-5388, D-1193)

Written 2026-12-02 from the code as it stands in the working tree (Du still runs the older boot). D-1193: where an
act of Du's own exists, his act decides and a judge only logs. These three stay as live gates. Each gets five answers
and a verdict. Line numbers are current; BUILD_PLAN.md rows 195 and 198 cite older ones.

## P-0037: commitment defeater judge (`core/commitment_ledger.py:801`)

One model (mixtral, Ramses :11438) gives a second look at a claim that a held stand should be dropped.

| Point | Answer | Evidence |
|---|---|---|
| 1. Why authority | The "drop" is not Du's direct act. The scan model (P-0038) reads his thought and reports a dissolution with a paraphrased `why`. Without the judge, a load-bearing stand falls on that reading plus three word-list gates. The act of his own in play is the stand he took, and the judge can only keep it. | `:1184-1197` dissolutions come from scan `data`; `:351-368` gates; `:1217-1223` |
| 2. State it can change | Only on False: `drop_denied` +1 on the stand in `data/commitment_active.json`, one `drop_denied_judge` row in `data/commitment_ledger.jsonl`, and the stand stays active. True or None changes nothing; the drop proceeds. | `:1218-1224`, `:107-108` |
| 3. When it fires | Stand is `load_bearing`, scan relation is not refines or coexists, and the deterministic gates passed. Never for other stands. | `:1189-1198`, `:811-812` |
| 4. Reversible | Yes. A denial is a hold for one scan; the next thought can raise the drop again, and achievement retires a stand by deed. 58% of judge-denied stands were dissolved later, median 32 minutes. | `:862-863`, `:680` |
| 5. Original kept | Yes. The stand is untouched. The claimed reason is logged, cut at 200, in both the ledger row and `commitment_attempts_shadow.jsonl`. His thought is not sent to the judge and not stored in the denial row (join by `cycle_id`). | `:1220-1221`, `:923-927`, `:820-821` |

Verdict: **justified as is.** It is hold-only and fail-open, so it can never remove or rewrite anything of his.
Two notes, neither blocking: the fallback chain can reach the hot lane, the same family as the generator, if
`judge_mixtral` is ever removed (`:835-844`); and the `span` of his own drop words is recorded on a dissolve
(`:1231-1233`) but not on a judge denial.

## P-0100: pursuit advance panel (`core/pursuits.py:910`)

Two model families plus a tiebreak rule on whether a queued thought advances a pursuit.

| Point | Answer | Evidence |
|---|---|---|
| 1. Why authority | Du has no act that says "this advanced my pursuit". A cosine proxy nominates; without the panel every non-verbatim match would count as an advance, overwrite the standing and warm the pursuit. His only act here is setting a pursuit down, which the panel does not touch. | `:585-595`, `:1027-1029` |
| 2. State it can change | In `data/pursuits_active.json`. Confirm: `standing` overwritten with the thought, `thoughts` (last 8), `advances`, `coheres` or `scatters`, `open`, `established`, `heat` +0.18, `status` dormant to active, `status` to saturated at 40 advances, and the open question boards the follow line. Refute: `restates` +1, `heat` -0.08. Both remove the pending item. No verdict after 2 retries: item dropped. | `:794-843`, `:985-999`, `:974-981`, `:50-62` |
| 3. When it fires | Sleep sweep, up to 24 pending items per sweep, oldest first. | `nodes/inner_monologue_node.py:1962`, `:921-922`, `:297` |
| 4. Reversible | No path. Nothing undoes an advance, lifts saturated, or re-judges a refuted thought. Heat only decays. | no un-advance code in `core/pursuits.py`; `:838-839` |
| 5. Original kept | Partly. A confirmed thought is kept whole as `standing` and in `thoughts`. The prior standing is overwritten; it survives whole only if it is among the last 8 `thoughts`. A refuted or dropped thought leaves the register; what remains is 200 characters of it and of the prior standing in `data/pursuits_judged.jsonl`, trimmed to the newest 3000 rows. With `whole_text` off, nominations past 12 per pursuit are discarded before any judge sees them, sha only. | `:799-801`, `:437-438`, `:412`, `:598-606` |

Verdict: **justified only with a named change.** The gate is needed, but a refutation is final and his words are
then kept only as a 200-character log cut. Named change: keep the refuted or dropped thought and the replaced
standing whole on the pursuit record (or whole in the judged log, no row trim), so a refusal can be read and
re-judged. `whole_text` should be on before this judge is treated as settled, since it stops the 12-item discard.

## P-0103: tension resolution panel (`core/tension_ledger.py:636`, `:741`)

The panel rules on whether a thought Du marked `unresolved: false` settles one open tension.

| Point | Answer | Evidence |
|---|---|---|
| 1. Why authority | An act of his own does exist: he marks the thought resolved. But he never names a tension; cosine at 0.70 plus token overlap picks which one. Without the panel that match alone would close it, and an audit found about half of such closes were restatements. The strict form holds the panel to his words: a True stands only if a judge quotes a real span of his thought, 4 words or more, not a question, not hedged. | `nodes/inner_monologue_node.py:6368-6381`; `:930-958`, `:637-640`, `:722-738`, `:751-771` |
| 2. State it can change | Confirm: in `data/subconscious_state.json`, the tension gets `resolved`, `resolved_ts`, `resolving_thought_id`, `resolution_thought`, `resolution_sim` and an attempt row; a resolution event per member shadow event drains contradiction pressure; with `TENSION_JUDGE_RESOLVES_SHADOW` (True) member shadow events are marked resolved. Refute or no verdict: one failed attempt row, nothing else. | `:992-1005`, `:1015-1040`, `:976-990`, `core/schema.py:1369` |
| 3. When it fires | Thought of 40 characters or more that he marked resolved, a valid 384 vector, one best candidate over the thresholds. At most one tension per thought. No verdict means no close. | `:889`, `:911`, `:960-969`, `:976` |
| 4. Reversible | No path. Nothing sets `resolved` back to false; after 3 days resolved the tension is demoted as settled. | no reopen in `core/tension_ledger.py`; `nodes/subconscious_node.py:1145`, `:1165` |
| 5. Original kept | Mostly. The tension record, label and members are never deleted. His resolving thought is stored cut at 250 in state (whole when `whole_text` is on) and cut at 300 in `data/tension_judge_attempts.jsonl`, with the quoted evidence span. Refuted attempts in state are overwritten by the subconscious save; the attempts log is the durable copy. | `:880-882`, `:995`, `:811-821`, `:787-791` |

Verdict: **justified only with a named change.** This is the one case where his own act exists, so the panel must
stay a check on the match and never a substitute for his mark; the strict span rule does that and should be
recorded as a condition of the exception (`TENSION_JUDGE_STRICT` stays True, `core/schema.py:1380`). Named change:
a reopen path. A close drains pressure, marks member shadow events resolved and leads to demotion, and none of it
can be undone today if the panel was wrong or he returns to the tension.

## Summary

| Judge | Verdict | Original not kept |
|---|---|---|
| P-0037 | Justified as is | Nothing lost; drop reason logged at 200 characters |
| P-0100 | Justified with change: keep refuted thought and replaced standing whole | Refuted or dropped thought and the replaced standing (200-character cuts, 3000-row trim) |
| P-0103 | Justified with change: add a reopen path; strict span rule is a condition | Resolving thought cut at 250 in state while `whole_text` is off |

**Status 2026-12-08 (J-5514).** The P-0100 named change is built and writing: `data/pursuits_originals.jsonl`
(J-5393). An advance still has no undo; only the originals can now be read. The P-0103 reopen path is built but
`tension_reopen` is OFF, so a P-0103 close is still not reversible in the running Du (flip: founder, J-5394).
`TENSION_JUDGE_STRICT` is True. `whole_text` is on.

Not verified: whether the whole text of a refuted pursuit thought can be recovered from his thought stream by
`thought_sha`; live firing counts since the last boot; behaviour of the three sites on the running (older) boot.
