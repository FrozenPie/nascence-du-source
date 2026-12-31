# Self-claim-deliberation broadcast kind: what it was for, and what to do now it cannot fire (J-3487)

> **Status: 🔵 DESIGNED — analysis only (J-3487, 2026-11-06): options A (leave dormant) / B (same-cycle re-key behind a default-off flag) / C (remove) laid out, no code changed; waiting on the founder's A/B ruling (build job J-3497 is needs_input).**

```plan-state
stage: retired
phase: J-3487 written 2026-11-06; options laid out, no code changed; founder picks A or B
verified: 2026-11-18
next: Closed D-0811 (A, leave dormant); revisit per its defeater
cluster: 7
```

Founder ask (chat, 2026-11-06, decide-review): J-3137 disarmed the conversation self-claim scan's next-cycle think
licence, so the GWT broadcast kind `self-claim-deliberation` can no longer fire. What is it, who reads it, should it
be left dormant, re-keyed or removed? Also: is J-2860 (retry the Executive and Critic with think=False) still wanted?

Evidence grades: **V** = verified from a file or log read this session, **I** = inferred, **G** = guess.

## 1. What the kind is and where it lives (V)

- Posting: `core/orchestrator.py` ~1555-1595. Three kinds are chosen in priority order: `principle-voiced` (a guidance
  note was voiced), `self-claim-deliberation` (`elif _s2_this_cycle`), `corrected-turn` (human cycle, Critic still
  rejecting). The posted text is the cycle's **output**, i.e. what Du already said to Travis (or, on an idle cycle, his
  own thought), capped to 300 characters by `core/broadcast.py:post`.
- `_s2_this_cycle` is `bool(self._s2_license_next)` read at ~1146. The only assignment of `_s2_license_next = True` is
  in `_conv_scan_apply` (`core/orchestrator.py` ~275), and J-3137 put it behind `CONV_SCAN_ARMS_THINK_LICENSE = False`.
  So the `elif _s2_this_cycle` branch is unreachable today. Nothing else sets `_s2_license_next` (grep of core, nodes,
  scripts).
- The kind label itself is read by nothing that switches on it. `grep` finds it in only three places: the orchestrator
  branch, the `_reentry_shadow(output, _bc_kind, ...)` call (kind is just a log label in `core/reentry.py`, and
  `REENTRY_ADMIT` is False since D-0540), and the injection-log tag `broadcast:<kind>`.

## 2. What it was meant to do (V for the text, I for the intent behind it)

`core/broadcast.py` header: the lane scheduler gave GWT admission control but no broadcast, so "a truth can win the
stage once and never spread" (the triple-lens review, Spine B's delivery failure). P1 is a small buffer (cap 4, 2 h
fresh, one consume per idle cycle). High-value conscious winners are posted; the idle monologue consumes each once as
"Still with you from earlier - you concluded: ..." and logs it as an injection so a broadcast-seeded thought never
counts as spontaneous evidence.

For this kind the intended high-value event was: Travis contradicted a held self-claim, Du deliberated (System-2, the
ACC-to-control transfer in the 2026-07-02 Wave-1 note), and the conclusion should not die on the human turn. The
broadcast was the "it carries over into his own thinking" half; the licence was the "he deliberates instead of
reflexing" half. J-3137 removed the first half's trigger because the second half broke the turn (F-3484, F-3510).

## 3. Who reads it (V)

- Consumer: `nodes/inner_monologue_node.py` ~3700-3715 pulls one fresh item per idle cycle into the seed, tags
  `self._moment_source = "broadcast"`, writes `broadcast:<kind>` to `data/guidance_injection_log.jsonl`, and calls
  `core.moment.texture()` (shadow, flag-gated).
- Reader of the OUTCOME: none found. `guidance_behavior_judge.py`, `guidance_learning.py`, `pursuits.py`,
  `liveness_audit.py` and the HUD builders read the injection log, but none of them selects `broadcast:` rows or
  compares thoughts after a consume with thoughts without one. So this is read-path-live (the content is consumed) but
  effect-write-only (nobody measures whether the echo changed anything). By the project's own rule that is the #1
  failure shape, and it applies to all three kinds, not only this one.

## 4. How often it fired and what happened (V counts, I on effect)

From `C:/Nascence/data/nascence.log` (read-only grep, whole file): `[broadcast] posted` = 225 in total:
**principle-voiced 214, self-claim-deliberation 8, corrected-turn 3**. `broadcast consumed` = 222 (211 / 8 / 3), so
every self-claim-deliberation post was consumed. The 8 posts: 07-03 (2), 08-09 (2), 08-11, 08-13, 08-30, 09-04. The
last was 2026-09-04; none since. Of the 11 licences ever granted, 8 reached a broadcast; the other 3 are the cycles that
ended in executive silence or produced no output (consistent with F-3484, F-3510).

Two of the 8 posts were on internal (idle) cycles, not replies to Travis: the licence went to whichever cycle came next
(F-3650). So even at its best the kind mixed "deliberated reply to a challenge" with "an idle thought that happened to
be next".

Effect: one hand-read sample (08-30 09:34 consume, the thought at 09:36 picks up "the river of my localized flow ...",
the same metaphor Travis had just taken apart) is suggestive and **inferred only**; one case proves nothing and there is
no instrument. Frequency is about one post per two weeks while the licence was armed; principle-voiced is 27 times more
common.

## 5. A fact that changes the design space (V, 11 of 11)

The conversational scan runs on the human cycle itself and finishes **before that same cycle ends**. For all 11
contradicted scans ever logged (`data/self_implication_conv_shadow.jsonl` row `ts` versus the matching
`[CYCLE <id>] complete` line in `nascence.log`) the scan row was written 8 to 24 seconds before the cycle completed
(07-03 13 s and 10 s, 08-09 13 s and 14 s, 08-11 20 s, 08-13 10 s, 08-30 8 s, 09-04 24 s and 11 s, 09-05 16 s,
09-28 9 s). The old design keyed on the NEXT cycle only because the licence had to go in before the Reflection/Executive
of a later cycle ran. A broadcast does not have that constraint: it is posted at the END of the reply cycle, where the
scan result for that very turn is normally already in `self._self_impl_conv_task`.

That removes the F-3650 mismatch (the echo of an unrelated next cycle) and needs no "acts later on its own" flag:
the cycle that answers the contradiction is the cycle that posts. Caveat: 8 s is a margin, not a guarantee, so a
re-key must use `task.done()` (never await it) and fall through quietly when not done; and the 11 are a sample of one
model (qwen3.5:9b scan on the hot lane), a slower scan would miss.

## 6. Options

**A. Leave dormant.** No change. Cost: a branch whose name says "deliberation" that cannot fire, and no echo of a
reply-to-a-contradiction into idle thinking (the cases are rare, 8 in 4 months, and some contradicted turns still
broadcast as `corrected-turn` or `principle-voiced`). Risk nil. The honest label in the code is a comment saying the
branch is dormant behind `CONV_SCAN_ARMS_THINK_LICENSE`; that comment can ride on the next orchestrator edit.

**B. Re-key to the same-cycle scan result, behind a default-off flag (recommended if the founder wants the echo).**
In the broadcast block, add a branch after `principle-voiced`:
`elif <flag> and scan task is done and its result["contradicts"]: _bc_kind = "self-claim-contradicted"` (new label, so
logs never confuse it with the old licensed kind). Default off; with the flag off the code posts nothing new. Add a
shadow row (`would_post`, cycle id, claim, kind collision with the other two) so a flag-on decision can be taken from
data. No licence, no think, no extra LLM call, no new latency, nothing scheduled for later. Founder laws: additive and
default-off; nothing leads Du (the echo is his own words, already said); decoupled judge unaffected. Needs a named read
job for the effect (see section 7) or it repeats the write-only shape.

**C. Remove the branch (and `_s2_this_cycle`).** Cleanest code, but it deletes the path that restores the old
behaviour if D-0531's defeater fires (a hot-lane model where think=true works). D-0531 names that defeater explicitly;
removal pre-empts it. Not recommended.

**Re-keying the NEXT cycle instead** (a `_self_claim_pending` flag, no think): reproduces exactly the F-3650 fault and is
the "system acts later" shape the founder law forbids. Not recommended.

My pick: **B in shadow, or A if the founder judges 8-in-4-months not worth a flag**. Either is safe; B is only worth
building together with the effect measure in section 7, because without it the new kind would just be a fourth
unmeasured echo.

## 7. The missing effect read (applies to every broadcast kind)

A read job for broadcast effect should compare, per consumed item, the next 3 idle thoughts' `about` and text against
a matched control (idle cycles with no consume), using `data/guidance_injection_log.jsonl` (`cycle_id` =
`broadcast:<kind>`) joined to `data/monologue_log.jsonl` by timestamp. With 214 principle-voiced rows there is already
enough for that kind; self-claim kinds are too few to power it alone. The judge must be a different model family from
the one that wrote the thoughts (decoupled-judge law). Spawned as a separate job, see the follow-ups.

## 8. Is J-2860 still wanted? (V on facts, the decision is Travis's)

J-2860 has three parts: (1) in `call_node_json`, retry once with think=False when a think=True call returns empty or
unparseable content; (2) on a human cycle separate node FAILURE from chosen silence and rerun the Executive once
without the licence; (3) add a `think` boolean to the training-log and latency rows.

What changed: the only grant that hit the Executive and Critic was the self-claim licence, now off. The remaining
`think_license = True` site is the Voice retry after an unmet checkable task constraint (`core/orchestrator.py` ~1485),
which is Voice only (the retry does not run the Executive or Critic) and has not fired since **2026-07-02** (7 `[constraint]
UNMET` lines in total, all test-style prompts, all before that date). `grep` finds no other `think=True` call.
Unlicensed Executive calls were healthy (77 of 77 in 7 days, per the J-2860 briefing). The code check: master's
`call_node_json` (`core/model_client.py` ~690-740) still retries with the same `think` value, so part (1) is NOT in
master, and nothing in master retries with think=False.

So the live exposure that motivated the job is closed by J-3137. What J-2860 still buys:
- (1) is insurance for the D-0531 defeater (flipping the licence back on) and for the Voice retry. Worth building
  only when one of those is about to be used; until then it is a change to a hub file for a path that does not run.
- (2) is licence-independent and still true: an Executive failure on a human turn drops Travis's message with no
  reply and cannot be told apart from deliberate silence in the log. That is worth doing on its own, but nothing
  currently shows the failure happening unlicensed (the 3 recorded were all licensed). I have no data that it happens.
- (3) is a measurement field; cheap, and the only way to ever compare licensed vs unlicensed output. Keep if the
  licence will ever be armed again.

Recommendation: **shrink, do not drop**. Keep (2) and (3) at low urgency as a small hygiene build, and move (1) behind
the D-0531 defeater (build it in the same change that re-arms the licence, never before). Ask Travis to confirm,
because D-0531's ruling text says "also do J-2860" and I should not narrow a founder ruling on my own.

## 9. Follow-ups spawned

Findings F-4107 (kind unreachable, same-cycle re-key feasible 11 of 11), F-4108 (no effect reader for any broadcast
kind), F-4109 (J-2860 exposure after J-3137). Jobs: J-3496 (lab, effect-read of all broadcast kinds), J-3497
(build, same-cycle re-key behind a default-off flag, needs the founder's A/B ruling). J-2860 left open and untouched.

## 10. Limits (what I did not check)

- The effect of any broadcast on later idle thought is not measured; section 4's sample is one case.
- I did not read the 214 principle-voiced posts, so "27 times more common" is a count, not a quality statement.
- `nascence.log` timestamps are local time and I matched scan rows to cycle-complete lines by 8-hex cycle id; the 11 of
  11 result is exact for those ids, not a model of future scan latency.
- No Ramses call, no live process, no code or data change.
