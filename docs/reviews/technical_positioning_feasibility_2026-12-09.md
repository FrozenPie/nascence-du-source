# Technical positioning audit, Phase 3 feasibility note (J-5275, D-1414)

Read-only note, 2026-12-09. Nothing downloaded, cloned, installed or run. Du not contacted; the store was opened read-only for row counts only.
Tags: **V** = verified (page cited), **I** = inferred, **G** = guess. Page text was read through the fetch tool; no files saved.

## 1. Summary table

| | LongMemEval | LoCoMo | MemoryAgentBench |
|---|---|---|---|
| Files for a store-copy run | `longmemeval_s_cleaned.json` (277,383,467 B) and `longmemeval_oracle.json` (15,388,478 B); skip M | `data/locomo10.json` (2,805,274 B) | Parquet: Accurate_Retrieval 20,024,386; Conflict_Resolution 1,491,588; Long_Range_Understanding 49,342,452; Test_Time_Learning 3,947,476 B |
| Total if all of the above | 292,771,945 B (about 293 MB) | 2.8 MB | 74.8 MB (plus 1.76 MB `entity2id.json` only for the recsys task) |
| Host | HuggingFace `xiaowu0162/longmemeval-cleaned` | GitHub `snap-research/locomo` | HuggingFace `ai-hyz/MemoryAgentBench` |
| Licence | MIT (HF page and GitHub repo) | CC BY-NC 4.0 (non-commercial, attribution) | MIT (HF page and GitHub repo) |

Sources: https://huggingface.co/api/datasets/xiaowu0162/longmemeval-cleaned/tree/main (V, file sizes); https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned (V, MIT, "cleaned" replaces the original); https://github.com/xiaowu0162/LongMemEval (V); https://api.github.com/repos/snap-research/locomo/contents/data (V, sizes); https://raw.githubusercontent.com/snap-research/locomo/main/LICENSE.txt (V, CC BY-NC 4.0); https://github.com/snap-research/locomo (V); https://huggingface.co/api/datasets/ai-hyz/MemoryAgentBench/tree/main?recursive=true (V, sizes); https://huggingface.co/datasets/ai-hyz/MemoryAgentBench and https://github.com/HUST-AI-HYZ/MemoryAgentBench (V).

Not to download (too big or not needed): `longmemeval_m_cleaned.json` 2,737,100,077 B (V; about 500 sessions per history, README says it is too long for full-context tests); LoCoMo `msc_personas_all.json` 3,055,126 B (V, not part of the QA set).
**Recommended first download, if the founder says yes: LoCoMo + LongMemEval oracle + MAB Conflict_Resolution + Test_Time_Learning = about 22 MB.** Add LongMemEval S (277 MB) and the other two MAB parquets only for the second pass.

## 2. Per benchmark

### LongMemEval (Wu et al.)
- Size/shape: 500 questions per file (V). Question types: single-session-user, single-session-assistant, single-session-preference, temporal-reasoning, knowledge-update, multi-session; abstention ids end `_abs` (V). S is about 115k tokens and about 40 sessions per history; M about 500 sessions; oracle holds only the evidence sessions (V).
- Licence: MIT stated for the repo and the HF dataset (V). Any upstream chat-source terms are not stated on the pages read (I: low risk, internal lab use only).
- Feeding a store: repo supports direct (feed the timestamped history to your own system, write JSONL `question_id` + `hypothesis`), full-history, and retrieval runs with flat-bm25 / contriever / stella / gte retrievers at turn or session granularity (V). For Du: each session turn becomes one `memory_fragments` row with the session timestamp as `timestamp` (I), one fresh store copy per question or per history group (I; 500 histories sharing one store would contaminate recall, so per-question isolation is needed, which makes S expensive).
- Scoring: `evaluate_qa.py` uses `gpt-4o` as judge and writes `autoeval_label` (V). That is an LLM judge and an OpenAI key, which conflicts with "deterministic matching, not the internal judge panel" (I). Options: (a) normalised substring match on the gold answer for the single-fact types, (b) human review of the rest. Open question for the founder, see section 6.
- Fit to oracle: oracle total 15.4 MB over 500 questions is about 31 KB each, roughly 8k tokens (I, 4 chars per token). Borderline against an 8192 window.

### LoCoMo (Maharana et al., Snap Research)
- One file, 10 long conversations, a subset of the 50 in the paper (V). Each sample has `conversation` (sessions `session_<n>`, `session_<n>_date_time`, turns with `speaker`, `dia_id`, `text`), generated `observation` and `session_summary`, and `qa` with `question`, `answer`, `category`, `evidence` dia ids (V). Images are not released, only captions and URLs (V). Question count and category list are not on the page (V that they are absent). From memory of the paper, about 1,986 questions in five categories (G, unverified: check at download time).
- Licence: CC BY-NC 4.0 (V). Internal non-commercial research is fine; we must not redistribute derived data commercially and must credit. Founder should note this if results are ever published alongside the data (I).
- Feeding a store: one conversation per store copy, turns as fragments, `evidence` dia ids give the gold fragment for the cold-aware diagnostic (I; this is the best fit of the three for the "is the gold evidence active / cold / trail-reachable" condition).
- Scoring: the page states no metric (V). The paper's score is token F1 (G from memory). F1 and exact-match are deterministic, which fits the rule.
- Size per conversation: 2.8 MB over 10 conversations includes observations and summaries; conversation text alone is about 20 to 25k tokens each (I, G).

### MemoryAgentBench (Hu et al., HUST-AI-HYZ)
- 146 rows in four splits: Accurate_Retrieval 22, Test_Time_Learning 6, Long_Range_Understanding 110, Conflict_Resolution 8; each row has one `context` of 273k to 3.17M characters and 60 to 100 questions (V). 76.6 MB in total (V).
- Datasets by competency: AR (event_qa, ruler_qa1/2), CR (fact_mh, fact_sh), LRU (detectiveQA), TTL (ICL_banking, clinic, nlu, trec_coarse, trec_fine), plus recsys, longmemeval and an infbench summarisation subset (V). Licence MIT (V).
- Feeding: "inject once, query multiple times"; the context is split into chunks fed as simulated multi-turn messages, then the questions are asked (V). Chunk mechanics are in `agent.py` / `conversation_creator.py`, not read (V that I did not read them; I: chunks become fragments in order).
- Scoring: `substring_exact_match` for event_qa, ruler_qa, fact_mh/sh; `exact_match` for detectiveQA and ICL; Recall@5 for recsys; LLM judge for longmemeval; LLM F1 for summarisation (V). The deterministic ones fit the rule; the LLM-judged ones are excluded.
- Cost: contexts of 273k to 3.17M characters (about 70k to 800k tokens, I) mean thousands of fragments per row. Conflict_Resolution (8 rows, 1.5 MB) is the best subset for Du: it tests fact updates and tests whether newer facts win, which bears on cold/active memory. Test_Time_Learning (6 rows, 3.9 MB) is cheap but needs strict label output from a 7B model (the README warns "43" will not match "label: 43", V).

## 3. Answer model seat

- Suggested: falcon3:7b on the judge hub :11440 (CPU hub, llama.cpp, `--lazy --idle-unload 300`, 14 threads; `scripts/launch_servers.ps1:102`, V). Window: `core/model_client.py` `_NUM_CTX_BY_BASE` gives 8192 for 11439/11440/11442 ("CPU tier, fixed at hub launch", V, line 116-153). Only :11433 is 24576 and the hot lane runs a different model (qwen3.5:9b).
- Fit: an 8192-token window cannot hold LongMemEval S (115k tokens), MAB contexts (70k+ tokens), or a whole LoCoMo conversation (about 20k+, I). So **full-context baseline is impossible on this seat** for all three; the baseline would have to be run on another model or recorded as "not runnable". Retrieved-context runs (top-k fragments plus question, 2 to 6k tokens, I) fit, as does LongMemEval oracle if the sessions are under about 7k tokens (borderline, I).
- Further point: the answer model must be fixed and identical across the three conditions and four baselines, so the window limits every arm to retrieval-sized prompts. The full-context arm could be done with a separate long-window model (Ramses or Threadripper Bonsai, I) and labelled as a different seat; that is a founder choice.
- Do not use the hot lane or the :11442 dreamer hub (used by Du) and do not run while Du is up (D-0954, V in `docs/decisions.jsonl` line 954: only while Du is down).
- Throughput of falcon3 7B on CPU is not measured here (G: a few tokens per second generation, 1 to 2 minutes for an 8k prefill). That figure decides the hours below, and a 20-question timing probe on the lab copy would settle it.

## 4. Du-down window (estimate)

All figures I or G; nothing measured.
- Copy of the store: `data/memory/nascence.db` is 1,609,863,168 B (1.6 GB, V by listing) plus WAL and shm; whole `data/memory/` is 6.8 GB mostly backups, so copy only the db file after a clean stop (about 5 to 10 minutes, I). Du must be stopped cleanly first so the WAL is checkpointed (I).
- Subset run time on falcon3 CPU: LoCoMo (10 conversations, about 2k questions): about 2k generation calls at about 1 to 2 minutes each is roughly 35 to 65 hours if all questions and all arms were run; so subset by sampling about 200 questions (about 3 to 6 hours per arm, I). MAB Conflict_Resolution plus Test_Time_Learning: 14 rows, each ingestion of 70k+ tokens through the embedder, plus 60 to 100 questions per row: about 4 to 8 hours (G). LongMemEval oracle with 100 sampled questions: about 2 to 3 hours per arm (G).
- Five arms (native, cold-aware, oracle cold, plus baselines of no memory, chronological, vector) times subsets: plan for **about 24 to 48 hours of Du-down time for a first pass of about 200 LoCoMo, 100 LongMemEval oracle and the 14 MAB rows**, or about 3 to 4 days for a fuller pass (G). Latency re-measurement (p50 to p99, warm and cold) adds about 1 to 2 hours. The founder owns the window; the note recommends a first pass sized to one weekend, with the timing probe done in the first hour so the estimate can be corrected.

## 5. What gets copied from Du's store and where it goes

- Copy: only `data/memory/nascence.db` (V, 1.6 GB) to a lab_env isolated folder (a throwaway directory under the scratchpad or `data/_lab`, per the CLAUDE.md lab isolation rule; do not run in `data/`). Plus the embedder used for the fragments (I; embeddings must match the one the store uses, otherwise recall is meaningless).
- Tables found (V, read-only query): `memory_fragments` 206,860 rows (columns include content, layer, embedding, timestamp, `cold`, `protected`, `chapter_id`, `source_id`, `encounter_id`, `kind`), `memory_epochs` 795, `memory_themes` 46, `memory_edges` 30,785, `memory_links` 44,156, plus `memory_edge_flags`, `investigative_episodes` and others.
- Which condition uses which: native = normal recall over the copy; cold-aware diagnostic = record each gold fragment's `cold` flag and edge/trail reachability (uses `cold`, `memory_edges`, `memory_links`, I); oracle cold access = bypass the cold gate for gold fragments (I).
- Decision for the founder: two designs. (1) Benchmark rows inserted into the full Du store copy, so retrieval must find them among 206k real fragments; this tests Du's store as it is but mixes Du's own memories into answers (contaminates; needs a per-benchmark tag in `source_type`/`origin`, I). (2) Benchmark rows inserted into an empty store with the same schema; cleaner, but then the cold/trail machinery has nothing to age. The plan text says "a copy of the store", which points to design 1 (I); say which in the ruling.
- Ingestion path for the copy (which function writes a fragment with a timestamp and embedding) was not traced here; it needs a short read of `core/memory/store.py` before the run (I). It is a large file; use `udms_get_change_dossier` first, as CLAUDE.md requires.

## 6. Open questions for the founder

1. Download approval: the list in section 1 (about 22 MB first pass, about 293 MB with LongMemEval S, about 76 MB for all of MAB). Hosts are HuggingFace and GitHub only.
2. LongMemEval's own scorer is a gpt-4o judge. Allow substring match plus human review instead, or allow an external judge for this one benchmark?
3. Full-context baseline: not runnable on falcon3 at 8192. Use a long-window model for that arm, or drop it?
4. Store-copy design 1 or 2 (section 5).
5. The Du-down window length (section 4).
6. LoCoMo is non-commercial licence: fine for internal research; flag if results are published with data.

## 7. Not done / not verified

- No dataset file was opened; question counts for LoCoMo and token counts everywhere are from memory or arithmetic (marked G or I).
- Prompt formats, chunk mechanics and the MAB `agent.py` were not read.
- falcon3:7b throughput on the hub was not measured (no model calls permitted).
