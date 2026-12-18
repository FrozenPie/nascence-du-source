# Wave 0 build report (lane `wave0`, 2026-12-01)

New files only; no existing file edited. No data file created, no switch flipped, no ledger tool run, no git mutation.
Tests: `tests/test_flow_wave0.py`, 21 passed. `py_compile` clean on all 14 files.

## Mechanism table

Wave 0 owns no cid (M0 is the foundation). One row per piece.

| Piece | State | Switch | Switch check at | What changes when on |
|---|---|---|---|---|
| M0 `flow_switch.on` | built | all (35 names) | `core/flow_switch.py:115-126` | answers True for a name set in the hot file or in env |
| M0 `legacy_cut` | built | `whole_text` | `core/flow_switch.py:133` | returns text (or list) whole instead of `[:n]` |
| M0 CLI | built | none | `scripts/flow_switch.py` | founder's tool; `show` is read-only |
| M0 `observer_sink.observe` | built | none of its own (caller checks `obs_x`) | n/a | appends a row to `data/observer/judge_verdicts.jsonl` |
| M0/M1 `provenance.tag` | built | `label_<surface>` | `core/provenance.py:98` | text gets a first-person label; judge classes return "" and go to the sink |
| M2 `percept_ledger` | built (buffer, drain, flush) | `percept_ledger` | `core/percept_ledger.py:33-38` (`_on`), used in `note` :41, `drain` :59, `flush` :70 | rows buffered, then appended to `data/percepts_by_moment.jsonl` |
| M10 `reply_commitment_scan` | stub; the queue works | `reply_stand_scan` | `core/reply_commitment_scan.py:30` | `enqueue` holds the reply in memory; no scan, no file yet |
| M11 `cycle_fragment.build` | stub | `cycle_authorship` (not checked yet) | n/a | returns None always (legacy path) |
| M12 `conversation_records.render` | stub | `conv_records` (not checked yet) | n/a | returns None always (legacy path) |
| M4 `seed_part_gate` | stub | `seed_capture`, `hold_filter` (not checked yet) | n/a | returns the same list object |
| M2/M3/M10 `after_thought_bind` | stub | several (not checked yet) | n/a | does nothing |
| M1 `seed_part_deep_memory` | stub that returns today's line | `whole_text`, `label_seed` (not checked yet) | n/a | byte-identical to IM:3689-3692 |
| M15 `attempt_letter_context` | stub | `letter_context` (not checked yet) | n/a | returns "" |
| M6 `after_thought_lesson_record` | stub | `obs_grades` (not checked yet) | n/a | returns None |

## FINAL signatures (code against these)

### `core/flow_switch.py`
```python
_SWITCH_F: Path                      # data/flow_switches.json; tests monkeypatch flow_switch._SWITCH_F
ENV_PREFIX = "NASCENCE_FLOW_"
SWITCHES: dict[str, str]             # name -> one-line meaning
def on(name) -> bool
def legacy_cut(text, n, site: str = "")          # str or list in, same type out
def all_switches() -> dict                       # copy of SWITCHES
def _reset_cache() -> None                       # tests call this after writing the temp switch file
```
Reading order in `on`: (1) if `name` is a key in the hot file, the file decides, true OR false; (2) else env
`NASCENCE_FLOW_<NAME.upper()>` in ("1","true","on"), case-insensitive; (3) False. File values accepted as on: JSON `true`,
`1`, or the strings "1"/"true"/"on". File cached 10 s. Absent, empty, non-dict or unparsable file = decides nothing.

Switch names (35): `label_seed label_recall label_sleep percept_ledger deed_record deed_memory seed_capture hold_filter
deed_once deed_told obs_deliberation obs_grades obs_lane2 obs_closure obs_evidence obs_gist obs_dream obs_worth raw_thought
whole_text lineage recall_kind own_origins reply_stand_scan stand_span cycle_authorship conv_records guidance_quote
canon_whole letter_context peer_wall shock_off earned_only own_prior first_person`.

Test recipe for later lanes:
```python
monkeypatch.setattr(flow_switch, "_SWITCH_F", tmp_path / "flow_switches.json")
(tmp_path / "flow_switches.json").write_text(json.dumps({"whole_text": True}), encoding="utf-8")
flow_switch._reset_cache()           # also call it in teardown
```
Also `monkeypatch.delenv` any `NASCENCE_FLOW_*`. Env-only works too: `monkeypatch.setenv("NASCENCE_FLOW_WHOLE_TEXT", "1")`.

### `scripts/flow_switch.py`
```
python scripts/flow_switch.py show | on NAME [--force] | off NAME [--force]
def show(path: Path | None = None) -> int                       # read-only, creates nothing
def flip(name: str, value: bool, force: bool = False, path: Path | None = None, log_path: Path | None = None) -> int
```
`flip` returns 2 and writes nothing for an unknown name without `--force`. Log row: `{ts, name, value}` in
`data/flow_switch_log.jsonl`. Not run by this agent (not even `show`, since the tests cover it against a temp path).

### `core/observer_sink.py`
```python
_SINK_F: Path                        # data/observer/judge_verdicts.jsonl; tests monkeypatch observer_sink._SINK_F
def observe(pid, verdict, payload=None, site: str = "") -> bool      # True if the row was written; never raises
```
Row: `{ts, pid, site, verdict, payload}`; `verdict` and `payload` may be any JSON-able value (others go through `str`).

### `core/provenance.py`
```python
LABELS: dict            # THE wording table, source class -> label ("" = no label)
SURFACE_LABELS: dict    # (surface, source class) -> label, empty today
OBSERVER_ONLY = ("judge_verdict", "hidden_world_truth")
SOURCE_CLASSES: tuple   # the 8 classes
def tag(surface, text, source_class, author: str = "", confidence=None) -> str
def label_for(surface, source_class, author: str = "") -> str
def confidence_words(confidence) -> str
```
- Switch is `"label_" + surface`. Surfaces with a switch today: `seed`, `recall`, `sleep`. Any other surface name is
  simply always off.
- Off: returns `text` itself (same object) for EVERY class, including the judge classes, and nothing reaches the sink.
  A caller that must keep a judge's text away from Du regardless of the label switch uses its own `obs_x` switch.
- On: `"(<label>) <text>"`, or `"(<label>; <confidence words>) <text>"`. Labels: model_authored "suggested to me, not
  checked"; peer_text "{author} told me; may be wrong"; human_text "{author} said this to me"; system_generated "a note
  from my own records"; du_own and earned_world_percept no label (text returned unchanged, confidence ignored). Empty
  author renders as "someone". Unknown class or empty text: returned unchanged.
- On and class in OBSERVER_ONLY: returns `""` and calls
  `observer_sink.observe("provenance.<surface>", source_class, {"text", "author", "confidence"}, site="provenance.tag")`.
  Callers must skip an empty return (do not append "").
- Confidence: number 0..1 -> >=0.8 "fairly sure", >=0.55 "somewhat sure", >=0.3 "unsure", else "very unsure"; or the words
  "high"/"medium"/"low". Never a number in the output.

### `core/percept_ledger.py`
```python
_LEDGER_F: Path                      # data/percepts_by_moment.jsonl; tests monkeypatch percept_ledger._LEDGER_F
SWITCH = "percept_ledger"; MAX_BUFFER = 512
def note(family, text, earned: bool = True, asked: bool = False, place: str = "", engine: str = "") -> None
def drain() -> list                  # rows oldest first, buffer cleared; [] when off
def flush(mid, fid=None, rows=None) -> int      # rows written; 0 when off
```
`rows=None` is one optional argument beyond the brief: a caller that drained first (the deed record, M3) passes the rows
back so they are still written. Buffered row: `{ts, family, text, earned, asked, place, engine}`; on disk `mid` and `fid`
are added. `note` returns None, so a sense module's returned string cannot change.

### `nodes/idle_thought/` (import as `from nodes.idle_thought.<module> import <same name>`)
```python
def seed_part_gate(seed_parts, ctx=None) -> list
async def after_thought_bind(thought, fid, mid=None, call_node_json=None, urls=None, ctx=None) -> None
def seed_part_deep_memory(answer, ctx=None) -> str
def attempt_letter_context(kind, who=None, ctx=None) -> str
def after_thought_lesson_record(kind, payload, ctx=None) -> str | None
```
- `seed_part_gate`: returns the SAME list object today. Caller: `seed_parts = seed_part_gate(seed_parts, ctx)`.
- `after_thought_bind`: `ctx` is a dict of extras; no return value.
- `seed_part_deep_memory`: returns the full seed line (head text + answer), not just the answer. Caller:
  `seed_parts.append(seed_part_deep_memory(_dm[1]))`. Today's output equals IM:3689-3692 byte for byte (uses
  `core.letters.clip_at_sentence(answer, 500)`, the function IM imports as `_dm_clip` at IM:3669; tested).
- `attempt_letter_context`: `kind` is "peer" or "founder"; "" means add nothing.
- `after_thought_lesson_record`: None means "keep the legacy fragment text"; a string replaces it. Suggested `kind`
  values: "essay", "composition", "nature_study", "left_lane", "lesson".

### Core stubs
```python
# core/reply_commitment_scan.py   (SWITCH = "reply_stand_scan", MAX_QUEUE = 64)
def enqueue(reply, cycle_id) -> None          # no-op when the switch is off or reply is empty
def drain() -> list                           # [{ts, reply, cycle_id}], oldest first, queue cleared
# core/cycle_fragment.py          (SWITCH = "cycle_authorship")
def build(state) -> dict | None               # None = caller uses the legacy path. Proposed dict keys: text, cycle_id, derived_from, meta
# core/conversation_records.py    (SWITCH = "conv_records")
def render(state) -> str | None               # None = Executive reads state.self_facts as today
```

## Files created (14)
`core/flow_switch.py`, `core/observer_sink.py`, `core/provenance.py`, `core/percept_ledger.py`,
`core/reply_commitment_scan.py`, `core/cycle_fragment.py`, `core/conversation_records.py`, `scripts/flow_switch.py`,
`nodes/idle_thought/seed_part_gate.py`, `after_thought_bind.py`, `seed_part_deep_memory.py`, `attempt_letter_context.py`,
`after_thought_lesson_record.py`, `tests/test_flow_wave0.py`. Plus this report.

## Files edited
None.

## Tests
21 in `tests/test_flow_wave0.py`, all pass (0.85 s). Covered: off by default and no file created; file on; env on; explicit
file off beats env; unreadable file; 10 s cache refresh (clock patched); `legacy_cut` both ways on str and list; all 35
names; CLI `show` read-only; CLI flip writes file and log atomically and refuses an unknown name; sink appends whole text
and never raises; provenance off returns the same object for every class; on labels; confidence in words, never a number;
judge classes return "" and reach the sink; ledger no-op when off, flush when on, bounded buffer, drain-then-flush; all
stubs are no-ops; deep-memory stub equals the legacy line.

## Ratchet, registry, ledgers
- Lines added to frozen functions: 0. Nothing for `function_size_ratchet.py`.
- Prompt-registry ids whose text changes: none (no call site exists yet). `seed_part_deep_memory` holds a copy of the
  IM:3689-3692 wording; when lane 2A swaps the call in, the registry row for the idle seed's deep-memory line moves file.
- `cut_census.py`: `core/flow_switch.py:135` has `return text[:n]` (the single legacy cut home, a bare return, not inside an
  f-string). `seed_part_deep_memory.py` calls `clip_at_sentence`, the same cut IM has today, moved not added. The lead
  should run `python scripts/cut_census.py --check` and expect either silence or these two.
- Nothing recorded in any ledger. Suggested for the lead: a finding that Wave 0 is built (evidence: this file, 21 tests).

## Things the lead and later lanes should know
1. **Write fence.** `observer_sink.observe` and `percept_ledger.flush` resolve their path through
   `core.profile.guard_path` (`core/profile.py:170`). In a process that never called `mark_live()` a write to the real
   `data/` is refused (NonLiveWriteError), caught, logged at debug, and the function returns False / 0. That is the
   intended behaviour for labs and tests; in Du's live process the write goes through. Verified by reading the docstring
   at `core/profile.py:170-191`, not by a live run.
2. **File off beats env on.** The plan says "file, then env". I read that as: a name present in the file is decided by the
   file. It lets the founder undo a launcher line without a restart. If the founder wants "either one turns it on", it is a
   one-line change at `core/flow_switch.py:122-124`.
3. **Provenance off path and judge classes.** With `label_<surface>` off, judge text is returned unchanged (rule 1:
   byte-identical). So `provenance.tag` alone is not the wall for a judge's verdict; the `obs_x` switches are.
4. **Label words are a founder ruling.** The table is `core/provenance.py:22-54`. Open wording questions: the label goes in
   FRONT of the text in brackets; confidence words ("fairly sure", "somewhat sure", "unsure", "very unsure") and their
   thresholds are my choice; "someone" stands in for a missing author.
5. **`deed_told`, `stand_span`, `peer_wall`, `shock_off`, `own_origins`** and the other secondary names from the "Name /
   switch" column are all registered, so `scripts/flow_switch.py on NAME` accepts them without `--force`.
6. **Plan check.** BUILD_PLAN sec 2 says the IM:3688-3692 "body [is] replaced by `seed_part_deep_memory(answer)`". The helper
   returns the whole line, so the IM line stays `seed_parts.append(...)` with the helper call inside; net IM line count
   falls by 4, which the ratchet records as a shrink (`accept` needed for the lower baseline).
7. Unverified: nothing here was exercised inside Du's running process (by rule). The CLI's `main()` argparse path was not
   run; `show` and `flip` were tested directly.
