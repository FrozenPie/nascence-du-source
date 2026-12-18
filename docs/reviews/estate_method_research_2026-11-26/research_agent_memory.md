# Structuring knowledge for LLM agents at variable depth: practice survey (2024-2026)

Research date 2026-11-26. Read-only web research.

**How to read the verification marks.** "READ" means the page was fetched in this session and the facts below
were extracted from it (extraction was done by a small summarising model for most pages, so exact wording should
be re-checked before quoting; the three Anthropic docs pages on skills and the memory tool came back verbatim).
"ABSTRACT ONLY" means only the arXiv abstract was read. "UNVERIFIED" means the claim is from my prior knowledge
and no page was read.

Evidence grades: **measured** (experiment with numbers), **vendor claim** (stated by the maker, no published
experiment), **opinion** (design advice).

---

## 1. Practices, one by one

### 1.1 Context is a finite attention budget ("context rot")
- Source: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (READ, Sep 2025)
- What: recall accuracy falls as the window fills; a gradient, not a cliff. Every token "draws down an attention
  budget". Goal: the smallest set of high-signal tokens. "Minimal does not necessarily mean short."
- Evidence: opinion, citing the Chroma study below.

### 1.2 Chroma "Context Rot" study
- Source: https://www.trychroma.com/research/context-rot (READ; old URL research.trychroma.com redirects)
- Design: 18 models; tasks hold difficulty constant and vary only input length.
- Findings (measured):
  - Performance fell with input length on every task.
  - A needle that matches the question less literally degrades fastest as length grows.
  - One distractor (similar but wrong passage) already hurts; four hurt more.
  - LongMemEval, 306 questions: about 300-token focused prompts beat about 113,000-token full prompts for
    every model.
  - Sentence-shuffled haystacks beat coherent ones across all models (the surprise).
  - Needle position had no notable effect in their setup.
  - Model families fail differently: Claude abstains, GPT hallucinates more with distractors.
- Meaning for a planning estate: a stale near-duplicate of a current fact is a distractor, the most damaging kind
  of extra text. Relevant-but-superseded material costs more than irrelevant material.

### 1.3 Just-in-time retrieval with lightweight identifiers; hybrid pre-load
- Source: Anthropic context-engineering post (READ)
- Mechanism: keep paths, stored queries and links in context; load the content with tools at run time. Hybrid:
  a small always-loaded file (CLAUDE.md) plus glob/grep on demand. Folder hierarchy, file names and timestamps
  are themselves signals the agent uses. Named risk of the alternative: "stale indexing".
- Trade-off stated: run-time exploration is slower and an unguided agent can "waste context" on dead ends.
- Evidence: opinion / vendor practice.

### 1.4 Progressive disclosure (agent skills): metadata, body, linked files
- Sources: https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills (READ);
  https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview (READ, verbatim);
  https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices (READ, verbatim)
- Mechanism, three tiers:
  - Level 1, always loaded: `name` + `description` frontmatter, about 100 tokens per item.
  - Level 2, loaded when triggered: the body, "under 5k tokens", "under 500 lines".
  - Level 3+, loaded as needed: linked files, zero cost until read; scripts are run, only output enters context.
- Rules stated in the docs:
  - `name` max 64 characters; `description` max 1,024 characters, third person, says what it is AND when to
    use it; used to choose among "potentially 100+" items.
  - Keep references ONE level deep from the entry file. Reason given: for nested references the model may
    preview with `head -100` and get incomplete information.
  - Any reference file over 100 lines gets a table of contents at the top, so a partial read still shows scope.
  - No time-sensitive statements in the body; superseded material goes in a collapsed "Old patterns" section.
  - One term per concept throughout.
  - Descriptive file names (`form_validation_rules.md`, not `doc2.md`); organise directories by domain.
  - Split by domain so mutually exclusive content is never co-loaded.
  - If the agent repeatedly reads one linked file, promote it to the body; if it never reads one, it is
    unneeded or badly signalled.
  - Build at least three evaluations before writing extensive documentation.
- Evidence: vendor claim (numbers are budgets, not experimental results).

### 1.5 llms.txt and llms-full.txt
- Sources: https://llmstxt.org/ (READ); https://www.mintlify.com/blog/what-is-llms-txt (READ)
- llms.txt format, in order: H1 name (only required part); blockquote summary; free prose with no headings;
  H2 sections that are lists of `[name](url): one-line note`. An H2 named "Optional" marks links that can be
  skipped when a shorter context is needed. A file at a subpath covers that subtree; the most specific file wins.
  Each page also exists as plain markdown at `page.md`.
- llms-full.txt: every page concatenated into one file (Mintlify, with Anthropic). So the published pattern is
  already three depths: index, single page, everything.
- Stated test: give an agent only the index and ask it questions.
- Evidence: opinion (informal proposal, not a standard). No measurement found.

### 1.6 AGENTS.md / CLAUDE.md and nested instruction files
- Sources: https://agents.md/ (READ); https://code.claude.com/docs/en/memory (READ, grepped for numbers)
- Mechanism: root file loaded at launch; a subdirectory's file loads on demand when the agent reads a file
  there; nearest file wins. agents.md says the main OpenAI repository had 88 nested files and 60,000+ projects
  use the format.
- Claude Code numbers:
  - Target under 200 lines per always-loaded file; "longer files consume more context and reduce adherence".
  - `@import` max depth four hops, and imports do NOT reduce context cost (they load with the parent).
  - Path-scoped rules (`paths:` frontmatter) load only when a matching file is touched.
  - Auto-memory index `MEMORY.md`: only the first 200 lines or 25 KB load at session start; topic files are
    read on demand.
  - An on-demand file over a per-file limit is delivered truncated with a note to read the rest.
  - "If two instructions contradict each other, Claude may pick one arbitrarily"; a built-in audit
    (`/doctor prompt-audit`) looks for references to files or commands that do not exist and for files that
    contradict each other.
- Evidence: vendor claim.

### 1.7 Do context files help at all? (counter-evidence)
- Source: https://arxiv.org/abs/2602.11988 "Evaluating AGENTS.md" (ABSTRACT ONLY, v3 revised 29 Sep 2026)
- Finding (measured): across several coding agents and models, context files "do not generally improve task
  success rates" while raising inference cost by over 20% on average; holds for LLM-generated and
  developer-written files. They are useful for "specifying non-standard coding practices". v1 of the abstract
  claimed a reduction in success; v3 softened it. Cite the version.
- Meaning: always-loaded text should carry only what the agent cannot derive, and every always-loaded line
  should be justified by an observed failure.

### 1.8 File-based memory tool
- Source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool (READ, verbatim)
- Mechanism: a directory of files with view / create / str_replace / insert / delete / rename. The injected
  protocol: "ALWAYS VIEW YOUR MEMORY DIRECTORY BEFORE DOING ANYTHING ELSE" and "ASSUME INTERRUPTION".
  Directory listing shows sizes, 2 levels deep. File views are truncated past 16,000 characters, then ranged
  reads.
- Stated hygiene: keep content "up-to-date, coherent and organized"; rename or delete files that are no longer
  relevant; "do not create new files unless necessary"; cap file size; "periodically delete memory files that
  haven't been accessed in a long time".
- Multi-session pattern: progress log + feature checklist + init reference, read at session start, updated at
  session end; mark complete only after end-to-end verification.
- Evidence: vendor claim.

### 1.9 State files for long-running work
- Source: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents (READ)
- Mechanism: a JSON feature list (200+ items) where agents may change only the `passes` field; a progress
  file; git history. Start-of-session routine is fixed (pwd, read log and progress, read list, pick highest
  priority unfinished item, smoke test).
- Failure modes seen: declaring done too early; marking complete without testing; half-built undocumented work.
- Evidence: vendor case study (one project).

### 1.10 Compaction, tool-result clearing, structured notes
- Sources: Anthropic context-engineering post (READ);
  https://platform.claude.com/docs/en/build-with-claude/context-editing (READ)
- Compaction keeps decisions, unresolved problems and implementation details; drops redundant tool output.
  Tune for recall first, then precision. Tool-result clearing is the "safest lightest touch".
- Defaults: clearing triggers at 100,000 input tokens, keeps the 3 most recent tool results, replaces older
  ones with a placeholder; clearing invalidates the prompt cache.
- Warning: over-aggressive compaction loses subtle context whose importance appears only later.
- Evidence: vendor claim.

### 1.11 Restorable compression and the file system as context
- Sources: https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus (READ);
  https://cursor.com/blog/dynamic-context-discovery (READ)
- Manus: compression must be restorable. Drop the content, keep the path or URL. Keep the prompt prefix stable
  and the context append-only (cached input is 10x cheaper; their input:output ratio is about 100:1). A
  timestamp at the top of an always-loaded file destroys the cache. Rewrite a todo file to keep goals recent.
- Cursor: long outputs go to files instead of being truncated; history is kept as a searchable file after
  summarising; only names appear up front. Measured: 46.9% fewer total agent tokens in runs that used an MCP
  tool (A/B test).
- Evidence: Manus opinion from production; Cursor measured (vendor A/B).

### 1.12 Sub-agents as depth control
- Sources: Anthropic context-engineering post (READ);
  https://www.anthropic.com/engineering/multi-agent-research-system (READ)
- A sub-agent may spend tens of thousands of tokens and returns a 1,000-2,000 token distilled summary. Sub-agents
  can write results to files and return "lightweight references". A brief needs objective, output format,
  tool/source guidance, boundaries.
- Numbers: agents use about 4x chat tokens, multi-agent about 15x; token use explained 80% of variance on one
  eval; 90.2% gain on an internal research eval (vendor measured, internal).
- Warning: poor fit for work with shared context or many dependencies.

### 1.13 Tools that return variable depth
- Source: https://www.anthropic.com/engineering/writing-tools-for-agents (READ)
- A `response_format` enum (concise / detailed): 72 vs 206 tokens in the example. Pagination, filtering and
  truncation with defaults; a truncated reply should tell the agent how to narrow. 25,000-token cap on tool
  replies in Claude Code. Return names, not opaque ids, except that concise mode must still leave a way to fetch
  the detail.
- Evidence: vendor claim with one worked example.

### 1.14 MemGPT / Letta tiered memory
- Sources: https://arxiv.org/html/2310.08560v2 (READ); https://docs.letta.com/guides/agents/memory-blocks (READ)
- Tiers: in-context (read-only instructions; a fixed-size editable working block; a FIFO message queue whose
  first entry is a recursive summary of what was evicted) and out-of-context (recall = full history, lossless;
  archival = arbitrary text, searched). Example thresholds: warning at 70% of the window, flush at 100%,
  evicting 50%. Searches are paginated.
- Letta blocks: label, description, value, character limit (examples 4,000 and 5,000), optional read-only,
  shareable across agents. The description is "the main information used by the agent to determine how to read
  and write to that block".
- Evidence: paper measured on its own tasks; block design is vendor claim. Letta default limit and sleep-time
  consolidation: UNVERIFIED (not on the page read).

### 1.15 RAPTOR hierarchical summary tree
- Source: https://arxiv.org/html/2401.18059 (READ)
- Mechanism: 100-token leaf chunks, soft clustering (a chunk may sit in several clusters), LLM summary per
  cluster, repeat upward. Summaries average 131 tokens over children averaging 86 tokens each; compression
  ratio 0.28 (72% reduction) per level.
- Results (measured): querying all levels at once ("collapsed tree") consistently beat top-down traversal;
  2,000-token retrieval budget; 18.5% to 57% of retrieved nodes came from summary layers; about 4% of summaries
  had minor hallucinations (6 of 150), not propagated upward; +20 points absolute on QuALITY with GPT-4.

### 1.16 GraphRAG community summaries
- Source: https://arxiv.org/html/2404.16130 (READ, first 100k characters)
- Mechanism: 600-token chunks, entity graph, hierarchical Leiden communities, a pre-written summary per
  community at levels C0 (root) to C3; whole-corpus questions answered by map-reduce over summaries.
- Numbers (measured, two corpora of about 1M and 1.7M tokens): summaries per level 34 / 367 / 969 / 1,310 and
  55 / 555 / 1,797 / 2,142. Root-level answers cost 26,657 and 39,770 tokens against 1,014,611 and 1,707,694
  for summarising source text (97-98% fewer) and still beat vector retrieval on comprehensiveness (72-83% win
  rate). No single best level. Fabrication was not measured.

### 1.17 Zep / Graphiti temporal knowledge graph
- Source: https://arxiv.org/html/2501.13956 (READ)
- Three tiers: episodes (raw, "non-lossy"), entities and facts, community summaries. Facts link back to source
  episodes. Each fact edge has four timestamps: `t_valid` and `t_invalid` (when it was true in the world) and
  created / expired (when the system learned or retired it). A contradicting new fact sets the old fact's
  `t_invalid`; nothing is deleted.
- Results (vendor-run benchmarks): DMR 94.8% vs 93.4%; LongMemEval +15.2% / +18.5% accuracy and about 90% lower
  latency than full context.

### 1.18 Mem0
- Source: https://arxiv.org/html/2504.19413 (READ)
- Mechanism: extract candidate facts from a rolling summary plus the last 10 messages; for each, fetch the 10
  most similar stored memories and have the model choose ADD / UPDATE / DELETE / NOOP. The graph variant marks
  conflicting relations invalid instead of deleting.
- Results (vendor-run, LOCOMO): about 7k tokens of memory per conversation (14k graph) against 26k raw; 91%
  lower p95 latency and over 90% token saving against full context. **The full-context baseline still scored
  highest (72.90% vs 68.44%).** The paper's 600k-token figure for a competitor conflicts with its own table.

### 1.19 A-MEM
- Source: https://arxiv.org/abs/2502.12110 (ABSTRACT ONLY)
- Mechanism: each note gets a contextual description, keywords and tags; new notes are linked to related old
  ones; adding a note can trigger rewriting the descriptions of the notes it links to ("memory evolution").
  Claimed gains on six models; no figures in the abstract.

### 1.20 Generative Agents: scored retrieval and reflection
- Source: https://ar5iv.labs.arxiv.org/html/2304.03442 (READ, first 100k characters)
- Retrieval score = recency + importance + relevance, equal weights, each normalised to 0-1. Recency decays by
  0.995 per hour **since last retrieval** (half-life about 138 hours, my arithmetic). Importance is 1-10, set
  once at write time.
- Reflection: triggered when summed importance of new items passes 150 (about 2-3 times a day); take the 100
  most recent records, ask 3 questions, write 5 insights each citing the records that support it. Reflections
  can cite reflections, forming a tree.
- Ablation (measured): believability 29.89 full, 26.88 without reflection, 21.21 with no memory.

### 1.21 Forgetting curves
- Source: https://arxiv.org/abs/2305.10250 MemoryBank (ABSTRACT ONLY)
- Abstract confirms an Ebbinghaus-inspired update that forgets and reinforces by elapsed time and significance.
  The formula R = e^(-t/S) with strength raised on recall, and the daily/global summary hierarchy: UNVERIFIED.

---

## 2. Design rules I would lift directly

1. **Three tiers per document, with stated budgets.** Tier 1: one index line, about 100 tokens, always
   available. Tier 2: a body under about 5k tokens / 500 lines. Tier 3: linked detail, free until read. (1.4)
2. **The tier-1 line says what the item is AND when to open it**, third person, max about 1,024 characters,
   with the search terms an agent would use. (1.4, 1.14)
3. **Index lines follow one grammar**: `[name](path): note`, grouped under headings, with an "Optional"
   group that may be skipped. (1.5)
4. **The always-loaded index has a hard cap** (200 lines or 25 KB is one shipped value) and anything past the
   cap is treated as not existing. Enforce by a check, not by intent. (1.6)
5. **Links are one hop from the entry file.** Never index -> file -> file for required content. (1.4)
6. **Any file over 100 lines opens with a table of contents.** (1.4)
7. **Current state and history are separate.** The body states only what is true now, undated; superseded
   material moves to a marked old/history section or file. (1.4, 1.17)
8. **Supersede, do not delete and do not leave both.** Every fact that can change carries valid-from /
   valid-to, and a contradicting new entry closes the old one. Default reads filter to currently valid.
   (1.17, 1.18)
9. **Raw records stay lossless in a cold tier; every summary cites its sources.** Compression is allowed only
   when a pointer makes it restorable. (1.11, 1.14, 1.17, 1.20)
10. **Write each new record through an ADD / UPDATE / DELETE / NOOP decision against its nearest existing
    records** (10 neighbours in the source), so duplicates are merged at write time. (1.18)
11. **Summaries are built bottom-up and all levels are searchable at once**; do not force top-down
    navigation. (1.15, 1.16)
12. **Give a pre-written whole-estate overview** for "what is going on overall" questions; it answers them at
    about 2-3% of the token cost of reading sources. (1.16)
13. **Consolidation is triggered by accumulated volume/importance, not by the calendar**, and each
    consolidated insight lists its evidence. (1.20)
14. **Archive by last access, not by age**: a decay clock that resets when a record is read. (1.20, 1.8)
15. **Query tools take a detail level** (concise / detailed) and paginate; a truncated reply says how to
    narrow; concise replies keep the id needed to fetch detail. (1.13)
16. **Machine-checked state fields with a narrow write rule**: agents may flip a status field, not rewrite the
    list; "done" requires verification. (1.9)
17. **Fixed session-start routine**: read the index, then the progress file, then pick work. (1.8, 1.9)
18. **Sub-agents return 1,000-2,000 token digests plus file paths**, not raw dumps. (1.12)
19. **Keep the always-loaded prefix byte-stable** (no timestamps or counters near the top; append rather than
    rewrite) to keep cache hits. (1.11)
20. **Audit for contradictions and dead references on a schedule**; a contradiction is resolved arbitrarily
    by the reader. (1.6)
21. **Watch read patterns**: content read every time moves up a tier; content never read is removed or
    re-described. (1.4)
22. **Every always-loaded line must trace to an observed failure.** (1.1, 1.7)

## 3. Numbers in one place

| Quantity | Value | Source |
|---|---|---|
| Tier-1 metadata per item | about 100 tokens | 1.4 |
| Tier-2 body | under 5k tokens; under 500 lines | 1.4 |
| Name / description limits | 64 / 1,024 characters | 1.4 |
| Table of contents threshold | files over 100 lines | 1.4 |
| Reference depth | 1 level | 1.4 |
| Always-loaded instruction file | under 200 lines | 1.6 |
| Auto-memory index loaded | first 200 lines or 25 KB | 1.6 |
| Import depth | 4 hops (no context saving) | 1.6 |
| Memory file view truncation | 16,000 characters | 1.8 |
| Tool reply cap | 25,000 tokens | 1.13 |
| Concise vs detailed reply | 72 vs 206 tokens | 1.13 |
| Sub-agent digest | 1,000-2,000 tokens | 1.12 |
| Tool-result clearing | at 100,000 input tokens, keep 3 | 1.10 |
| MemGPT pressure / flush / evict | 70% / 100% / 50% (examples) | 1.14 |
| Letta block limits (examples) | 4,000-5,000 characters | 1.14 |
| RAPTOR leaf / summary | 100 / 131 tokens; 72% compression per level | 1.15 |
| RAPTOR retrieval budget | 2,000 tokens; 18.5-57% from summary layers | 1.15 |
| RAPTOR summary hallucination | about 4% | 1.15 |
| GraphRAG chunk / levels | 600 tokens; 4 levels | 1.16 |
| GraphRAG root-level cost | 97-98% fewer tokens than source | 1.16 |
| Generative Agents decay | 0.995 per hour since last access | 1.20 |
| Reflection trigger / shape | importance sum 150; 100 records, 3 questions, 5 insights | 1.20 |
| Mem0 window / neighbours | last 10 messages; top 10 similar | 1.18 |
| Focused vs full prompt | about 300 vs about 113,000 tokens, focused wins on all 18 models | 1.2 |
| Context-file cost | +20% inference cost, no general success gain | 1.7 |
| Dynamic tool-description loading | 46.9% fewer tokens | 1.11 |
| Cached vs uncached input | 10x price difference | 1.11 |

## 4. What the sources warn against

- Treating a bigger window as the fix. (1.1)
- Leaving superseded near-duplicates readable beside the current fact; distractors hurt more than noise. (1.2)
- Assuming coherent, well-ordered long context is safe; structure did not protect against length. (1.2)
- Nested reference chains; partial reads of deep files. (1.4)
- Time-sensitive statements in bodies. (1.4)
- Imports as a size fix; they do not reduce load. (1.6)
- Contradicting instruction files. (1.6)
- Auto-generated or bloated always-loaded context files: cost up, success not up. (1.7)
- Over-aggressive compaction and irreversible compression. (1.10, 1.11)
- Unbounded memory files; creating new files instead of updating. (1.8)
- Marking work complete without verification; editing the checklist itself. (1.9)
- Timestamps or changing content at the top of a stable prefix. (1.11)
- Opaque ids in what the agent reads. (1.13)
- Trusting vendor memory benchmarks: in Mem0's own paper the full-context baseline scored highest on accuracy,
  and the vendors dispute each other's numbers. Memory layers buy cost and latency, not accuracy. (1.18)
- Summaries without source links: about 4% carried errors even in a careful system. (1.15)
- Pre-built indexes going stale; prefer deriving listings from the files at read time. (1.3)
- Multi-agent fan-out for tightly coupled work; 15x token cost. (1.12)

## 5. Tension to resolve in the design

The sources' answer to "summaries lose nuance" is not "avoid summaries". It is: summaries are navigation aids
that point at the whole source, the source stays lossless, and the reader decides whether to descend. A tiered
estate is consistent with a "never cut text that a model reads" rule only if each lower-detail tier is a
separately authored record with a pointer, not a truncation of the full one.

## 6. Not verified

- MemoryBank formula and summary hierarchy (abstract only).
- A-MEM figures (abstract only).
- "Evaluating AGENTS.md" per-agent numbers and method (abstract only; versions differ).
- Letta default block size, archival/recall docs, sleep-time consolidation agents (not read).
- "Lost in the middle" position effects (not read; Chroma found no notable position effect in its setup).
- The final part of the GraphRAG, Generative Agents and context-editing pages (beyond 100k characters).
