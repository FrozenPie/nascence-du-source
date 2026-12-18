# Judge / grader fallback chains that can end on the hot lane: audit, 2026-12-11

Job J-5902, finding source F-6896, rule D-1445 (decoupled judge). Read-only: no code, no server, no model call.
Prior art named first (CLAUDE.md search rule): F-1903 / J-1347 (2026-09-25 audit of every `"background"` consumer and the
documented TRAP in `core/schema.py` SERVE_CHAINS comment, lines 1158-1171); J-0311 and J-3345 (sitting, narrative chapter
coder decoupled); D-0569 (no hot fallback for the grounder). This audit re-checks them against today's code.

## Answer in four lines

1. **No live judge, grader or witness has a fallback chain that ends on the hot lane (:11433).** Every judge seat
   (judge panel, left lane, sitting, competence witness, follow-line, curiosity worth, refinery, voice fidelity,
   episodic-buffer judge, ground grade, goal change, narrative chapter coder, decomposed critic) is a single-endpoint
   constant; a down hub returns None / fails open.
2. **Two code paths can reach hot through a shared chain.** (a) `core/commitment_ledger.py:853` `_judge_defeater`
   (`judge_mixtral` or `background` or `hot`): dormant today because the `judge_mixtral` key exists. (b) `SERVE_CHAINS["background"]`
   = [:11441 Ramses, hot :11433] used by the guidance classifier (live) and a handful of Du-as-author callers.
3. **Qwen judging Qwen today is by primary design, not by fallback**: the commitment scan (live, 1,134 calls in 7 days),
   the self-implication scans, the reply stand scan, the Critic node. Table B.
4. **`judge_mixtral` is not mixtral.** `core/schema.py:1187` points it at falcon3 :11440 since 2026-11-25. The seed in the
   briefing (chain ending on hot while :11438 mixtral has 0 calls) is right about the code shape, and wrong that it can
   fire now: the lane list is never empty.

## Table A: chains that touch the hot lane through a fallback

| # | file:line | role | judges output of | chain in order | when earlier seats fail | live? |
|---|---|---|---|---|---|---|
| A1 | `core/commitment_ledger.py:853` (`_judge_defeater`, P-0037) | judge (may a held stand be dropped) | the scan on hot that formed the stand (Qwen) | `SERVE_CHAINS.get("judge_mixtral")` = [127.0.0.1:11440 falcon3] -> `"background"` [11441, **11433**] -> `["hot"]` | The `or` chain only advances if the dict KEY is missing, not on a hub failure. Hub down: `call_node_json` raises or returns None, `_err="no_verdict"`, returns None, the gate verdict stands (fail-open). | LIVE, 64 calls/7d. Hot path reachable only if the `judge_mixtral` key is deleted in schema.py. |
| A2 | `core/guidance_learning.py:781` `_classify` (P-0018), called from `integrate_guidance` at `nodes/inner_monologue_node.py:1853` with `self.base_urls` | classifier (relation of a new lesson to a held belief: supports / refines / contradicts) | the principle that `capture_shadow` wrote on **hot** (P-0014, orchestrator.py:998) | `self.base_urls` = `SERVE_CHAINS["background"]` = [:11441 command-r7b, **:11433 hot**] | Ramses down or breaker open: `call_node_json` walks to hot (transport failure falls through). Qwen then classifies a lesson Qwen wrote. | LIVE (sleep-time, own try block). calls_7d not recorded. |
| A3 | `core/model_client.py` breaker (J-1832) | not a judge, an amplifier | any `background` caller | trips :11441 after 3 consecutive timeouts, 300 s cool-off | While tripped, every background-chain caller goes to hot at once (comment at model_client.py:831). A2 inherits it. | LIVE |
| A4 | `core/orchestrator.py:3269` `_reentry_shadow._revise` (P-0016) | generator (re-express reply) | n/a (Du authoring; judged elsewhere) | `background` [11441, 11433] | 72 of 338 calls since 09-02 fell to hot. Not a judge, listed because it is the same chain. | LIVE, 8 calls/7d |
| A5 | `core/essay_lesson.py:1195` `closed_book_shadow` (P-0113) | Du re-derives, a shadow measurement | essay | reuses the author chain `base_urls`, `background` [11441, 11433] | falls to hot | SHADOW |
| A6 | `core/essay_lesson.py:977` `self_predict` (P-0077) | Du rates his own essay (felt half) | his own essay | first element only (`list(base_urls)[:1]`, J-3081) = :11441; when `essay_chapters.on()` it uses `essay_chapters.HOT` :11433 | deliberately no hot fallback; with the chapter switch on, the rating IS on hot | LIVE, 1 call/7d. `FELT_FEEDS_SELF_MODEL = False` so it reaches no behaviour. |

Other `background`-chain callers in the registry (consolidation, curiosity, subconscious T2/T5/T6, refinery, memory levels,
grounded learning, chapters, essay compose, Grand Work, session epoch) are Du's own **authoring** voices, where falling to hot is
documented as correct (schema.py:1158-1160). They are not judges; the review of what judges them is Table C.

## Table B: Qwen judging Qwen by primary seat (no fallback needed, the seat IS hot)

| file:line | role | judges | seat | flag / status |
|---|---|---|---|---|
| `nodes/inner_monologue_node.py:6675` -> `core/commitment_ledger.py` `scan_shadow` (P-0038) | detector (stand taken or dissolved) | the idle thought written by hot qwen3.5 | `self.conscious_urls` = hot [11433] | LIVE in effect (forms stands, sets importance, feeds identity). 1,134/7d. Comment at line 6658 says "the SAME model that writes the thought". |
| `nodes/inner_monologue_node.py:6719` -> `core/self_implication.py` `scan_shadow` (P-0036) | scan | idle thought | hot (registry row says background, stale) | WRITE-ONLY, 1,366/7d |
| `nodes/inner_monologue_node.py` via `orchestrator.py:1466` `scan_conversation_shadow` (P-0015) | scan | the Reflection draft | `SERVE_CHAINS["hot"]` | LIVE shadow |
| `core/reply_commitment_scan.py:191` (P-0149..0151) | scan | the voiced reply | `SERVE_CHAINS["hot"]` | SHADOW / DORMANT |
| `nodes/idle_thought/after_thought_train_fork_shadow.py:39` `PROVE_URLS` (P-0161) | proves a branch (generator of the proof) | n/a; the separate vote is on `SEAT_URL` gemma :11439, so decoupled | hot | DORMANT |
| `nodes/subconscious_node.py:63` `_T4_URLS`, `:1753` active imagination (P-0054) | Du's own authoring | n/a | hot | LIVE, 332/7d (authoring) |
| `core/competence.py:899` stability loop | measurement of the hot model by the hot model, by design ("measure the substrate that actually answers") | itself | hot | LIVE |
| `core/self_interrogation.py:181`, `core/scholar.py:360,483`, `core/deliberation.py:240`, `core/grounded_learning.py:208` | Du's own questions, reading, deliberation | n/a | hot | authoring |
| `core/night_likelihood.py:40` `HOT_URL` | forced-choice relevance score by the frozen model | arrivals, not Du output | hot | SHADOW, J-5888 |
| Critic node P-0008, Episodic buffer P-0006 | node veto on the hot Reflection draft | hot draft | hot (NodeBase `lane: hot`) | LIVE; 61/7d for Critic. Same-model by design of the node graph. |

## Table C: the independent seats, chain by chain (all single-endpoint; none reaches hot)

| file:line | role | judges | seat | on failure |
|---|---|---|---|---|
| `core/judge_panel.py:64-65` JUDGE_1 and JUDGE_2, `:111` TIEBREAK; `_ask` | panel judge (about 25 keys: advances, resolves, follows, evidence, closure, goal set-down...) | hot-lane thoughts | both seats falcon3 :11440 since 2026-11-25; tiebreak granite :11437 Ramses | `_ask` returns None; ruling unavailable or `{"rulings":0}`. No hot fallback in the module. Weakness is F-6896 itself (one voter), not a hot leak. |
| `core/lane2.py:1165` `_TIEBREAK_LANE2` + `tiebreak_url=` at 1385, 1406, 1834, 2418 | lane-2 panel tiebreak | Witness output | gemma4 :11439 | None |
| `core/left_lane.py:53` BASE_URL; `grade_essay`, `grade_work`, `grade_self_revision`, consolidation-gist judge | grader | essays, schoolwork, T4 revisions, gists | gemma4:12b :11439 | fail-open, neutral. `ground_thought` has no hot fallback (D-0569, line 483). |
| `core/sitting.py:231` `_JUDGE_URLS` | dwell-release judge (P-0046) | the dwelt idle thought | [:11441 only] | fails open at call site |
| `core/competence.py:230` `_TIER3_WITNESS_URL` | tier-3 witness (P-0041) | hot answers | :11441 only | probe skipped, DORMANT |
| `core/follow_line.py:94-96` `LINE_URLS`, `core/narrative_quality.py:72` `CHAPTER_CODER_URLS` (:11436, `:11433` stripped) | gen stops / coder | follow-line, chapter text | single endpoint | llm=null, skip reason logged |
| `core/curiosity_worth.py:69` | worth judge | candidate questions | granite :11437 | None |
| `core/refinery.py` `_judge_faithfulness`, `core/ground_grade.py:105`, `core/goal_change.py:89`, `core/voice_fidelity.py:56`, curiosity pre-fire | judges | insight, grounder, goals, voice, question | `judge_panel.JUDGE_1/JUDGE_2` or :11440 | None |
| `core/episodic_buffer_judge.py:60` | shadow judge | episodic-buffer scene | [:11439 gemma, then :11440 falcon] "never the hot lane" | None |
| `core/decomposed_critic.py:213` | five-check integrity judge (P-0017) | hot draft | :11439 gemma, comment says deliberately no fallback | fails open |
| `core/commitment_ledger.py:553` `_achieved_shadow`, `:975` second look | cross-family shadow judges | stands | `judge_mixtral` lane only, "NO fallback to the hot qwen family" | `no_judge_mixtral_lane` row |
| `core/reentry_p2.py:484` | reviser | commitment drafts | `background` minus hot urls (v4, D-0593) | skip |
| `core/peers.py:675` stance judge | judge | peer letters | JUDGE_1 + TIEBREAK | None |
| `core/code_hand.py:97-106`, `core/image_eye.py:69` | not judges; seat selectable by env var, may be set to `hot` (image_eye defaults to hot) | | | n/a |

## Findings from the audit

- **Latent, not live:** A1 (commitment_ledger.py:853) keeps the pre-J-1347 fallback expression. Its own comment says
  "Keep a dedicated non-hot lane ahead of background/hot". The same file's other two judge callers (553, 975) fail closed
  correctly; A1 is the one inconsistent one.
- **Live exposure:** A2, the guidance classifier, is the only live judge-role call whose chain can end on hot, via
  `self.base_urls`. It labels the relation of a lesson to a belief; the lesson text was itself written on hot at capture.
- **Registry drift** (what the registry says versus the code): P-0046 (sitting), P-0044 (follow_line), P-0048
  (narrative chapter), P-0077 (self_predict) are marked "fails over to hot" or "background"; code is single-endpoint and fails
  open (or first-element only). P-0036 says background; code runs it on hot (conscious_urls). The registry over-reports the
  hot exposure for four rows and under-reports it for P-0036.
- **Not leaks, but weaker than they look:** the whole panel is falcon3 in both seats since 2026-11-25 (F-6896), and the
  gemma :11439 hub (left lane, tiebreak lane 2, decomposed critic, episodic buffer judge) is reported failing ~80% of calls
  (judge_panel.py:62), so many of those independent seats are returning None, i.e. no judgment, rather than a wrong one.
- **Breaker coupling (A3):** a Ramses :11441 outage sends A2 and every authoring `background` caller to hot at once.
- Scripts under `scripts/` were not enumerated for judge chains (labs, not in the live loop). `docs/prompt_registry.jsonl`
  lane text was used only as an index; every row in the tables was re-checked against the code line shown.

## DuX1 and the self-revision line

The judges that label relations (A2 classifier, panel keys such as follows / advances / bears) are knowledge-makers inside Du.
If DuX1 later stores such a label as a typed link, it should carry `rater` (model and port actually served, from the `served`
argument of `call_node_json`, J-3118), `method` (the prompt id) and time, so a link written by a hot-lane fallback is
distinguishable from one written by an independent seat. Today `served` records which URL answered; A2 does not log it. DuX1
stays lab-only; nothing here wires it live. Independent measurement of any label still needs a different-family check.

## Questions for the founder (not rulings)

1. A2 (guidance classifier): should it fail open (no classification, lesson stays queued) rather than walk to hot when Ramses
   is down, as sitting and the competence witness do? A related option: pin it to a single :11441 endpoint like `LINE_URLS`.
2. A1: remove the `background` and `hot` tail from `_judge_defeater` so a missing lane key fails open, as the two sibling
   callers already do?
3. Should the breaker (A3) stop sending judge-role calls to hot, as opposed to authoring calls, once a lane is tripped?
4. Is the commitment scan (Table B, first row, 1,134/7d, live in effect, same model as the thought) in or out of the D-1445
   redesign scope? It is the largest same-family judge by volume, and it is not a fallback.
5. For the panel itself (F-6896): wait for the CPU benchmark as ruled, then redesign.
