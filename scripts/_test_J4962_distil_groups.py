"""J-4962: hermetic test of memory_levels whole-fragment distil groups (founder ruling 2026-11-24, no text a model
reads is cut, dropped or selected to fit) and of the failure semantics of the fetch frontier.

WHAT IT PROVES (each check prints PASS/FAIL; exit code 1 if any FAIL):
  * clusters that already fit one call (self, episodic) keep the single call: one call per cluster, every fragment
    whole in it, the legacy prompt bytes, no `group` key in the log row.
  * an over-budget semantic cluster (10 whole fragments of 2,000 chars against the 12,288-char :11441 window) is
    split into groups of 2-3: every fragment is whole in exactly one prompt, no prompt is over the window, each group
    stores its own gist linked to exactly its own sources, and only a group whose grade passes demotes its sources.
  * the grader receives every source of its group whole (stub grader at the shadow_distill seam, and the real
    left_lane.grade_gist_faithfulness payload with 15 sources of 3,000 chars: no 12-source / 6,000-char cut).
  * a single fragment bigger than the window goes alone and whole, with a warning, and is never cut.
  * a failed call leaves the frontier un-advanced: the failed group is fetched again on the next run, the groups
    that finished are not distilled twice, and after _DISTIL_MAX_HOLD_RUNS held sleeps the failure is given up.
  * DISTIL_WHOLE_GROUPS_ON=False restores one call per cluster.

HERMETIC: no model, no network. The memory DB is an EMPTY schema-initialised lab DB (lab_env.isolate(db="empty")); the
module's own data paths are redirected into the lab dir; the live data files are hashed before and after as a canary.
`import core` comes BEFORE lab_env and is asserted to be this tree.

USAGE (repo root or a worktree):  python scripts/_test_J4962_distil_groups.py
"""
import asyncio
import hashlib
import json
import logging
import sys
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core                                             # noqa: E402  (BEFORE lab_env, on purpose)
from core.memory import store as _store                # noqa: E402
from core import left_lane as _left_lane               # noqa: E402
from core import memory_levels as ml                   # noqa: E402
sys.path.append(r"C:\Users\USER\.claude\skills\job-queue")
import lab_env                                          # noqa: E402

assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
assert Path(ml.__file__).resolve().is_relative_to(ROOT), ml.__file__

DATA = ROOT / "data" if (ROOT / "data" / "night_log.jsonl").exists() else Path(r"C:\Nascence\data")
CANARY_FILES = ["memory_levels_shadow.jsonl", "memory_levels_shadow_state.json", "memory_levels_fetch_probe.jsonl",
                "memory_levels_row_counts.jsonl", "memory_levels_drift_shadow.jsonl"]
CANARY_DB = DATA / "memory" / "nascence.db"
URLS = ["http://stub.invalid:11441"]        # the :11441 lane: 4096 tokens x 3 = 12,288-char window
WINDOW = 12288
FAILS = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (("  -- " + str(detail)) if detail != "" else ""))
    if not ok:
        FAILS.append(name)


def sha(p):
    p = Path(p)
    if not p.exists():
        return None
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canary():
    snap = {n: sha(DATA / n) for n in CANARY_FILES}
    st = CANARY_DB.stat() if CANARY_DB.exists() else None
    snap["nascence.db(size,mtime_ns)"] = (st.st_size, st.st_mtime_ns) if st else None
    return snap


def whole(content):
    return " ".join(content.split())


def frag(tag, k, size):
    """A distinct whole fragment of exactly `size` chars: starts and ends with a unique marker."""
    head, tail = f"<{tag}-{k}-HEAD> ", f" <{tag}-{k}-TAIL>"
    body = ("lorem ipsum dolor sit amet " * (size // 27 + 2))[: size - len(head) - len(tail)]
    return head + body.strip() + tail


def seed(specs):
    """specs: [(tag, origin, [content...])]; newest fragment = highest k. Returns {fragment_id: content}."""
    now = time.time()
    rows, texts = [], {}
    for gi, (tag, origin, contents) in enumerate(specs):
        for k, c in enumerate(contents):
            fid = f"j4962-{tag}-{k}"
            rows.append((fid, c, "episodic", 0.5, now - 3000 + gi * 100 + k, f"{tag} uniq{gi}x{k}x", origin))
            texts[fid] = c
    with _store._connect() as conn:
        conn.execute("DELETE FROM memory_links")
        conn.execute("DELETE FROM memory_fragments")
        conn.executemany("INSERT INTO memory_fragments (fragment_id, content, layer, relevance, timestamp, keywords, "
                         "origin, abstraction_level, cold) VALUES (?,?,?,?,?,?,?,0,0)", rows)
        conn.commit()
    return texts


class Stubs:
    def __init__(self, fail_marker=None, always_fail=False):
        self.calls = []            # (sys prompt, user prompt)
        self.grades = []           # (gist, [sources])
        self.fail_marker = fail_marker
        self.always_fail = always_fail

    async def call_json(self, base_urls, sys_prompt, user_prompt, max_tokens=300, temperature=0.3):
        self.calls.append((sys_prompt, user_prompt))
        if self.always_fail or (self.fail_marker and self.fail_marker in user_prompt):
            raise RuntimeError("stub model failure")
        return {"gist": f"stub gist number {len(self.calls)}: long enough to clear the forty character floor."}

    async def grade_gist_faithfulness(self, gist, sources):
        self.grades.append((gist, list(sources)))
        bad = any("MARK-BAD" in s for s in sources)
        return {"faithful": 0.5 if bad else 0.9, "invented": [], "feedback": "stub"}


def run(lab, tag, stubs, base_urls=URLS, **flags):
    names = ["_STATE", "_LOG", "_FETCH_PROBE_LOG", "_ROW_COUNT_LOG", "_DRIFT_LOG"]
    saved = {a: getattr(ml, a) for a in names + list(flags)}
    for a in names:
        setattr(ml, a, lab / f"{tag}{a}.dat")
    for a, v in flags.items():
        setattr(ml, a, v)
    orig_grade = _left_lane.grade_gist_faithfulness
    _left_lane.grade_gist_faithfulness = stubs.grade_gist_faithfulness
    try:
        out = asyncio.run(ml.shadow_distill(stubs.call_json, base_urls))
        logrows = [json.loads(l) for l in ml._LOG.read_text(encoding="utf-8").splitlines() if l.strip()] if ml._LOG.exists() else []
        state = json.loads(ml._STATE.read_text(encoding="utf-8")) if ml._STATE.exists() else {}
        with _store._connect() as conn:
            cold = {r[0]: r[1] for r in conn.execute("SELECT fragment_id, cold FROM memory_fragments WHERE origin != 'gist'")}
            gists = [r[0] for r in conn.execute("SELECT fragment_id FROM memory_fragments WHERE origin='gist'")]
            links = {}
            for p, c in conn.execute("SELECT parent_id, child_id FROM memory_links WHERE link_type='distilled_from'"):
                links.setdefault(p, set()).add(c)
        return out, logrows, state, cold, gists, links
    finally:
        _left_lane.grade_gist_faithfulness = orig_grade
        for a, v in saved.items():
            setattr(ml, a, v)


def prompt_has(user_prompt, text):
    return whole(text) in user_prompt


class _Cap(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.records = []

    def emit(self, record):
        self.records.append(record)


def main():
    print("module under test:", Path(ml.__file__).resolve())
    check("module under test is THIS tree's core/memory_levels.py", Path(ml.__file__).resolve().is_relative_to(ROOT))
    check("DISTIL_WHOLE_GROUPS_ON ships True", ml.DISTIL_WHOLE_GROUPS_ON is True)
    check("window for the :11441 lane derives to 12,288 chars", ml._distil_window_chars(URLS) == WINDOW,
          ml._distil_window_chars(URLS))
    before = canary()
    cap = _Cap()
    logging.getLogger("nascence.memory_levels").addHandler(cap)
    logging.getLogger("nascence.memory_levels").setLevel(logging.DEBUG)

    with lab_env.isolate(db="empty") as lab:
        # ---- 1. clusters that fit keep the single call -------------------------------------------------
        specs = [("marlowe", "inner_thought", [frag("m", k, 500) for k in range(5)]),
                 ("tamsin", "lived", [frag("t", k, 700) for k in range(3)])]
        texts = seed(specs)
        stubs = Stubs()
        out, rows, state, cold, gists, links = run(lab, "fit_", stubs)
        check("fit: 2 clusters, exactly 2 distil calls (one each)", out["clusters"] == 2 and len(stubs.calls) == 2,
              (out["clusters"], len(stubs.calls)))
        for kind_tok, n in (("marlowe", 5), ("tamsin", 3)):
            ups = [u for _, u in stubs.calls if kind_tok in u]
            check(f"fit: {kind_tok} cluster is one call carrying all {n} fragments whole",
                  len(ups) == 1 and all(prompt_has(ups[0], c) for fid, c in texts.items() if f"-{kind_tok}-" in fid),
                  len(ups))
        legacy = {}
        for sysp, up in stubs.calls:
            kind = up.split("Kind: ", 1)[1].split(".", 1)[0]
            legacy[kind] = (sysp, up)
        _exp_mat = "\n".join(f"- {whole(texts[f'j4962-marlowe-{k}'])}" for k in (4, 3, 2, 1, 0))     # newest first
        check("fit: self prompt bytes are the legacy form (first-person system, Kind/Topic line, '- ' bullets)",
              legacy["self"][0] == ml._SELF_FIRST_PERSON_SYS and legacy["self"][1].endswith("\n\n" + _exp_mat)
              and legacy["self"][1].startswith("Kind: self. Topic: "), legacy["self"][1][:60])
        check("fit: episodic uses the production system prompt", legacy["episodic"][0] == ml._DISTIL_SYS)
        check("fit: no log row carries a `group` key", all("group" not in r for r in rows) and len(rows) == 2)
        check("fit: no grouped-cluster key in the summary", "groups" not in out)

        # ---- 2. over-budget semantic cluster -> groups of whole fragments ------------------------------
        sem = [frag("s", k, 2000) for k in range(10)]
        sem[4] = sem[4].replace("lorem", "MARK-BAD", 1)       # the group holding fragment 4 gets a failing grade
        texts = seed([("zephyrine", "reading", sem)])
        whole_chars = sum(len(whole(c)) + 3 for c in sem)
        check("semantic fixture is over the window as one call", whole_chars + 318 + 60 + 900 > WINDOW, whole_chars)
        stubs = Stubs()
        cap.records.clear()
        out, rows, state, cold, gists, links = run(lab, "grp_", stubs)
        sizes = sorted(len([1 for fid in texts if prompt_has(u, texts[fid])]) for _, u in stubs.calls)
        check("grouped: 4 calls of 3,3,2,2 whole fragments", sizes == [2, 2, 3, 3], sizes)
        check("grouped: every fragment is whole in exactly one prompt",
              all(sum(prompt_has(u, c) for _, u in stubs.calls) == 1 for c in texts.values()))
        check("grouped: no marker is cut (HEAD and TAIL of every fragment present once)",
              all(sum(u.count(f"<s-{k}-HEAD>") for _, u in stubs.calls) == 1
                  and sum(u.count(f"<s-{k}-TAIL>") for _, u in stubs.calls) == 1 for k in range(10)))
        check("grouped: no prompt over the window (system + prompt + answer room)",
              all(len(s) + len(u) + ml._DISTIL_ANSWER_TOKENS * 3 <= WINDOW for s, u in stubs.calls),
              [len(s) + len(u) for s, u in stubs.calls])
        check("grouped: summary counts 1 cluster, 4 graded", out["clusters"] == 1 and out["graded"] == 4, out)
        call_ids = [frozenset(f for f in texts if prompt_has(u, texts[f])) for _, u in stubs.calls]
        graded_ids = [frozenset(f for f in texts if any(whole(texts[f]) == s for s in srcs)) for _, srcs in stubs.grades]
        check("grouped: the grader got ALL of each group's sources, whole (same set as the writer's prompt)",
              len(stubs.grades) == 4 and graded_ids == call_ids
              and all(len(srcs) == len(ids) for (_, srcs), ids in zip(stubs.grades, call_ids)),
              [len(i) for i in graded_ids])
        check("grouped: the 4 graded groups partition the 10 fragments", sum(len(g) for g in graded_ids) == 10
              and len(set().union(*graded_ids)) == 10)
        check("grouped: 3 gists stored (the group with the failing grade stores none)", len(gists) == 3, len(gists))
        parent_sets = [frozenset(v) for v in links.values()]
        check("grouped: each stored gist links exactly to one group's sources",
              all(ps in graded_ids for ps in parent_sets) and len(set(parent_sets)) == 3)
        bad_group = [g for g in graded_ids if "j4962-zephyrine-4" in g][0]
        check("grouped: the failing group's sources stay warm, the 3 passing groups' sources are cold",
              all(cold[f] == 0 for f in bad_group) and all(cold[f] == 1 for f in texts if f not in bad_group),
              {f: cold[f] for f in bad_group})
        check("grouped: log rows carry group [n, 4] and exactly their own source ids",
              len(rows) == 4 and sorted(r["group"][0] for r in rows) == [1, 2, 3, 4]
              and all(r["group"][1] == 4 and frozenset(r["source_ids"]) in graded_ids for r in rows))
        check("grouped: cluster id, group count and chars per call are logged",
              any("DISTIL GROUPS" in r.getMessage() and "groups=4" in r.getMessage() and "chars_per_call=" in r.getMessage()
                  for r in cap.records))
        with _store._connect() as conn:
            _ts_all = max(r[0] for r in conn.execute("SELECT timestamp FROM memory_fragments WHERE origin != 'gist'"))
        check("grouped: all groups finished (a low grade is finished), frontier at the newest row, no held state",
              state == {"last_ts": _ts_all}, state)

        # ---- 3. a single fragment bigger than the window goes alone and whole -------------------------
        big = frag("b", 0, 14000)
        texts = seed([("quillon", "reading", [big, frag("b", 1, 2000), frag("b", 2, 2000)])])
        # newest first is k=2, then 1, then 0 (the big one last): exercise the greedy split
        stubs = Stubs()
        cap.records.clear()
        out, rows, state, cold, gists, links = run(lab, "big_", stubs)
        owners = [i for i, (_, u) in enumerate(stubs.calls) if prompt_has(u, big)]
        check("oversized: the 14,000-char fragment is whole in exactly one prompt", len(owners) == 1, owners)
        solo = stubs.calls[owners[0]][1] if owners else ""
        check("oversized: it went alone (no other fragment in its call)",
              owners and not any(prompt_has(solo, c) for fid, c in texts.items() if c is not big))
        check("oversized: both HEAD and TAIL markers present (not cut)", "<b-0-HEAD>" in solo and "<b-0-TAIL>" in solo)
        check("oversized: the other two fragments are whole and together", len(stubs.calls) == 2
              and any(prompt_has(u, texts["j4962-quillon-1"]) and prompt_has(u, texts["j4962-quillon-2"]) for _, u in stubs.calls))
        check("oversized: a warning names the fragment, never a cut",
              any(r.levelno == logging.WARNING and "not cut" in r.getMessage() and "j4962-quillon-0" in r.getMessage()
                  for r in cap.records))

        # ---- 4. failure semantics: a failed group is retried, finished groups are not repeated --------
        sem = [frag("f", k, 2000) for k in range(10)]
        texts = seed([("nyala", "reading", sem)])
        with _store._connect() as conn:
            ts = {r[0]: r[1] for r in conn.execute("SELECT fragment_id, timestamp FROM memory_fragments")}
        stubs = Stubs(fail_marker="<f-5-HEAD>")             # the group holding fragment 7 fails
        out, rows, state, cold, gists, links = run(lab, "fail_", stubs)
        failed_group = [u for _, u in stubs.calls if "<f-5-HEAD>" in u][0]
        failed_ids = {fid for fid, c in texts.items() if prompt_has(failed_group, c)}
        check("failure: 4 calls made, 3 gists stored (the failed group stored none)", len(stubs.calls) == 4 and len(gists) == 3,
              (len(stubs.calls), len(gists)))
        check("failure: frontier sits below the failed group's oldest row (not skipped for good)",
              state["last_ts"] < min(ts[f] for f in failed_ids), (state, min(ts[f] for f in failed_ids)))
        check("failure: finished fragments above the frontier are remembered, none of the failed group's",
              set(state.get("done_ids", [])) and not (set(state["done_ids"]) & failed_ids) and state.get("held_runs") == 1,
              state.get("held_runs"))
        check("failure: the failed group's raw is still warm", all(cold[f] == 0 for f in failed_ids))
        # next sleep, the model is healthy: only the failed group is distilled again
        stubs2 = Stubs()
        out2, rows2, state2, cold2, gists2, links2 = run(lab, "fail_", stubs2)
        check("retry: exactly one call, for exactly the failed group's fragments, none repeated",
              len(stubs2.calls) == 1 and all(prompt_has(stubs2.calls[0][1], texts[f]) for f in failed_ids)
              and sum(prompt_has(stubs2.calls[0][1], c) for c in texts.values()) == len(failed_ids),
              len(stubs2.calls))
        check("retry: now all four gists exist, frontier at the newest row, held state cleared",
              len(gists2) == 4 and state2 == {"last_ts": max(ts.values())}, state2)

        # all calls fail -> held, then given up after _DISTIL_MAX_HOLD_RUNS sleeps
        texts = seed([("rhea", "reading", [frag("r", k, 2000) for k in range(4)])])
        with _store._connect() as conn:
            ts = {r[0]: r[1] for r in conn.execute("SELECT fragment_id, timestamp FROM memory_fragments")}
        held = []
        for i in range(ml._DISTIL_MAX_HOLD_RUNS + 1):
            st = Stubs(always_fail=True)
            _o, _r, state, *_ = run(lab, "hold_", st)
            held.append((state.get("held_runs"), state["last_ts"] >= max(ts.values())))
        check("hold: the frontier stays put for the allowed sleeps, then the failure is given up",
              held[:ml._DISTIL_MAX_HOLD_RUNS] == [(i + 1, False) for i in range(ml._DISTIL_MAX_HOLD_RUNS)]
              and held[-1] == (None, True), held)

        # ---- 5. kill switch ---------------------------------------------------------------------------
        sem = [frag("k", k, 2000) for k in range(10)]
        texts = seed([("oriel", "reading", sem)])
        stubs = Stubs()
        out, rows, state, cold, gists, links = run(lab, "off_", stubs, DISTIL_WHOLE_GROUPS_ON=False)
        check("kill switch: one call for the whole 10-fragment cluster (the previous behaviour)",
              len(stubs.calls) == 1 and all(prompt_has(stubs.calls[0][1], c) for c in texts.values()), len(stubs.calls))

        # ---- 6. the real grader keeps every source whole ----------------------------------------------
        seen = {}

        def _note(payload):
            seen["payload"] = payload
            raise RuntimeError("stop before any network")
        orig_note = _left_lane._note_call
        _left_lane._note_call = _note
        try:
            srcs = [frag("g", k, 3000) for k in range(15)]
            asyncio.run(_left_lane.grade_gist_faithfulness("a gist about nothing in particular", srcs))
        finally:
            _left_lane._note_call = orig_note
        user = seen["payload"]["messages"][1]["content"] if seen else ""
        check("grader: all 15 sources (not the first 12) and all 45,000 chars reach the judge",
              all(f"<g-{k}-HEAD>" in user and f"<g-{k}-TAIL>" in user for k in range(15)) and len(user) > 45000, len(user))

    logging.getLogger("nascence.memory_levels").removeHandler(cap)
    after = canary()
    check("live data canary unchanged (nothing touched data/)", before == after,
          {k: (before[k], after[k]) for k in before if before[k] != after[k]})
    print()
    print("FAILED: " + ", ".join(FAILS) if FAILS else "ALL PASS")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
