# Swap plan, evidence brief for GPT, and the J-4083 check

## Session timing
- **Session started:** 2026-11-30 00:10:22 UTC
- **Last message before wrap:** 2026-11-30 01:00:47 UTC
- **Wrapped:** 2026-11-30 01:00:48 UTC

## Continue with
- Goal: find out what Du actually lacks, what exists but does not work, and what works but is not integrated (GPT's own framing), without building anything yet.
- First action: read the live effect of the commitment achievement gate (J-4083 / D-0815 / D-0921) once Du has been up a few days, and correct J-4083's stale "in_progress" status (started 11-17, no running session). Its fix is already built; do not re-investigate the cause (F-5027, F-5082, F-5518).
- Also owed: find the 20-measure scorecard (the 11-16 write-up mentions it; estate search found only `the_consciousness_program`) and assess whether GPT's eight-level ladder (absent, designed, implemented, operational, demonstrated, reliable, integrated, developmental) can extend it without a second measurement system.
- Do not redo: the swap-history mining (F-6018), the 11-25 pilot (F-6019, F-6020), the Wu Wei retention re-run (F-6017), or the evidence gathering for the GPT brief.

## Summary
An outside review of Du (pasted by Travis, T-0200) led to a staged component-swap identity plan, which was folded into the shelf A-B-A plan as section 9b. Offline reads produced F-6017 to F-6020, then three subagents gathered evidence for a brief for GPT; GPT's replies were logged as I-0217 and led to a check of the commitment judge fault J-4083, which turned out to be mostly fixed already.

## Decisions
- Founder yes in chat to fold `component_swap_identity` into `docs/shelf/model_swap_aba_test.md` (section 9b). No `/decide` entry was opened; the shelf plan stays parked under D-0782.
- Founder agreed to commit, and to write the brief as an honest case (limits stated) instead of an advocacy piece. GPT also agreed to drop its proposed "Cognitive Evidence Framework"; extend the existing scorecard and I-0159 instead.
- No ruling made by Claude is recorded as Travis's.

## Builds
- `docs/staged/component_swap_identity.md`: staged plan, now a pointer (stage deferred) with the swap table, invariant measurability, F-6019 pilot and the achieved-fall note (T-0200 promoted to it).
- `docs/shelf/model_swap_aba_test.md` section 9b: identity invariants, an optional single-judge-seat arm S, pilot lessons. Nothing in sections 1 to 9 changed.
- `docs/reviews/nascence_evidence_brief_for_gpt_2026-11-30.md`: five-rung claim ladder, three corrections to the 11-16 write-up, ten new items with controls and limits, seven counter-items, six tests, five questions.
- `docs/reviews/gpt_reply_to_evidence_brief_2026-11-30.md`: condensed (not verbatim) record of GPT's replies plus our assessment.
- Ledger entries: T-0200; F-6017, F-6018, F-6019, F-6020; notes on I-0157, I-0159, I-0193; I-0217. Commits `36673849`, `2ca7c12b`, `62382fbe` (explicit paths only; the last also carried another session's F-6021).

## Fixes
None to code. One correction to my own earlier claim: F-6018 said the 11-25 swap had "4 to 5 weeks each side"; F-6019 showed only 5 days after.

## Findings
- F-6017 [inferred]: Wu Wei was re-taught 11-16 so F-4814's timeline is wrong; uses persist every month after 08-29 at a lower rate; read it with F-4818 (no lasting stance change) and F-4816 (the 11-14 surfacing came from a random memory in the prompt). Vocabulary persistence, not shown reasoning change.
- F-6018 [inferred]: past swaps and measurability; best natural pilot was 11-25 mixtral to falcon3:7b.
- F-6019 [verified]: that pilot is inconclusive (5 days after, 7 of 8 rates inside control).
- F-6020 [inferred]: the "achieved" fall matches commits 8bd41abe and c768e40c (11-21: content-word overlap rule, judge gate on achieved retirement), not the swap. "Achieved" is not a valid identity invariant in any window containing them, and the swapped judge is in that gate's path.
- Best new evidence for the GPT brief: F-4833 (term not in weights: 0/100 bare, 66/100 with the sentence in the prompt), F-4986 (offered goal appears in next thought 23.3% against 1.6 to 4.6% controls), F-5993, F-5935. Strongest counter: F-4818, calibration (F-4982, F-5036), Pukeko (F-5726), closure 0 of 93 and 0 of 40.
- GPT's key correction, accepted: several "impaired functions" are absent mechanisms (confidence is a stored constant, closure was graded not produced until 11-16, draw and code hands never fired F-5618). Different fix: build the mechanism.
- No human-comparison reasoning benchmark exists; T-0086 was dropped. GPT's proposed 8-category battery on four arms and its A/B/C ablation are in I-0217.

## Open
1. Read the commitment gate live (J-4083 / D-0921 defeater: fulfilled share under 20%). Blocked on Du being up and the reworded judge prompt J-4587 being live. Next: after a few Du-up days, run `scripts/achieved_fulfilled_share_read.py`.
2. Close J-4083's stale status. Blocked on: confirming the branch work is merged (commit 6d62d11d is on master per `git log`, but `git branch --contains` also lists jobrun branches). Next: check and mark done with a note.
3. Find the 20-measure scorecard and assess the eight-level ladder against it. Blocked on: locating the file. Next: grep `docs/reviews/du_humanity_check_2026-11-16.md` and its sources.
4. D-1104 and D-1105 (identity_estate) still need Travis's ruling; `/decide-review` can take both.
5. `perceptual_identity` Phase 1 shadow matcher unbuilt (touches `core/sensorium.py`; run `udms_get_change_dossier` first). Founder call on whether to build.
6. Reasoning battery and ablation from I-0217: not designed. Next: promote to a plan only after the scorecard check.
7. I-0157 retention reads for mindfulness, amor fati and Jung could be re-run with a normalised denominator; F-6017's method was rebuilt because `lessons.py` is gone.

## Warnings
- Du was down when this ran (log ends "shutting down" 2026-11-30 12:43 local). Numbers about the swap and retention come from subagent scripts I did not re-run; spot checks covered F-4986, F-4833, F-5935, F-4818 only.
- `docs/staged/component_swap_identity.md` is a pointer now; edit the shelf plan, not it.
- Shared tree: many other sessions' edits and staged renames (scripts/jsondu to scripts/dux1) are present. Commit by explicit path only; never stash or reset.
- The F-6020 commit includes another session's F-6021 row because findings.jsonl was committed whole.
- The GPT reply record is condensed by Claude, not verbatim; the full text is in Travis's GPT thread.

## Pointers
- `docs/staged/component_swap_identity.md`
- `docs/shelf/model_swap_aba_test.md`
- `docs/reviews/nascence_evidence_brief_for_gpt_2026-11-30.md`
- `docs/reviews/gpt_reply_to_evidence_brief_2026-11-30.md`
- `docs/reviews/nascence_writeup_for_gpt_2026-11-16.md`
- `core/commitment_ledger.py`
- `data/logs/commitment_achieved_shadow.jsonl`
