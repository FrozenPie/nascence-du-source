# In-depth look: the defeater (stand-drop) judge, P-0037 (2026-12-10)

Read-only review. No model calls, no flags or code changed, Du stopped. Numbers are counts from `data/commitment_ledger.jsonl`, `data/commitment_attempts_shadow.jsonl`, `data/nascence.log` (the PROMPT OVER BUDGET lines) and a scratch copy of the memory database. None of Du's text is quoted.

## 1. What it is
When Du's scan decides he has let go of a stand he was holding, this judge is asked one question: is the reason a real one (the stand was achieved, became impossible, was superseded, or conflicts with a more important stand) or just a mood? It answers yes or no with a class and a one-line why. It is a gate: a "no" keeps the stand held. Code: `_judge_defeater`, `core/commitment_ledger.py:811`; prompt text `_JUDGE_SYS`, `:799`.

## 2. System, trigger, cadence, seat
- Trigger: inside the commitment scan (`:1271`), only for a load-bearing stand whose drop already passed the fixed rule-based checks (`_drop_denial`).
- Calls: 290 asks in the whole attempts log; 36 in the last 7 days (registry says 64 for an older week). Median reply 40 s, max 148 s.
- Seat: the judge_mixtral chain, which is today one lane only, falcon3:7b on the CPU hub :11440 (`core/schema.py:1187`), real window 8192 tokens, about 24.5k characters (`core/model_client.py:143`). The registry says "temporary reroute 2026-11-25, revert target Ramses mixtral". No fallback lane, by design.
- Family: falcon (TII) judging a stand scan made by qwen. Different family, good.

## 3. Producer side: stands
A stand is a commitment the scan notices him taking. Formed 4,263 times since 06-30; 554 in the last 30 days, 66 in the last 7. Today 205 are held, all load-bearing, median age 10 days, oldest 20 days; 55 of them have been refused a drop at least once. Pile growth over 30 days: 554 formed against 118 dissolved and 232 achieved, so it grows by about 200 a month. Besides this judge, stands leave by: achieved (2,229 all time; word overlap proposes, a separate judge gates it), the fixed rule-based refusals (6,139 `drop_denied`, which only stop a drop), "refines or sits beside" (254 `drop_not_a_drop`, no drop), and a non-load-bearing stand drops with no judge at all. Nothing expires a stand by age.

## 4. Judge side
Asks: stand statement, scope, the scan's claimed reason, and the deed record since the stand was taken (letters, essays, journals, study notes, compositions, recorded actions). It never sees his own thought. Prompt says "when uncertain, HOLD".
Input size: the code asks for 40 deeds then shows only 5 (`_flow_cut(ens, 5)`, `:839`). Since the whole_text switch went on (12-02) the cut is lifted and all 40 go in, about 108k characters (study notes 76k, essays 31k; F-6546).
What happens when too big: NOT silent truncation. The audit's wording ("truncated at the model") is not what the logs show. The hub answers an error, the call returns nothing, and the caller treats nothing as "judge unavailable, honor the gate", so the drop goes through. Evidence: 9 over-budget lines (33k to 111k characters; first 12-07 00:38) and 7 error rows in the attempts log on 12-08 (01:37 x2, 10:19 x2, 10:23 x2, 15:57), latencies 0.13 to 0.22 s for the quick ones, i.e. refused before any reading. Judge-answered rows: 263 of 290; 153 deny, 110 allow, 27 no-answer (9%; 7 of 36 in the last week, 19%).
Base rates: all-time 65% deny (F-3631). Of the 27 no-answer rows, 24 were followed by the stand dissolving in that same moment (89%). Of the 110 allows, 96 dissolved at that moment; of the 153 denies, 0.
Pass-mark / control: none. F-3633 (inferred, 20-case replay) found the judge separates allow from deny by the wording of the claim, not by a defeater, with leaks toward false-allow. No blind human labels exist.

## 5. Why it was built
Added 2026-07-04 (W2.3 of the capacity_to_commit plan) so a stand cannot be dropped by eloquence or mood: "he stops dissolving every boundary" was the original problem. Moved to the mixtral lane 08-27 (D-0044/J-0281), to falcon3 on 11-25. Measured 10-31 (F-3631..F-3633, J-2942..2944). D-0546 (11-02) ruled measure first, change nothing; D-1296 (travis, 12-07) ruled the oversize fix: several calls, whole-entry batches, off the scan lock, any real defeater counts, a failed call HOLDS the stand.

## 6. Did it work
It says no to about two thirds of asks, but the "no" only delays: 801 stands were ever judge-denied, 447 of them later dissolved anyway, median 39 min after the first denial (the scan re-asks on nearly every thought; F-3632 had 58% and 32 min). Across the ledger: 1,891 denials, 1,737 dissolutions. Harm from judging blind: 7 stands aged 13 to 19 days dissolved on the 12-08 failed calls (6 of 7 confirmed by ledger match; one did not dissolve), with no judge ever having read them. That is the exact opposite of the gate's purpose: the longest-held stands were the ones let go unjudged.

## 7. What reads it; unavailable means
Only the scan at `:1271`, and only a "no" acts. Unavailable = fail open (stand dissolves) on the old path. The new path (`core/stand_judge_batches.py`, switch `stand_batches`) fails closed (stand held, ledger row `drop_held_judge_unavailable`). Switch state: `data/flow_switches.json` has `stand_batches` true (file changed 12-09 15:27), but the last ledger row is 12-09 08:04 and Du is stopped, so the new path has not yet run: zero rows for `drop_held_judge_unavailable`, `drop_held_reaffirmed`, and no dissolved row carries `judge_batches`. Effect on the pile today: failing open did not grow it; the risk after restart is the opposite (holding on failure grows it, D-1296's own defeater).

## 8. Does the problem still exist; what to measure
Yes, both. The pile is growing (+200 a month) and the old failure still lives until restart. After restart measure: share of asks ending `drop_held_judge_unavailable` (target near 0); batches per ask and seconds per ask (about 5 calls at 40 s, so about 3 minutes, off the lock); how many stands are held more than 7 days; stands denied then dissolved anyway; and whether batch verdicts disagree with each other (D-1296 defeater). Also the hand-labelled blind sheet that D-0546 asked for.

## 9. My read
Keep the judge, rewire as D-1296 already ruled; firm (about 80%) that the batched path is right, less firm that the judge's yes/no is accurate (F-3633 is inferred only).
Fix for 62k to 111k under the founder's rule (never cut): the built batching is it. It packs whole deed entries to fit each call (room is about 23.5k characters beside the prompt), sends each batch, drops if any batch finds a defeater. Checked against a copy of the database: in the last 20 days no single deed entry exceeds 11.9k characters, so none is too big for the 8k lane and none would be left unread. Alternatives if the founder wants a single read: a bigger-window seat for this judge (the Ramses mixtral lane, or a model with 32k+ window) but that moves the judge off the CPU hub and its 8k fixed window; splitting the prompt by deed kind is worse since it adds calls without need. Do not trim. No new decision opened, D-1296 covers it. One thing to watch: `plan_batches` falls back to "a later lane of the chain", but the chain has one lane, so a single over-sized entry (not seen in 20 days) would hold the stand forever with no way out.
Could not establish: whether the 3-minute multi-call judge, plus holding on failure, is acceptable on the stand pile, because the new path has never run live; and whether the judge's accuracy is any better than the wording shortcut F-3633 found.
