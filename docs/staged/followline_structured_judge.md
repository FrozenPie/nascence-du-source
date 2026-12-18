# followline_structured_judge - Follow Line judges that return what they found, not one boolean

> Scope note 2026-12-12 (plan review, D-1502 ruled): section 7 answered (model-in-Du judge yes; DuX1 side file only; 80 percent gate; show partly; bears stays apart from D-1393 b). Readings share the record format of [knowledge](knowledge.md) K1 (rater, reading, confidence), and the pair-reading record is built once with [sleep_as_a_mode](sleep_as_a_mode.md) 3.8.

```plan-state
stage: staged
verified: 2026-12-12
next: Founder answers section 7. Then Phase 0 (hand labels for the 12 recorded-vs-structured disagreements, no model call) and Phase 1 (offline model comparison after J-5033 picks seats; needs the CPU lane free).
```

> **Status: STAGED (2026-12-11), design only.** J-5905, from F-6893. No code, no switch, no model call made writing this. Parent plan: [follow_line](follow_line.md). DuX1 stays lab-only and is not wired live.

## 0. In one paragraph

The three Follow Line judges (a grounds-and-why, b consequences, c objection) each read a lot and return one boolean. The reason
behind the boolean, which ground bears, which consequence is real, how far an objection cuts, is thrown away, and so is the
information that would let Du see why a thing was shown or withheld. This plan has the judge return a small structured reading per
item, records each reading as a typed, confidence-bearing link in DuX1 (with rater, method and time), and decides what Du reads from
the details instead of from one flag. The judge is treated as a knowledge-maker inside Du: its readings are claims, never ground truth.

## 1. What exists (searched first)

- **The judges.** `core/follow_line.py`: contracts `_JUDGE_A_SYS`, `_JUDGE_C_SYS`, `_JUDGE_B_SYS` (about lines 372-390), each ending "Answer ONLY JSON:
  {"supported"|"cuts"|"follows": true|false}" with "when uncertain, answer false". `_judge` (line 1290) runs the panel and maps to yes | partly | no | unclear
  (judges down = unclear; a panel split on `cuts` is not a cut, D-0596). `render` / `render_items` (lines 1597-1602) build the return from typed cargo fields and the
  judged flags: a in (yes, partly) shows grounds and the why; `unclear` shows a plain label; `NOT_SETTLED_SHOWS_GROUNDS` shows grounds even when the judge says no.
- **Replay numbers (from the J-5905 briefing; the replay itself was not re-run or re-read here):** judges change what he reads in 37.1 pct of 1,909 runs; 0 'partly'
  verdicts; no why stored in 6,433 rows.
- **The prototype.** F-6893 (inferred): `scripts/lab_J5033_fl_structured_judge.py`, Gemma-26B-A4B on CPU, thinking off, 36 stored inputs (6 recorded-no and 6
  recorded-yes for each of a, b, c). 36 of 36 parsed, median 22.5 s. Output is per ground `bears` (yes/partly/no) plus `kind` (thematic, read_about, instance, fact),
  per consequence real / restatement / vague, per objection `scope`/`issue`. Rows: `docs/lab/J-5033_cpu/fl_structured_gemma26.jsonl` (and a qwen35 file). Against the
  recorded falcon verdicts: recorded-no agreed 5/6 (a), 6/6 (b), 3/6 (c); recorded-yes said not-yes on 5/6 (a) and 5/6 (b). Not hand-scored; who is right is unknown.
  Related: F-6885 (falcon3 yes-biased on cuts). D-1445 (ruled 2026-12-11): both panel seats are read as ONE voter (both falcon3:7b since 2026-11-25) until J-5033 picks two different-family seats.
- **The edge store.** `core/memory_edges.py` table `memory_edges(edge_id, src_kind, src_id, dst_kind, dst_id, edge_type, weight, provenance, created)`,
  `UNIQUE(src, dst, edge_type)`, writes by `INSERT OR IGNORE` (so one edge per pair and type, and a later rating of the same pair is silently dropped). There is no
  confidence column (only `weight`, default 1.0), no rater or method field (a free `provenance` string such as `nodes.subconscious_node._active_imagination`), and no
  supports / cuts / bears type. Read-only count 2026-12-11 (sqlite `mode=ro`, `data/memory/nascence.db`): 37,150 edges, all with `created` set;
  **created range 2026-06-07 13:56 to 2026-12-11 09:12 local** (the earlier None came from the wrong column name; the column is `created`, not `created_ts`).
  By type: resolves 11,609; made_from 6,224 (first 2026-12-10 22:23, so it is one day old); transformed_into 5,529; dreamt_from 5,342; answers 3,165; part_of 2,072;
  t4_crossing_evidence 1,274; kept_from 702; co_recalled_developing 547; correspondence_with 333; wrote_to 229; received_from 124.
- **Follow Line's only edge write** is `made_from` through `core/source_record.py` (product to source, `weight=sure`, line 146). It is not a judgment of support.
- **night_arrivals 'links' do not map to memory_edges.** In `data/night_log.jsonl` the `night_arrivals` stage reports `links` (e.g. 2, 32, 882 across three recent
  nights). `core/night_arrivals.py` (docstring lines 14-24, `read_links` line 131, write at line 340) appends them to `data/arrival_links.jsonl` (ids and a 4-digit
  similarity, no texts); a grep of that file finds no `memory_edges` or `add_edge` call. So those links are a separate, similarity-only store, not edges, and nothing
  here should count them as memory_edges writers. (Verified by grep of core/night_arrivals.py.)
- **Stage B** (D-1393, ruled 2026-12-09, option a): retire Stage B; it never injected, because "grounded" counted any retrieved memory whether or not it bore on the claim.
  That is the same failure this plan tries to avoid at the Follow Line: a yes/no on "is there support" that never asks which item bears. D-1393's defeater names a real
  support-for-this-claim check (option b) as the reopen condition; the per-ground `bears` here is a candidate for it, not a revival of Stage B. J-5901 is the offline STAGE_B replay (lab only).
- **DuX1 side.** `jsondu` (the DuX1 spec): records carry author, process, source, visibility; relation tiers are never silently upgraded; links live in the asserter's volume
  (rules 1-8, D-1192); "ratings by others hidden from Du"; the founder's 2026-12-01 ruling gives **several confidence ratings per record, one per rater, never averaged**,
  each with rater, method, time and visibility, a rating by anyone but Du hidden from reader `du` (jsondu section 1 and `cat_dux1_subject` section 3). The same text says a
  typed relation of this kind is **not yet in the spec**. First native writer of this shape: the deed_reading claims with `reading_of` and `led_to` links (jsondu 6b; "declare an edge type only when rows exist").
- **dux1_edge_writer** (parked, D-1129) says: "Any meaning-relation needs a seat that is not Du and whose output never enters Du's feed", and no `supports`/`causes` by inference.
  Since then the founder ruled (memory: Du is not the LLM, 2026-12-11; teacher/judge rulings D-1194/D-1195) that his own models are tools inside his mind and judging from inside is fine; the line is outside information from a source he should not have. So the parked rule's first half
  is superseded for judges that sit inside Du and are labelled fallible; its second half (no rating by anyone else reaches Du) still holds for outside raters. This plan asks the founder to confirm that reading (question 1).

## 2. The proposal

1. **Per-item structured output.** One call per judge, as in the prototype, returns for a: each ground `{n, bears: yes|partly|no, kind: instance|fact|counterexample|read_about|thematic, note}` plus the why `{follows, restates}`; for b: each consequence `{real|restatement|vague}`; for c: `{cuts: yes|partly|no, scope: whole|part|edge, issue}`. The old boolean is derived from it (a yes if any ground bears and the why follows; and so on), so a switch can fall back to the old contract.
2. **Typed links as DuX1 records, not edge rows.** Each item reading becomes a link record claim -> fragment (or claim -> consequence, objection -> claim) with: type (`bears_on`, `restates`, `cuts`), polarity, confidence, **rater** (the judge model and seat), **method** (this prompt version, thinking off, one sample), **time**, visibility. A second rating of the same pair by another model or a human is a second rating on the same link, never an overwrite and never averaged. It is written lab-side first, to a side file; memory_edges gets nothing, because it cannot hold more than one rating per pair (section 1).
3. **Display decided from the details.** Today a single flag picks the return. Proposed rule: show every ground the judge rated yes or partly, each with its kind in plain words; show the why only if it follows and does not restate; show consequences marked real; show an objection with its scope. "Partly" becomes a real state at the item level where the panel has never produced one. The return still states what he found and asks whether it holds, never what to do (the world never leads).
4. **Judge down shows a plain label and still shows grounds.** As now, `unclear` gives "could not get a clear look", but the grounds the retriever found are still shown, as `NOT_SETTLED_SHOWS_GROUNDS` already does for a no. A down judge must not hide material.
5. **Fallible, labelled.** The judge's reading is Du-side knowledge-making with a stated rater and confidence, never 100 percent, never fed to him as fact (nothing is a fact for Du). His own rating of the same item can differ and is stored separately.

## 3. What DuX1 must gain, and how this improves it

DuX1 gains a real test and a real first writer for relations no old store can hold:
- **A typed meaning-relation** (`bears_on`, `restates`, `cuts`) with polarity. The spec says this is not yet in it. Rows-first rule: declare the types only when this lab run has rows (the prototype already has 36 inputs worth).
- **Several ratings per link**, with rater, method and time, which memory_edges cannot hold (one edge per pair and type, `INSERT OR IGNORE`, no rater field, free-text provenance). This is the founder's 2026-12-01 requirement made concrete on a high-volume source: the judges produce ratings continuously.
- **A different-family cross-check as a second rater on the same link**, which is the first place the "never averaged" rule is exercised by two real raters.
- **Judged by what it lets us WRITE and LINK**, per the purpose ruling (2026-11-30), not by recall gain. The measure of success is whether the new links expose a thing the boolean hid (section 5).

## 4. Phases and kill conditions

| Phase | What | Kill or stop condition |
|---|---|---|
| 0 | Hand-label the 12 recorded-vs-structured disagreements (from F-6893) from the stored inputs, two readers, no model call. | If the structured judge is right on fewer than half of the cases where it disagrees with the recorded verdict, stop and keep the booleans. |
| 1 | Offline, after J-5033 picks seats: run 2 to 3 candidate models (the CPU benchmark `docs/lab/J-5033_cpu/` has gemma26 and qwen35) over a larger stored sample; score agreement with Phase 0 labels and across families. | Different-family agreement on `bears` below the gate the founder sets (question 3), or median time too slow for the cycle (22.5 s each at CPU; check lane cost). |
| 2 | Write the readings as DuX1 link records on a side file; check rows exist before declaring the types. | Fewer than a stated number of rows with confidence spread, or parse failures above the gate. |
| 3 | Shadow display: compute the item-level return beside the live one, log the difference, deliver nothing. | If item-level display changes the shown set in more cases than it should (measure against the 37.1 pct baseline), or shows "partly" in a way that changes what returns, stop. |
| 4 | Founder rules whether it goes live behind a switch, off by default, with a named owner for the flip. | Not entered without that ruling. |

## 5. Measurement

- Hand labels for the 12 disagreements (6 of 6 b-no agreed, but 5 of 6 recorded-yes on a and on b flipped, 3 of 6 on c either way); two readers; kappa between them.
- Compare models from the J-5033 CPU benchmark on the same inputs; a different family from the one that produced the recorded verdict (falcon3), per D-1445 and the independent-measurement rule.
- Count of items per run where per-item readings split (some ground yes, some no): this is the information the boolean destroyed.
- Whether the derived boolean matches the old judge on the cases where the old judge was right.

## 6. Risks

- **Convergence.** A judge that rates each ground and reads out kinds can become a recurring template; track diversity of `kind` and `note`.
- **Yes-bias moves, it does not leave.** F-6893 shows the Gemma output is stricter, not necessarily right. "Who is right" is unknown until Phase 0.
- **"Partly" changes what returns.** Today partly is rare to nonexistent; if the new judge makes it common, displayed content shifts. Shadow first (phase 3).
- **c may be answering a different question** (3 of 6 recorded-no gave yes, 4 of 6 recorded-yes gave no). Prompt wording needs checking before any scale-up.
- **One-voter panel (D-1445).** Any agreement figure from the two falcon seats is a one-voter number.
- **Edge store misuse.** Writing these as memory_edges rows would lose the ratings (single edge per pair, ignore on conflict).
- **Prompt registry.** A new or changed judge prompt must be registered (`prompt_registry.py check`) when it is built; not in this docs-only job.

## 7. Questions for the founder

1. **Who may judge.** May the structured Follow Line judge be a model inside Du (labelled, fallible, its readings stored as claims with rater and confidence), given the 2026-12-11 ruling that his own models are tools in his mind? That would supersede the first half of the parked dux1_edge_writer "judge seat that is not Du".
2. **Where the readings live.** DuX1 side file only (my proposal), or also a new edge type in memory_edges with its own table for multi-rater ratings?
3. **Gate.** What different-family agreement on `bears` is enough to move from Phase 1 to Phase 2 (suggest at least 80 percent on the hand-labelled set)?
4. **Display.** Should partly be shown to Du as "partly" in plain words, or hidden until the rate is measured?
5. **Stage B.** Should per-ground `bears` be the candidate for D-1393's option b, or kept entirely separate?

## 8. Not done, not verified

Nothing built. The 37.1 / 1,909 / 6,433 figures are quoted from the job briefing, not re-derived. F-6893 is inferred, not hand-scored. I have not read `scripts/lab_J5033_fl_structured_judge.py`'s prompt text in full; the shape is read from the saved output rows.

## Current State — verified 2026-12-12

- **2026-12-12** (F-7102): Phase 0 second reader done (J-6099): 18/18 with partly as false (kappa 1.0), 15/18 three-way (kappa 0.59); structured right 13 of 17 disagreements under either reader, kill line not met. Both readers are Claude.
- **2026-12-12** (F-7054): Phase 0 first reader done (J-5998, F-7054): structured right on 9 of 12 b/c disagreements (13 of 17 with the grounds rows); kill line not met; one non-blind Claude reader, second reader queued.

- **2026-12-11**: Its pair reading is the same job as sleep_as_a_mode 3.8 (one night queue, DuX1 relation records); build the record and queue once for both. Qwen3.6-35B structured run was irregular, re-run before comparing seats (J-5033)
