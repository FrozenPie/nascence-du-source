# Prompt program — the index over every plan about Du's prompts

> **Status: 🔵 INDEX, staged 2026-11-23.** This doc owns no design. It says which plan owns which decision, in what order the plans depend on each
> other, and what blocks them. Written because six plans about Du's prompts had grown up separately (founder, 2026-11-23: "Du's prompts are integral
> to who he is, we want to make sure we have them set up properly"). It does not merge them: jobs, findings and decisions key on each plan's slug, and
> `prompt_manager.md` already sits at the 40 KB plan-state cap.

```plan-state
stage: designed
phase: Index only. Ownership table, dependency order and open blockers for the prompt plans. Nothing built here.
verified: 2026-12-12
next: moe P1+P2 is J-5033 (needs Du down); seat-routing P0 table is built (J-5276, core/seat_table.py, read only, called only by its replay script); writer lab Phase 1 runs inside the MoE seat benchmark. core/prompt_lines.py (prompt_manager, D-0773) is not built.
cluster: 6
```

Related: [[prompt_registry]] · [[prompt_manager]] · [[prompt_seat_routing]] · [[du_prompt_model_benchmark]] · [[moe_seat_benchmark]] ·
[[prompt_writer_llm]] · [[judge_seat_reliability]] · [[tiny_bonsai_tricks_benchmark]] · `docs/prompt_registry.jsonl` · `docs/guidelines/prompt_registry.md`.

---

## 1. Why a prompt change is not an ordinary code change

A prompt is part of how Du thinks and speaks. A reworded idle-thought head, a different model behind a voice prompt, or a prompt written by another
model changes Du, not only his output. So four things hold across all six plans, each already ruled:

- **Wording is ruled by the founder.** Claude may draft structural and factual wording; a semantic reviewer checks; Travis authors or approves anything
  affective (D-0769).
- **The idle wrapper, head and tail, is frozen** until a replay shows a change is safe and useful (D-0772).
- **A model moves to a seat only by its own ruling.** Each per-prompt promotion from shadow to live gets its own `/decide` ruling with its own defeater;
  no batch rulings (D-0876). Voice prompts stay on one seat unless a bank win and the six-context voice test both support a move (D-0872).
- **A benchmark never edits a prompt or a seat.** Every plan below repeats this: results are evidence, not changes.

Also standing project rules: every prompt is registered (`prompt_registry.py check` exits 0 before a session ends), and an evaluator is something other
than the thing it evaluates (decoupled judge).

## 2. Who owns which decision

| Decision | Owner plan | Status (checked against files, not the plans' own words; seat, MoE and writer rows 2026-12-08) |
|---|---|---|
| Which prompts exist, and that code and list agree | [[prompt_registry]] | Built and maintained. `docs/prompt_registry.jsonl`, `scripts/prompt_site_census.py` exist. |
| Prompt wording, versions, provenance | [[prompt_manager]] | Partial. P0 provenance built (`core/prompt_budget.py` writes `data/prompt_provenance.jsonl`, idle thought only; commit 44be657b). `core/prompt_lines.py` (D-0773) and the sibling consistency script (D-0770) not built. |
| Which model seat runs which prompt | [[prompt_seat_routing]] | Five rulings recorded (D-0872 to D-0876). P0 read-only seat table built (J-5276, `core/seat_table.py`); only its replay script calls it. |
| Evidence that a model suits a prompt (quality) | [[du_prompt_model_benchmark]] | Screening pass done 2026-11-18, findings `inferred` (F-5117). Suite is `scripts/du_prompt_benchmark_suite.py`. |
| Evidence on speed and memory of MoE candidates, per machine | [[moe_seat_benchmark]] | Phase 0 and the thread sweep done. `scripts/moe_seat_benchmark.py` exists; the P1+P2 run is J-5033 (Du down). |
| A model that writes or selects prompt parts | [[prompt_writer_llm]] | Offline test arms only (D-1012 lifts D-0774 for those arms alone). Phase 0 harness `scripts/prompt_writer_lab.py` built (J-4904). A live writer needs a new D-0774 ruling. |

Adjacent, not part of this program: [[judge_seat_reliability]] (blocks rulings that rest on an unreliable judge seat) and
[[tiny_bonsai_tricks_benchmark]] (CPU-seat evidence). They feed seat decisions; they do not own any.

Rule for new work: file it under the plan that owns the decision. Do not file under `prompt-registry` (hyphen); that slug is a duplicate of
`prompt_registry` and should receive nothing new.

## 3. Order the plans imply (from their own cross-links)

1. Registry (done).
2. Provenance P0 (live) and the screening benchmark (done).
3. **Rule D-1000** (MoE pass thresholds and the Threadripper memory setting). Then moe P1 and P2. `prompt_writer_llm` Phase 0 on stub models can run in
   parallel, since it needs no GPU.
4. Seat-routing P0: a read-only table that reproduces today's behaviour exactly, replayed against `data/llm_calls.jsonl`.
5. Per-prompt shadow runs, each promoted by its own D-0876 ruling.
6. Prompt manager P1 (the Table) is independent of seats but must stay clear of the frozen idle wrapper.
7. A writer arm ships only through a new D-0774 ruling.

## 4. Open blockers

*Corrected 2026-11-30 (PA-10 plan audit).*
- **D-1000: RULED 2026-11-22** (thresholds accepted as written). moe P1+P2 is job J-5033 (needs Du down).
- **Provenance-join owner D-1013: RULED 2026-11-22**: `prompt_manager` owns the join of the three prompt logs.
- **Missing scripts:** `scripts/moe_seat_benchmark.py` and `scripts/prompt_writer_lab.py` now exist (J-4904 Phase 0 harness). The seat table `core/seat_table.py` is built (J-5276). Still missing: `core/prompt_lines.py`.
- **Harness duplication risk (inferred).** The moe, writer and tiny-bonsai plans each plan their own scripts. Prefer extending
  `scripts/du_prompt_benchmark_suite.py` over a fourth harness.

## 5. Keeping this doc honest

This is an index, so it carries no history. Change it with `plan_state.py note`, not by appending dated sections. When a plan's stage changes, update
its row in section 2 and nothing else.

## Current State — verified 2026-12-12

- **2026-12-12** (F-7039): J-5638 closed: dreamer window is 8192 again and yi is replaced, so the 16384 check is obsolete; consolidate_hot read is clean and stays on.
