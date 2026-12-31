# Arrival hook: new material is matched against Du's own open questions and claims (staged 2026-12-09)

**Status:** NIGHT STAGE BUILT, record only, default off (founder, 12-09 chat: "Yes, build the shadow arrival hook", then "Yes, night stage").

```plan-state
stage: shadow
phase: night stage built (J-5865): waking records, night matches all hypotheses; record only, nothing Du reads changes
verified: 2026-12-31
evidence_read: 2026-12-26
next: J-6772 step 1 built (F-8131). Next: run the pair reader over the 36 non-self pairs in docs/lab/J-6772_data/pairs.json (needs :11433), blind hand read of the bearing ones; the fixed line stays >=15 would-show yes.
cluster: 7
```

## 1. The idea
Du holds many open questions and claims (hypotheses). A question is a standing hypothesis, not something to settle in
hours, and nothing should fade. When NEW material arrives in him, it is matched against every open hypothesis so his own
earlier question can later surface beside the new material, even months on.

What exists today: `data/frontier.json` holds questions and claims by status (open, faded, parked, set_down,
provisional, resolved, merged); study-note claims board it as source `claim` (`core/study_note.py`); the Follow Line
(`core/follow_line.py`) rides open entries. Faded rows are archived to `data/frontier_archive.json`. Searched for an
earlier build (code and the job, decision and finding ledgers): none; "arrival" hits are the cat's and the world's.

## 2. Slice 1 (built, then reshaped the same day into a night stage, J-5865)
Slice 1 matched each sitting while he was awake. The replay (J-5862, F-6845) showed 385 matches per arrival, 99% of them
faded entries, 620 ms per arrival and a 189 s cold embed of 28,073 hypotheses. The founder read 30 samples: match quality is
fine (birds matched through his own knowledge though the passage names none); the problem was volume and cost. Founder
12-09: "Yes, night stage". The heavy lifting now happens while he sleeps.
- WAKING, `core/arrival_hook.py` `on_reading_sitting` (one line in `core/reading.py` `read_next_sitting`): records one cheap
  line per arrival in `data/arrivals_pending.jsonl` (arrival/encounter id, source kind, book id, title, offset, character
  count, and `text_ref`, a pointer to the whole text in the memory store by encounter_id; nothing copied or cut). No embedding
  awake. The old matching functions (`match_arrival`, `_refresh`, whole-part embedding) stay in the module for the night stage.
- NIGHT, `core/night_arrivals.py` `run`, called by one line in `nodes/inner_monologue_node.py` `_enter_sleep`, after replay and
  the tag-capture shadow, before chapter, journal and the dream (so a later step can feed the dream). Zero LLM, never raises.
  A nap does nothing (arrivals wait for the night). It: reads up to 150 pending arrivals (oldest first, byte offset in
  `data/night_arrivals_state.json`); fetches whole texts read-only; embeds every not-resolved hypothesis into a persisted cache
  (`data/hypothesis_vectors.npy` + `_index.json`, refreshed by entry id and text hash, not in git), non-faded always, faded
  3000 new per night so the cold embed is spread over nine nights; compares each arrival to ALL cached hypotheses in one matrix
  product (cosine floor 0.50). v1 kept a queue file (5.7 MB for one night, 12,531 waiting vs 10 leaving); replaced by v2 below.
- V2 (J-5866, founder 12-09: "everything should eventually get processed; surfacing to Du is rationed by what he can take in"):
  RECORDING is separate from SURFACING. RECORD: every pair at or above 0.50 becomes a link in `data/arrival_links.jsonl` (append
  only, not in git; one row per arrival per night: night number, date, arrival id, then "hyp_id:sim4" tokens; no texts, about 16
  bytes a link). A hypothesis can hold many links, each stamped with arrival and night: raw material for hypothesis boxes.
  LATE EMBEDDING: arrival vectors of the last 7 nights are kept (`data/arrivals_recent.npy` + `_index.json`, ids and vectors, 184 KB
  for 120 arrivals); a hypothesis embedded tonight for the first time is also compared to them, so a faded entry embedded on night
  5 meets night 2's arrivals. Limit left: an arrival older than 7 nights is not met by a hypothesis embedded after that (cold
  replay: 38,869 links recorded of 46,185 possible, the 7,316 missing are the nights-9 and 10 embeddings vs night-1 arrivals).
  SURFACE: no queue file. Candidates are the links of the last 7 nights, best link per still-open hypothesis, score = similarity +
  0.02 per night since the link; top 10 selected (faded ones recorded as WOULD be reset); a selected hypothesis rests 7 nights
  (`rested` in `data/night_arrivals_state.json`), one hypothesis at most once a night. Unselected links stay recorded and age out of
  competition after 7 nights; nothing backs up. One small row per night to `data/night_arrivals_shadow.jsonl` and one
  `night.stage("night_arrivals")`.
- Constants fixed in code before data: floor 0.50, N_MORNING 10, ARRIVALS_PER_NIGHT 150, FADED_EMBED_SLICE 3000, AGING 0.02 (v1);
  REST_NIGHTS 7, COMPETE_NIGHTS 7, PENDING_KEEP_NIGHTS 7 (v2, fixed before the replay, not tuned after). VERSION 2.
- Replay v2 (`docs/lab/J-5866_night_arrivals_v2_replay.py`, copies, cpu embedder, 10 nights, 120 real sittings): warm, all 120 on
  night 1: 46,185 links, 748 KB links file (v1: 5.7 MB), 40 s that night then 0.7 s a night, 10 selected nights 1-7, none after
  (all 70 links aged out), 70 distinct hypotheses (69 faded, 1 provisional). Cold: 167 s total over 10 nights, 10 selected every
  night, 100 distinct (94 faded, 5 provisional, 1 set_down). Steady 12 arrivals a night: 4.4-5.0 s a night, 46,185 links in total,
  748 KB, 100 distinct selected (99 faded, 1 provisional). Selected are faded because 99% of hypotheses are faded.
- Switch `NASCENCE_NIGHT_ARRIVALS_SHADOW` (default off, read per call) gates both the waking record and the night stage. The old
  `NASCENCE_ARRIVAL_HOOK_SHADOW` and its worker thread are gone (it was never in the launcher). Nothing Du reads changes.
- Known limits: faded entries dominate the selection (they are 99% of the hypotheses; no open-first rule was added, none was ruled);
  the 7-night window above; hand-read of v2 pairs pending (`docs/lab/J-5866_night_arrivals_v2_handread.md`, uncommitted).

## 3. Later (not built, not ruled)
- READ THE PAIRS (designed 2026-12-11, I-0236): the night-mind reads candidate pairs and records how they bear, as DuX1
  records. Design and phases live in [[sleep_as_a_mode]] section 3.8; this stage supplies the candidates.
- FEED THE DREAM: the night's selected matches as dream material (the stage sits before the dream for this).
- Morning queue: the selected matches seed the first waking thought (record-only until the founder rules).
- Reset the WOULD-be-reset faded entries to waiting (changes frontier state; needs a ruling).
- Travis's words and events as arrivals (same hook, other entry points).
- DuX1 hypothesis boxes: multi-bucket membership, per-source confidence stamps.
- A second-voice comment returning to Du ("are you sure", "what about this", "I like that").
- Knowledge vs memory vs thought split.
- Du may be shown his OWN confidence (D-1421).
- Subjects come from the sources themselves, not from clustering (clustering failed 12-09).
- A link only grows when a match is confirmed.

## Current State — verified 2026-12-31

- **2026-12-31** (F-8131): 2026-12-31 J-6772 step 1 (F-8131): night arrivals VERSION 3 drops self-matches from recording and surfacing (verbatim, same study session, born during the sitting); shadow row carries self_dropped, self_dropped_by, self_dropped_at_selection. Record only. Replay over the J-6667 selected pairs leaves 36 (docs/lab/J-6772_data/pairs.json). Step 2 (reader over them, blind hand read) needs the model and is open. The likelihood sensor's own pool is unchanged. Unproven on a live night.
- **2026-12-29** (F-8088): J-6667 / D-1706: offline pair read over selected pairs fails its line (would-show 2 of 30, line 15). 209 of 272 selected pairs are self-matches (question taken from the same sitting's study note). Stage stays record only; J-6772 drops self-matches and reads the 63 non-echo pairs.

- **2026-12-11**: 916 links from 24 arrivals over 3 nights (corrected the same day: 14,626 was a character count) say similar, not how they bear; offline pair reading J-5909 (F-6904) said does not bear for 50 of 100; links live in data/arrival_links.jsonl, not memory_edges (F-6901). Pair reading design: sleep_as_a_mode 3.8
- **2026-12-09** (F-6853): 12-09 J-5866: night arrivals v2. Recording split from surfacing: every pair >= 0.50 appended to data/arrival_links.jsonl (ids + sim, ~16 B/link); 10 surfaced a night with 7-night rest and 7-night competition window; no queue file; arrival vectors kept 7 nights so late-embedded hypotheses meet them. Replay F-6853: 748 KB per 120-arrival night (v1 5.7 MB), 0.7 s warm nights. VERSION 2, switch unchanged. Hand-read of 30 pairs pending (docs/lab/J-5866_night_arrivals_v2_handread.md, uncommitted).

- **2026-12-09** (F-6847): 12-09 J-5865: night arrivals stage built (core/night_arrivals.py, one line in _enter_sleep after replay). Waking hook now only records to data/arrivals_pending.jsonl; switch NASCENCE_NIGHT_ARRIVALS_SHADOW (launcher line added); old ARRIVAL_HOOK switch removed. Replay F-6847: cheap cache, but queue volume 12.5k per 120-arrival day vs 10 per night (J-5866). Later: dream feed, morning queue, faded reset, DuX1 boxes, second-voice comment, own confidence (D-1421).
