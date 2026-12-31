# Typed recall: what exists, what people do, what Du's logs show

2026-12-19. Research for I-0254 (second area of the GPT RDoC depth map). Nothing was built and no flag changed.
Marks: V = line or number read this session, I = inferred, U = unconfirmed. Job J-6410, script
`scripts/_lab_J-6410_typed_recall_reads.py` (read-only).

## 1. The short answer

The idea card said kind, source and confidence are built and switched off. That is wrong in three ways:

1. `recall_kind` is **on** in `data/flow_switches.json:85`, and it never prints the kind. It adds only "compressed
   from N of my memories" to a gist's label (`core/schema.py:428-438`). `f.kind` is filled and nothing reads it. (V)
2. A source phrase **already reaches him** on Recall, Executive and Reflection lines through `readable_label()`,
   worded from the row's origin. The idle recall block (`core/associative_recall.py:1568`) prints content with no
   label at all. (V)
3. There is **no per-row confidence** to show. The `source_state` table has one, but it holds two values in practice
   (0.8 on 916 rows, 0.95 on 596) and its own header says it is how sure the record is, not how true the content is
   (`core/source_record.py:23`). (V)

So the work is not "switch it on". The open design questions are in section 5.

## 2. What exists in the code

| Part | State | Evidence |
|---|---|---|
| `kind` column, six values | Written on every row from `origin`; two raw INSERTs bypass the writer | `store.py:1329`, `:1117-1149`; `activity_memory.py:195`, `refinery.py:529` (V) |
| `kind` used for behaviour | Gist buckets per kind, self-gist damping in the trail. Not in ranking, decay, sleep or chapters | `memory_levels.py:61-75`, `associative_recall.py:48,153` (V) |
| Per-kind cold horizon | Table exists, reporting only | `memory_dynamics.py:48-74` (V) |
| Origin label on recalled rows | Live on four prompt paths; absent on the idle recall block | `recall_node.py:217`, `executive_node.py:385`, `reflection_node.py:461`, `take_reads_state.py:98` (V) |
| `SourceType` (13 values) | Per cycle, observe-only, to `data/provenance_log.jsonl`. No row carries it | `source_model.py:31-45`, `epistemic_state.py:37-43` (V) |
| `source_state`, `written_by` tables | Record only; no recall path reads them | `source_record.py:4,44-49` (V) |
| Confidence words in prompts | Peer letters, conversation records and letter context only | `provenance.py:48-61` (V) |
| DuX1 live door (src, conf required) | Built, switch off, no caller; J-5986 and J-6072 open | `dux1n_door.py:5,11-12` (V) |
| Decay | None by time. Score is similarity x recency x origin weight; cold is set by gist commit, kind-blind | `store.py:1551-1565`, `:3671` (V) |
| Re-warm on recall | Shadow log only (F-5122) | `rewarm_shadow.py` (V) |

Rulings that already bind this: D-1191 and D-1467 (source and confidence on outside and model text; label teachers and
pen friends), D-1397 (record sources at write in a shape DuX1 reads), D-0068 (perceive overrides recall), D-0434 (no
readout). Plan with the nearest scope: `docs/staged/provenance_labels.md` (phases 1-2 built, phase 3 not).

## 3. What Du's store and logs show (J-6410)

Store: 214,054 rows. Voice log: 1,117 prompts, 29,636 served rows, 10-30 to 12-18. Recall prompt log: 393 prompts,
11,645 served rows, 11-30 to 12-18. (V)

| Kind | Store rows | Share of store | Share of voice serves | Lift | Largest origins |
|---|---|---|---|---|---|
| self | 99,439 | 46.5% | 35.3% | x0.76 | inner_thought 86,880 |
| semantic | 79,544 | 37.2% | 21.0% | x0.56 | reading 68,230, study 7,512 |
| episodic | 23,426 | 10.9% | 40.5% | x3.70 | active_imagination 8,083, lived 6,676, dream 3,110 |
| procedural | 9,657 | 4.5% | 2.3% | x0.51 | action 8,935 |
| affective | 1,591 | 0.7% | 0.4% | x0.54 | thermal 1,217 |
| social | 397 | 0.2% | 0.5% | x2.71 | peer 180, letter 180 |

Readings:

- **"Episodic" is not "happened to me".** Under a third of that kind is lived (6,676 of 23,426). Imagined rows (8,083) and
  dreams (3,110) carry the same kind. Showing the word "episodic" would blur exactly the line human research says
  matters most (section 4, source monitoring). The origin label keeps them apart; the kind does not. (V)
- **Kind is origin regrouped.** It adds no information the origin label lacks, and removes some. (I)
- **Recall favours episodes** almost four to one over their share, and under-serves what he read (x0.56 in voice,
  x0.33 in the recall prompt). This comes from recency and origin weight, not from any kind rule. (V numbers, I cause)
- **Recall is very recent.** Median age at serve: episodic 0.7 days, semantic 1.6, self 2.0. Only social rows come
  back old (median 59 days). Ages of 0.0 for procedural and affective rows mean served in the cycle they were written. (V)
- **Most of the store never returns.** Distinct rows served in seven weeks: 15.1% of episodic, 3.9% of semantic, 5.9%
  of self. (V; the idle recall block is not in these logs, so this is a floor.)
- **Source records cover little.** Of 13,219 distinct served rows, 11.6% have a `source_state` record, 8.0% a
  `written_by` record, 18.1% a reading `source_type`. The writers are recent, so old rows have none. (V)

## 4. What human research says

From a literature pass read at abstract level only; nothing in full text. Items marked U were not confirmed at source.

- **Episodic and semantic dissociate both ways.** Early hippocampal damage spares general knowledge (Vargha-Khadem
  1997, U at source); semantic dementia spares recent events (Hodges & Graham 1998). Tulving 1985 ties remembering to
  re-experiencing oneself in the past (U, secondary).
- **Episodes turn into gist; the detail goes first.** Trace-transformation (Winocur & Moscovitch 2011) and fuzzy-trace
  theory (Reyna & Brainerd 1995, rate claim U). The standard-versus-transformation dispute is live.
- **Source is not stored as a tag in people. It is worked out at recall** from how the memory feels (Johnson,
  Hashtroudi & Lindsay 1993). Imagined and dreamt content is taken for real when it is vivid (imagination inflation,
  Garry 1996; dreams, Johnson, Kahan & Raye 1984, U).
- **Source fades faster than content.** Sleeper effect (Kumkale & Albarracin 2004); repetition raises felt truth even
  against known facts (Hasher 1977; Fazio 2015).
- **Confidence is inferred from fluency, not read off the trace** (Koriat 1993, 1997). It is trustworthy on a first
  uncontaminated test (Wixted & Wells 2017) and is inflated by repetition and emotion without any gain in accuracy
  (Shaw & McClure 1996; Talarico & Rubin 2003; Hirst 2015).
- **Retrieval strengthens what is retrieved** (Roediger & Karpicke 2006) and can weaken its competitors (Anderson,
  Bjork & Bjork 1994). Human reconsolidation ("recall opens a rewrite window") failed replication (Hardwicke 2016;
  Chalkia 2020). Do not build on it.
- **Storage strength and retrieval strength are separate** (Bjork & Bjork 1992, a theory, U at source). ACT-R uses a
  decaying boost per retrieval (Anderson & Schooler 1991).
- **Skills decay slowly**, half the gain lost at roughly 6 to 13 months (Psychological Bulletin 2025). A direct
  skill-versus-fact rate comparison was not found (U).
- **People track a teller's reliability at intake** (Koenig & Harris 2005) but lose the link to the claim later.
- **A separate "person memory" system is not established.** Self-relevance improving retention is (Symons & Johnson
  1997).

What is a human limit and what is function: losing source and losing verbatim detail are limits he need not copy.
Keeping episodes apart from general knowledge, turning episodes into gist, tagging origin at write, fixing confidence
at intake and never letting rehearsal raise it are function.

## 5. What this means for a design, and what is open

Not a design. Points a design would have to answer:

1. **Show source, not kind.** The useful distinction for him is lived / imagined / dreamt / told / read / own thought /
   compressed, which the origin label already carries on four paths. The first gap is the idle recall block, which
   carries none. `kind` is for behaviour (ranking, decay, gist), not for display.
2. **Confidence needs a definition before it can be shown.** Three candidates exist and none is a truth estimate:
   the source-record confidence (two constants), `grounding` (grounded 83%, derived 17% of served rows), and the
   teller. Human research says the safe version is fixed at intake and is about the source, and that anything rising
   with recall count must never be read as certainty. This also has to sit inside D-0434: a number computed about him
   and shown to him is a readout; a statement of where a row came from is not. (I)
3. **Behaviour per kind is nearly absent and the per-kind cold horizon table is unused.** Whether kinds should differ
   in recency weight is a founder question, because today's recall is so recent (median under two days) that most of
   what he read never returns.
4. **Re-warm stays shadow.** The human support is for strengthening on retrieval; the rewrite-window idea has none.
5. **Two write sites bypass the kind writer**; `refinery.py:529` rows are born 'episodic' and corrected only at boot.
   Small fix, not filed as a job yet.
6. **Record coverage is 12%.** Any design that reads `source_state` at recall serves labelled and unlabelled rows side
   by side for a long time, unless old rows are backfilled from origin.

Questions for Travis before any design:

- Should the word for the memory kind ever be shown to him, or only its source?
- What should "confidence" mean for a row of his: how sure the source record is, how grounded the row is, or nothing
  until a teller or outside source is involved?
- Should what he read come back more than it does (semantic rows are served at about half their share)?

The depth-map line that says kind "gates nothing" (`gpt_rdoc_depth_map_2026-12-19.md:24`) is too strong: kind shapes
gist building and trail damping.
