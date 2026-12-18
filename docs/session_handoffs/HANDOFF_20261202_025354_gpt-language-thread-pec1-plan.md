# GPT "new programming language" thread read; PEC-1 plan staged for later

## Session timing
- **Session started:** 2026-12-02 01:54:23 UTC
- **Last message before wrap:** 2026-12-02 02:53:54 UTC
- **Wrapped:** 2026-12-02 02:53:54 UTC

## Continue with
Goal: keep the one usable experiment from the founder's GPT brainstorm (a generated entity world with known answers, to test DuX1 against plain stores) ready for a later date.
First action, only when DuX1 entity work is picked up: `estate.py brief J-5398` (PEC-1 Phase 0).
Do not redo: reading the thread for the language question (answered: no standalone language), or searching for an existing write gateway (it exists, F-6347). No claims are held by this session.

## Summary
The founder shared a 332 KB GPT thread ("Programming a new way with GPT") asking whether a Nascence-specific programming language is viable. It was read in part and judged: no language, but one experiment (PEC-1) and four store-enforced rules are worth keeping. A plan was staged as an idea, with one lab job and a pointer from the cat DuX1 plan. No code was written.

## Decisions
None ruled. The founder said in chat to make a plan "for a later date"; nothing more.

## Builds
- `docs/staged/pec1_entity_world.md` (new, stage idea): the experiment, three arms (SQLite, event log, DuX1), script scoring against generated truth, phases, three founder questions in section 5.
- T-0217 (the first thought) promoted to I-0229, promoted to plan `pec1_entity_world`. Cards set for all three.
- J-5398 added (lab, urgency 2, ready, isolation required): Phase 0, the write-door gap check plus a seeded world generator under `scripts/pec1/`.
- `docs/staged/cat_dux1_subject.md`: one line added to Related, pointing at the new plan, to be checked before D-1241 is ruled.

## Findings
- F-6347 [INFERRED]: the thread's "single write gateway" is mostly built already. `core/profile.py` `guard_path()` has fenced `data/` against non-live processes since J-0610 (2026-09-05). The Ember rows (F-6339, D-1244) were written 2026-07-03, before it. Whether the `memory_fragments` and `commitment_trials.jsonl` writers are behind the fence today is [OPEN]; J-5398 part (a) resolves it.
- Not found in `core`, `nodes`, `scripts`, `tests` or the ledgers: a synthetic ground-truth entity world, property-based tests (`hypothesis`), a bitemporal store.
- The thread overlaps existing work: `jsondu` (DuX1 is the "canonical representation" in early form), `cat_dux1_subject`, `perceptual_identity`, `object_epistemic_loop`, T-0107 (GPT's earlier tuple ideas).
- Coverage of the thread: about 1,100 of 6,521 lines plus every heading. Unread: its literature survey (sections 2.1-2.9, lines 3386-3829), experiments A-J (5448-5860), and the grading of the project (lines 1-2000, headings only). Read these before Phase 1 is designed in detail.

## Open
1. PEC-1 Phase 0. Blocked on nothing; deliberately parked for later. Next action: J-5398.
2. Three founder questions in plan section 5 (run before or after D-1241; a Hyperon/MeTTa read first; world like Du's or abstract). Blocked on founder input. Not opened in `/decide` because the plan is parked; open them when it is picked up.
3. `estate.py check` is RED on one line: `docs/map/handoffs.md` is over its 25,000 byte cap (25,218 B before this handoff). The tool calls this a design question, not a trim. Blocked on founder input or the estate method owner.

## Warnings
- `/session-resume` was not run at the start of this session.
- `/plan-maintain` was not run at wrap; only `estate.py map --write` and `check`.
- `docs/staged/perceptual_identity.md` and `object_epistemic_loop.md` have `.lock` files beside them; they were not edited. `jsondu.md` is over its size cap and was not edited.
- The commit for this session stages only the files it created or edited by path; the shared tree holds many other sessions' uncommitted changes, including in the ledgers.

## Pointers
- `docs/staged/pec1_entity_world.md`
- `docs/staged/cat_dux1_subject.md`
- `C:/AISaves/Programming a new way with GPT.txt`
- `core/profile.py`
- `docs/lab/dux1_cat_REPORT.md`
