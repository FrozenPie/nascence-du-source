"""scripts/think_equivalence.py (J-4424, D-0878 a; plan docs/staged/god_function_split.md sections 0.3 and 4.1-4.4).

Standing equivalence harness for the idle thought, `InnerMonologueNode._think`. It answers, for an ordinary edit to
nodes/inner_monologue_node.py: "what did this change do to the prompt, to the node's self state, to the data files and to
the log lines?", by running the SAME scripted scenarios against two throwaway worktrees (old code, new code) and comparing.
It touches no production code and starts nothing: no model call (the LLM boundary and urlopen are stubbed), no network
(scripts/lag_harness/_prelude audit hook), no subprocess, no write under live C:/Nascence (same audit hook; each worktree
carries its own full-fidelity data/ copy, restored from a pristine copy before every run).

ONE COMMAND for an ordinary edit (HEAD vs the working tree's nodes/inner_monologue_node.py):
    python scripts/think_equivalence.py edit
  options: --scratch DIR (default <tempdir>/think_eq; made absolute), --paths a.py b.py (more repo-relative files to overlay
  from the working tree), --old-rev REV (the old side is this commit, default HEAD), --new-rev REV (the new side is this commit
  as committed, with NO overlay from the working tree; use it to compare two commits), --prove (also run old-vs-old, must be IDENTICAL), --negative-control (swap two seed parts + drop one self write in a
  scratch copy; the harness must say DIFFERENT twice), --report FILE (write the coverage table as markdown).
Other commands:  compare A.json B.json     |   child ... (internal; one run inside a worktree)

Modes (every scenario is run in both): raise = the LLM stub raises at the call (covers everything before the retry loop);
canned = the stub returns scripted replies (so the retry loop and the section after the thought run too).
Determinism: random seeded per scenario, time.time()/localtime/datetime.now frozen, PYTHONHASHSEED=0, uuid4 counted,
ids normalised. Line numbers in caller labels (nodes.x._think:123) are normalised in self state, data files and log lines,
not in prompts, so a pure line shift is not a difference (J-6199, F-7266).
Coverage (4.2): sys.settrace over _think's own code; per top-level block: ran with a gate open / ran gate-closed only / never.
A block in the "never" list is OUTSIDE what the harness can vouch for.  PASS means byte-identical on prompts, self state,
data bytes and log lines for every scenario in both modes.  Exit 1 on any difference."""
import sys, os, json, re, argparse, pathlib, subprocess, shutil, hashlib, difflib, tempfile, time as _t

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parent.parent
NODE_REL = "nodes/inner_monologue_node.py"
MODES = ("raise", "canned")


# Short random ids the general id pattern misses (too short, or glued on with "_" so there is no word boundary): episode,
# storm-surge, library-fragment and t4-cycle ids. Found on ep_im_<ts>_<hex6> (J-6199, F-7266).
SHORTID = re.compile(rb"\b((?:ep(?:_im)?|STORM_SURGE)_\d+|library|t4)_[0-9a-f]{6,8}(?![0-9A-Za-z])")
# "who called" labels carry the caller's line number: module:123, module.function:123, _think:123.
CALLERLINE = re.compile(rb"(\b(?:(?:nodes|core)\.[A-Za-z0-9_.]+|_think):)\d+")


def scrub_bytes(data):
    """Normalise short random ids and caller line numbers in the bytes of a data file."""
    return CALLERLINE.sub(rb"\g<1><line>", SHORTID.sub(rb"\1_<id>", data))


def scrub_text(s):
    return scrub_bytes(s.encode("utf-8", "surrogatepass")).decode("utf-8", "surrogatepass")


def counted_uuid4():
    """A uuid4 replacement that draws from a per-process counter: two runs of the same code get the same ids."""
    import uuid
    n = [0]

    def uuid4():
        n[0] += 1
        return uuid.UUID(bytes=hashlib.sha256(b"think_eq uuid %d" % n[0]).digest()[:16], version=4)
    return uuid4


# =============================================================================================== compare / report side
def _load(p):
    return json.load(open(p, encoding="utf-8"))


def compare_runs(a, b, label=""):
    """Return (n_different, lines). a, b = the result dicts of two child runs of the same mode."""
    out = []; bad = 0
    names = [s["name"] for s in a["scenarios"]]
    bmap = {s["name"]: s for s in b["scenarios"]}
    for sa in a["scenarios"]:
        sb = bmap.get(sa["name"])
        if sb is None:
            out.append(f"  {sa['name']}: MISSING on the other side"); bad += 1; continue
        for key in ("sys", "user", "self", "files", "db", "log", "llm_calls", "error"):
            va, vb = sa.get(key), sb.get(key)
            if json.dumps(va, sort_keys=True) == json.dumps(vb, sort_keys=True):
                continue
            bad += 1
            out.append(f"  {sa['name']}: {key.upper()} DIFFERENT")
            out.extend("      " + l for l in _explain(key, va, vb))
    return bad, out


def _explain(key, va, vb):
    if key in ("sys", "user") and isinstance(va, str) and isinstance(vb, str):
        d = list(difflib.unified_diff(va.splitlines(), vb.splitlines(), "old", "new", lineterm="", n=0))
        return [l[:240] for l in d[:14]] + (["... (%d more diff lines)" % (len(d) - 14)] if len(d) > 14 else [])
    if key == "self" and isinstance(va, dict) and isinstance(vb, dict):
        r = []
        for k in sorted(set(va) | set(vb)):
            if va.get(k) != vb.get(k):
                r.append(f"{k}: old={str(va.get(k, '<absent>'))[:90]}  new={str(vb.get(k, '<absent>'))[:90]}")
        return r[:20] + (["... (%d attrs differ)" % len(r)] if len(r) > 20 else [])
    if key == "files" and isinstance(va, dict) and isinstance(vb, dict):
        r = []
        for k in sorted(set(va) | set(vb)):
            if va.get(k) != vb.get(k):
                r.append(f"{k}: old={va.get(k, '<absent>')}  new={vb.get(k, '<absent>')}")
        return r[:20]
    if key == "log" and isinstance(va, list) and isinstance(vb, list):
        d = list(difflib.unified_diff(va, vb, "old", "new", lineterm="", n=0))
        return [l[:240] for l in d[:14]]
    return ["old=" + json.dumps(va)[:200], "new=" + json.dumps(vb)[:200]]


def coverage_table(runs):
    """runs = list of child results (any mode). Union the executed lines, classify blocks. Returns (rows, summary, md)."""
    r0 = runs[0]; blocks = r0["blocks"]
    hit = set()
    for r in runs:
        hit.update(r["hit_lines"])
    cls = {"open": 0, "closed": 0, "never": 0}; rows = []
    for b in blocks:
        lines = b["lines"]; h = [l for l in lines if l in hit]
        gates = b["gates"]   # list of [test_line, body_first, body_last]
        gate_tests = [g for g in gates if g[0] in hit]
        gate_open = [g for g in gate_tests if any(g[1] <= l <= g[2] for l in hit)]
        if not h:
            c = "never"
        elif gates and gate_tests and not gate_open:
            c = "closed"
        else:
            c = "open"
        cls[c] += 1
        rows.append({"idx": b["idx"], "line": b["lineno"], "end": b["end"], "kind": b["kind"], "head": b["head"], "class": c,
                     "lines_hit": len(h), "lines_total": len(lines), "gates": len(gates), "gates_open": len(gate_open),
                     "gates_reached": len(gate_tests)})
    total = sum(len(b["lines"]) for b in blocks); totalhit = sum(r["lines_hit"] for r in rows)
    full = sum(1 for r in rows if r["lines_hit"] == r["lines_total"])
    summary = {"blocks": len(blocks), **cls, "every_line_hit": full, "some_lines_unhit": len(rows) - full, "lines_hit": totalhit, "lines_total": total}
    md = ["# think_equivalence coverage of InnerMonologueNode._think", "",
          f"Scenarios: {', '.join(s['name'] for s in r0['scenarios'])}; modes run: {', '.join(r['mode'] for r in runs)}.", "",
          f"Top-level blocks: {summary['blocks']}. **ran with a gate open: {cls['open']}**, ran gate-closed only: {cls['closed']}, "
          f"never ran: {cls['never']}. Blocks with every line hit: {full}; with some line unhit: {len(rows) - full}. Executable lines hit: {totalhit}/{total} ({100 * totalhit // max(total, 1)}%).", "",
          "Open = at least one line ran and (the block has no nested gate that was reached, or a reached gate had its body run). "
          "Closed = a gate's test ran but no gated body ever did. Never = no line of the block ran. A block listed as closed or never "
          "is outside what this harness can vouch for.", "",
          "| # | lines | kind | class | lines hit | gates open/reached/total | first line |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['idx']} | {r['line']}-{r['end']} | {r['kind']} | {r['class']} | {r['lines_hit']}/{r['lines_total']} | "
                  f"{r['gates_open']}/{r['gates_reached']}/{r['gates']} | `{r['head'].replace('|', '/')[:70]}` |")
    return rows, summary, "\n".join(md) + "\n"


# =============================================================================================== driver side
def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def ensure_worktree(scratch, name, overlay, rev="HEAD"):
    wt = scratch / name
    want = sh(["git", "-C", str(ROOT), "rev-parse", "--verify", rev + "^{commit}"])
    if want.returncode:
        sys.exit(f"cannot resolve revision {rev!r}: " + want.stderr.strip())
    if not wt.exists():
        r = sh(["git", "-C", str(ROOT), "worktree", "add", "--detach", "-q", str(wt), want.stdout.strip()])
        if r.returncode:
            sys.exit("git worktree add failed: " + r.stderr)
    else:       # J-5426: a reused scratch dir must hold the commit that was asked for, or the comparison is of the wrong code
        have = sh(["git", "-C", str(wt), "rev-parse", "HEAD"])
        if have.returncode or have.stdout.strip() != want.stdout.strip():
            sys.exit(f"{wt} already exists at {have.stdout.strip()[:10] or '?'} but {rev} is {want.stdout.strip()[:10]}: "
                     "use a fresh --scratch dir, or remove that worktree (git worktree remove --force)")
    for rel in overlay:       # overlay = repo-relative files taken from the working tree (never from a git index)
        src = ROOT / rel; dst = wt / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.exists():
            shutil.copy2(src, dst)
    return wt


def pristine_problem(data_dir):
    """None when `data_dir` holds a usable memory database, else one line saying what is wrong (J-5426, F-6361: a data copy
    with no database made sqlite3 create an empty one, and the child failed much later with 'no such table')."""
    import sqlite3
    db = pathlib.Path(data_dir) / "memory" / "nascence.db"
    if not db.is_file():
        return f"no memory database at {db}"
    try:
        c = sqlite3.connect("file:" + db.as_posix() + "?mode=ro", uri=True, timeout=60)
        try:
            ok = c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='memory_fragments'").fetchone()
        finally:
            c.close()
    except Exception as e:
        return f"memory database at {db} cannot be read: {e!r}"
    return None if ok else f"memory database at {db} has no memory_fragments table"


def ensure_pristine(scratch, data_from, wt_for_build):
    pr = scratch / "data_pristine"
    if pr.exists():
        why = pristine_problem(pr)
        if why is None:
            return pr
        # a failed earlier run left a partial copy behind (the worktree's few tracked data/ files and nothing else): rebuild
        print(f"[data] the existing {pr} is not usable ({why}); rebuilding it", flush=True)
        shutil.rmtree(pr)
    if data_from:
        why = pristine_problem(data_from)
        if why:
            sys.exit(f"--data-from is not a usable data copy: {why}")
        print(f"[data] copying pristine data from {data_from}", flush=True)
        shutil.copytree(data_from, pr)
        return pr
    print("[data] building a pristine full-fidelity data copy from live (read only; ~1 min)", flush=True)
    env = dict(os.environ, LAGH_SCRATCH=str(scratch), LAGH_WT=wt_for_build.name)
    r = sh([sys.executable, str(wt_for_build / "scripts" / "lag_harness" / "copy_data_fullfidelity.py")], env=env, cwd=str(wt_for_build))
    print(r.stdout[-400:], r.stderr[-400:])
    why = ("the copy script exited %d" % r.returncode) if r.returncode else pristine_problem(wt_for_build / "data")
    if why:       # do NOT keep a half-made copy as the pristine one: the next run would reuse it silently
        sys.exit(f"[data] building the pristine data copy failed: {why}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    shutil.move(str(wt_for_build / "data"), str(pr))
    return pr


def restore_data(pristine, wt):
    r = sh(["robocopy", str(pristine), str(wt / "data"), "/MIR", "/NFL", "/NDL", "/NJH", "/NJS", "/NP", "/R:1", "/W:1", "/XJ"])
    if r.returncode >= 8:
        sys.exit("robocopy failed %d: %s" % (r.returncode, r.stdout[-300:]))


def run_child(scratch, pristine, wt, mode, tag):
    restore_data(pristine, wt)
    out = scratch / f"run_{tag}_{mode}.json"
    if out.exists():
        out.unlink()
    env = dict(os.environ, LAGH_SCRATCH=str(scratch), LAGH_WT=wt.name, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
    t0 = _t.time()
    r = subprocess.run([sys.executable, str(HERE), "child", "--mode", mode, "--out", str(out)], env=env, cwd=str(wt),
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not out.exists():
        print(f"[{tag}/{mode}] CHILD FAILED rc={r.returncode}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
        sys.exit(2)
    print(f"[{tag}/{mode}] ran in {_t.time() - t0:.0f}s", flush=True)
    return _load(out)


def mutate_for_control(src_text, scen_hits):
    """Return (swapped_text, dropped_text, info). swap: two ADJACENT single-line `seed_parts.append(..)` statements, in one body,
    both executed in the scenarios. drop: the `self._thoughts_since_sleep += 1` write after the thought."""
    import ast
    tree = ast.parse(src_text); lines = src_text.split("\n"); info = {}
    think = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "_think")

    def is_app(s):
        return (isinstance(s, ast.Expr) and isinstance(s.value, ast.Call) and isinstance(s.value.func, ast.Attribute)
                and s.value.func.attr == "append" and isinstance(s.value.func.value, ast.Name)
                and s.value.func.value.id == "seed_parts")

    def has_app(s, hit):
        return any(is_app(n) and any(l in hit for l in range(n.lineno, n.end_lineno + 1)) for n in ast.walk(s))
    pair = None; cands = []
    for n in ast.walk(think):
        for fld in ("body", "orelse", "finalbody"):
            body = getattr(n, fld, None)
            if isinstance(body, list):
                for x, y in zip(body, body[1:]):          # ADJACENT statements of one body, each holding a seed_parts.append
                    if x.col_offset == y.col_offset:
                        for sc_hit in scen_hits:           # ... and both appends executed in ONE scenario
                            if has_app(x, sc_hit) and has_app(y, sc_hit):
                                cands.append((x, y)); break
    # prefer self-contained Try blocks (fewest cross-references), then source order
    cands.sort(key=lambda c: (0 if isinstance(c[0], ast.Try) and isinstance(c[1], ast.Try) else 1, c[0].lineno))
    pair = cands[0] if cands else None
    sw = None
    if pair:
        x, y = pair
        L = list(lines); xs = L[x.lineno - 1:x.end_lineno]; mid = L[x.end_lineno:y.lineno - 1]; ys = L[y.lineno - 1:y.end_lineno]
        L[x.lineno - 1:y.end_lineno] = ys + mid + xs
        sw = chr(10).join(L); info["swap"] = f"adjacent blocks at lines {x.lineno}-{x.end_lineno} and {y.lineno}-{y.end_lineno} (each appends a seed part)"
    drop = None
    for n in ast.walk(think):
        if isinstance(n, ast.AugAssign) and "_thoughts_since_sleep" in ast.dump(n.target):
            L = list(lines); ind = re.match(r"\s*", L[n.lineno - 1]).group(0)
            L[n.lineno - 1] = ind + "pass   # NEGATIVE CONTROL: self write dropped"; drop = "\n".join(L)
            info["drop"] = f"self._thoughts_since_sleep += 1 at line {n.lineno}"; break
    return sw, drop, info


def cmd_edit(a):
    # J-5426: absolute, always. A relative --scratch was read against three different directories (this process, git -C ROOT,
    # the child's cwd = the worktree), so the data copy went to a doubled path and the child could not find _prelude.
    scratch = pathlib.Path(a.scratch or (pathlib.Path(tempfile.gettempdir()) / "think_eq")).resolve(); scratch.mkdir(parents=True, exist_ok=True)
    if a.new_rev and a.paths:
        sys.exit("--new-rev compares a commit as committed; it cannot be combined with --paths (a working-tree overlay)")
    overlay = [] if a.new_rev else [NODE_REL] + list(a.paths or [])
    old_label = a.old_rev or "HEAD"; new_label = a.new_rev or "working tree"
    wt_old = ensure_worktree(scratch, "wt_old", [], old_label)
    wt_new = ensure_worktree(scratch, "wt_new", overlay, a.new_rev or old_label)
    pristine = ensure_pristine(scratch, a.data_from, wt_old)
    for w in (wt_old, wt_new):
        if not (w / "data").exists():
            restore_data(pristine, w)
    res = {}; bad = 0
    for mode in MODES:
        res[("old", mode)] = run_child(scratch, pristine, wt_old, mode, "old")
        res[("new", mode)] = run_child(scratch, pristine, wt_new, mode, "new")
        n, lines = compare_runs(res[("old", mode)], res[("new", mode)])
        print(f"== {old_label} vs {new_label}, mode {mode}: {'IDENTICAL' if not n else 'DIFFERENT (%d)' % n}")
        print("\n".join(lines)); bad += n
    for side in ("old", "new"):      # which flow switches each side actually saw on (file + env), so "switches off" is checkable
        print(f"== flow switches on, {side} side: " + (", ".join(res[(side, MODES[0])].get("flow_on") or []) or "none"))
    rows, summ, md = coverage_table([res[("new", m)] for m in MODES])
    print(f"== coverage of the NEW code: {summ}")
    never = [r for r in rows if r["class"] == "never"]
    print("   never ran: " + (", ".join(f"#{r['idx']}@{r['line']}" for r in never) or "none"))
    if a.report:
        pathlib.Path(a.report).write_text(md, encoding="utf-8"); print("   coverage table written to", a.report)
    if a.prove:
        for mode in MODES:
            again = run_child(scratch, pristine, wt_old, mode, "old2")
            n, lines = compare_runs(res[("old", mode)], again)
            print(f"== PROVE old vs old, mode {mode}: {'IDENTICAL' if not n else 'DIFFERENT (%d)' % n}")
            print("\n".join(lines[:30]))
            if n:
                bad += n
    if a.negative_control:
        hit = [set(sc["hit"]) for sc in res[("old", "raise")]["scenarios"]]
        text = (wt_old / NODE_REL).read_text(encoding="utf-8")
        sw, dr, info = mutate_for_control(text, hit)
        wt_neg = ensure_worktree(scratch, "wt_neg", [], old_label)
        if not (wt_neg / "data").exists():
            restore_data(pristine, wt_neg)
        ctl = {}
        for name, txt, mode in (("swap", sw, "raise"), ("drop", dr, "canned")):
            if txt is None:
                print(f"== NEGATIVE CONTROL {name}: no mutation site found -> harness NOT finished"); bad += 1; continue
            (wt_neg / NODE_REL).write_text(txt, encoding="utf-8")
            r = run_child(scratch, pristine, wt_neg, mode, "neg_" + name)
            n, lines = compare_runs(res[("old", mode)], r)
            ctl[name] = n
            print(f"== NEGATIVE CONTROL {name} ({info.get(name)}), mode {mode}: {'DIFFERENT as required (%d)' % n if n else 'IDENTICAL -> HARNESS FAILED THE CONTROL'}")
            print("\n".join(lines[:8]))
            if not n:
                bad += 1
        (scratch / "negative_control.json").write_text(json.dumps({"info": info, "diffs": ctl}), encoding="utf-8")
    print("RESULT:", "PASS (byte-identical)" if not bad else f"FAIL ({bad} difference(s))")
    sys.exit(1 if bad else 0)


# =============================================================================================== child side (inside a worktree)
def child(a):
    import asyncio, random, logging, sqlite3, io, urllib.request, urllib.error, urllib.parse, time, datetime as _dt
    # worker threads (core.idle_offloop) import pandas/sklearn lazily on a small Windows thread stack and overflow it
    # (rc 0xC00000FD, seen 2026-11-21). Production has them imported long before; do the same, BEFORE the clock is patched.
    import threading
    threading.stack_size(64 * 1024 * 1024)
    for _m in ("numpy", "pandas", "sklearn.utils", "sklearn.metrics.pairwise"):
        try:
            __import__(_m)
        except Exception:
            pass
    SP = pathlib.Path(os.environ["LAGH_SCRATCH"]); WT = SP / os.environ["LAGH_WT"]
    NOW = [1_790_000_000.0]
    _real_time = time.time
    time.time = lambda: NOW[0]
    time.localtime = (lambda _l: (lambda s=None: _l(NOW[0] if s is None else s)))(time.localtime)
    time.gmtime = (lambda _g: (lambda s=None: _g(NOW[0] if s is None else s)))(time.gmtime)
    _sf = time.strftime
    time.strftime = lambda fmt, t=None: _sf(fmt, t if t is not None else time.localtime())

    class FDT(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromtimestamp(NOW[0], tz)

        @classmethod
        def utcnow(cls):
            return cls.utcfromtimestamp(NOW[0])

        @classmethod
        def today(cls):
            return cls.fromtimestamp(NOW[0])
    _dt.datetime = FDT
    import uuid
    uuid.uuid4 = counted_uuid4()     # before any core import, so `from uuid import uuid4` binds it too
    sys.path.insert(0, str(WT / "scripts" / "lag_harness"))
    import _prelude as P                  # imports core FROM WT, asserts _DATA/DB_PATH inside WT, installs the audit hook
    import core
    assert str(pathlib.Path(core.__file__).resolve()).lower().startswith(str(WT).lower()), core.__file__
    assert os.path.normcase(str(WT)) != os.path.normcase(r"C:\Nascence")
    DATA = WT / "data"
    # production code draws from an UNSEEDED numpy generator (core/memory_service.py cue_sim_sample); make every unseeded
    # default_rng() deterministic by a per-process draw counter, so two runs of the same code draw the same numbers.
    import numpy as _np
    _orig_rng = _np.random.default_rng
    _RNGN = [0]

    def _det_rng(seed=None):
        if seed is None:
            _RNGN[0] += 1; seed = 424200 + _RNGN[0]
        return _orig_rng(seed)
    _np.random.default_rng = _det_rng
    from core.schema import CognitiveState
    from core import memory_service
    from core.memory import store
    import core.model_client as MC
    import nodes.inner_monologue_node as M
    for m in (memory_service, store, M, MC):
        assert str(pathlib.Path(m.__file__).resolve()).lower().startswith(str(WT).lower()), m.__file__
    assert str(store.DB_PATH).lower().startswith(str(WT).lower())
    _why = pristine_problem(WT / "data")      # J-5426: say so at once, not 'no such table' after the first scenario
    if _why:
        sys.exit("think_equivalence child: the worktree's data copy is not usable: " + _why)

    try:       # live machine readings (GPU util via nvidia-smi, CPU load) are not code behaviour: pin them (found 2026-11-26:
        import core.exogenous as _ex       # core/pulse_shadow wrote gpu_util into logs/pulse_shadow.jsonl, so HEAD-vs-HEAD differed)
        _ex.read_gpu = lambda: _ex.Reading("gpu", "util 7% temp 40C", {}, True)
        _ex.read_cpu = lambda: _ex.Reading("cpu", "load 5%", {}, True)
    except Exception:
        pass
    try:       # core/store_persist.CoalescedJsonStore throttles saves on the REAL time.monotonic() and flushes late from a Timer
        import core.store_persist as _sp_mod          # thread, so which scenario a state write landed in depended on run speed
        class _TimeShim:                               # (found 2026-11-26: opponent_process_state.json). Give that module a clock that
            _n = [0]                                   # always says "the interval has long passed": every save writes at once, in-line.
            def __getattr__(self, k): return getattr(time, k)
            def monotonic(self):
                _TimeShim._n[0] += 1; return 1e9 + 1000.0 * _TimeShim._n[0]
        _sp_mod.time = _TimeShim()
    except Exception:
        pass
    try:       # core/balance.shares() memoises on time.monotonic() (real wall clock): off, so the result cannot depend on run speed
        import core.balance as _bal
        _bal.SHARES_TTL_S = 0
    except Exception:
        pass
    try:
        store._embed("warm up the embedder on the main thread")
    except Exception:
        pass

    # ---------------------------------------------------------------- stubs
    class _Resp:
        def __init__(s, b): s.b = b
        def read(s): return s.b
        def __enter__(s): return s
        def __exit__(s, *x): return False
    _WIKI = {"photosynthesis", "migration", "magnetoreception", "lighthouse", "tide"}

    def fake_urlopen(req, timeout=None):
        url = getattr(req, "full_url", str(req)); body = getattr(req, "data", None)
        if "/api/chat" in url:
            q = json.loads(body.decode("utf-8"))["messages"][-1]["content"]
            h = hashlib.sha256(q.encode()).hexdigest()[:8]
            return _Resp(json.dumps({"message": {"content": f"Stubbed deep-memory testimony {h} about that question. " * 3}}).encode())
        m = re.search(r"page/summary/(.+)$", url)
        term = urllib.parse.unquote(m.group(1)).lower() if m else ""
        if term in _WIKI:
            return _Resp(json.dumps({"title": term.capitalize(), "extract": f"Stub encyclopedia text on {term}. " * 10}).encode())
        raise urllib.error.HTTPError(url, 404, "stub not found", {}, io.BytesIO(b""))
    urllib.request.urlopen = fake_urlopen

    LLM = {"calls": [], "mode": a.mode, "replies": []}

    class _Stop(Exception):
        pass

    async def fake_call_node_json(urls, sysp, userp, **kw):
        LLM["calls"].append({"sys": sysp, "user": userp, "kw": {k: str(v) for k, v in kw.items()}})
        if LLM["mode"] == "raise":
            raise _Stop("test stub: no model call")
        rep = LLM["replies"]
        i = min(len(LLM["calls"]) - 1, len(rep) - 1)
        return dict(rep[i]) if rep else {"thought": "A quiet thought about the light on the water.", "about": "water", "unresolved": False}

    async def fake_call_node_prose(*x, **k):
        return "A stubbed prose reply about the water and the light."
    for mod in (M, MC):
        setattr(mod, "call_node_json", fake_call_node_json)
    if hasattr(M, "call_node_prose"):
        M.call_node_prose = fake_call_node_prose
    MC.call_node_prose = fake_call_node_prose

    class LogCap(logging.Handler):
        def __init__(s):
            super().__init__(logging.DEBUG); s.rows = []
        def emit(s, rec):
            try:
                s.rows.append(f"{rec.levelname} {rec.name}: {rec.getMessage()}")
            except Exception:
                pass
    LC = LogCap(); logging.getLogger().addHandler(LC); logging.getLogger().setLevel(logging.DEBUG)

    # ---------------------------------------------------------------- normalisers
    ID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-?[0-9a-f]{0,12}|\bt_[0-9a-f]{6}\b|\b(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{8}\b|\b[0-9a-f]{10,32}\b|0x[0-9a-fA-F]+")
    IDB = re.compile(rb"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-?[0-9a-f]{0,12}|\bt_[0-9a-f]{6}\b|\b(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{8}\b|\b[0-9a-f]{10,32}\b")
    MSB = re.compile(rb'("(?:[A-Za-z_]*_)?(?:ms|secs?|seconds|elapsed|latency)(?:_s|_ms)?"\s*:\s*)-?[0-9][0-9.eE+-]*')   # wall-clock timings are not behaviour
    DUR = re.compile(r"\b\d+(\.\d+)?\s?(ms|s)\b|\btook \d+(\.\d+)?|\bin \d+(\.\d+)?\s?s\b")

    WTS = [str(WT), str(WT).replace("\\", "/"), str(WT).replace("\\", "\\\\")]
    TASKN = re.compile(r"Task-\d+")

    def norm(s):
        for w in WTS:
            s = s.replace(w, "<WT>")
        return TASKN.sub("Task-N", DUR.sub("<dur>", ID.sub("<id>", s)))

    def norm_rec(s):      # self state and log lines; NOT prompts, where a line number is something Du reads
        return scrub_text(norm(s))

    def jsonable(x, depth=0):
        try:
            return json.loads(json.dumps(x, default=lambda o: norm(repr(o))[:300], sort_keys=True))
        except Exception:
            return norm(repr(x))[:300]

    CUR = ["x"]
    SKIP = re.compile(r"nascence\.db|embedding_matrix|\.lock$|\.tmp")

    def snap_files():
        out = {}
        for root, dirs, files in os.walk(DATA):
            if os.path.relpath(root, DATA).count(os.sep) >= 2:
                dirs[:] = []
            for f in files:
                if SKIP.search(f):
                    continue
                p = os.path.join(root, f)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                if st.st_size > 120_000_000:
                    continue
                out[os.path.relpath(p, DATA)] = (st.st_size, st.st_mtime_ns)
        return out

    def diff_files(before):
        after = snap_files(); res = {}
        for k, (sz, mt) in after.items():
            b = before.get(k)
            if b is not None and b == (sz, mt):
                continue
            with open(DATA / k, "rb") as f:
                if b is not None and sz > b[0]:
                    f.seek(b[0]); data = f.read(); kind = "appended"
                else:
                    data = f.read(); kind = "new" if b is None else "rewritten"
            data = MSB.sub(rb"\g<1><ms>", IDB.sub(b"<id>", scrub_bytes(data)))
            res[k.replace("\\", "/")] = {"kind": kind, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
            if os.environ.get("THINK_EQ_DUMP"):      # debugging aid: keep the normalised bytes so two runs can be diffed
                dp = pathlib.Path(os.environ["THINK_EQ_DUMP"]) / (CUR[0] + "__" + k.replace("\\", "_").replace("/", "_"))
                dp.parent.mkdir(parents=True, exist_ok=True); dp.write_bytes(data)
        return res

    def db_fingerprint():
        c = sqlite3.connect(str(store.DB_PATH), timeout=60)
        try:
            rows = [r[0] for r in c.execute("SELECT content FROM memory_fragments ORDER BY timestamp, content")]
        finally:
            c.close()
        return {"n": len(rows), "sha256": hashlib.sha256("\n".join(rows).encode("utf-8", "replace")).hexdigest()}

    # ---------------------------------------------------------------- coverage (settrace over _think's own code only)
    TARGET = M.InnerMonologueNode._think.__code__
    HIT = set()
    HIT_S = set()      # lines hit in the CURRENT scenario only (the negative control needs two parts that fire in one scenario)

    def local_tr(frame, event, arg):
        if event == "line":
            HIT.add(frame.f_lineno); HIT_S.add(frame.f_lineno)
        return local_tr

    def global_tr(frame, event, arg):
        return local_tr if frame.f_code is TARGET else None

    import ast
    src = pathlib.Path(M.__file__).read_text(encoding="utf-8")
    tree = ast.parse(src)
    think_node = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef) and n.name == "_think")
    src_lines = src.split("\n")

    def stmt_lines(node):
        ls = set()
        for n in ast.walk(node):
            if isinstance(n, ast.stmt) and not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                ls.add(n.lineno)
        return sorted(ls)

    def gates_of(node):
        g = []
        for n in ast.walk(node):
            if isinstance(n, ast.If) and n.body:
                g.append([n.lineno, n.body[0].lineno, max(getattr(x, "end_lineno", x.lineno) for x in n.body)])
        return g
    BLOCKS = []
    for i, s in enumerate(think_node.body):
        BLOCKS.append({"idx": i, "lineno": s.lineno, "end": s.end_lineno, "kind": type(s).__name__, "head": src_lines[s.lineno - 1].strip(),
                       "lines": stmt_lines(s), "gates": gates_of(s)})

    # ---------------------------------------------------------------- scenarios
    import importlib

    def patch(mod, attr, val):
        return (mod, attr, val)

    def true(*x, **k): return True
    def zero(*x, **k): return 0.0

    LONGQ = "How do migrating birds navigate across oceans without landmarks?"
    CAN = {"thought": "The water keeps its own counsel tonight and I listen to it.", "about": "water", "unresolved": False,
           "intention": "", "act": {"kind": "none", "object": ""}}
    SCEN = [
        dict(name="quiet", adv=400),
        dict(name="study_directive", adv=400, patches=[("core.school", "is_school_time", true)]),
        dict(name="study_music", adv=400, patches=[("core.school", "is_school_time", true), ("core.school", "current_subject", lambda *a, **k: "music")]),
        dict(name="study_nature", adv=400, patches=[("core.school", "is_school_time", true), ("core.school", "current_subject", lambda *a, **k: "nature")]),
        dict(name="curiosity_ask", adv=400, state=lambda st: setattr(st, "background_curiosities", [LONGQ])),
        dict(name="founder_recall", adv=4000, state=lambda st: setattr(st, "background_curiosities", ["What did Travis tell me about the lighthouse and the long walk home?"]),
             node=lambda n: setattr(n, "_train_thread", "the lighthouse and what Travis said about the long walk")),
        dict(name="goal_offer", adv=400, patches=[("core.goal_offer", "live_offer", lambda *a, **k: {"arm": "offer", "pc": {"text": "I want to understand tides properly", "id": "g1"}})]),
        dict(name="reread_hint", adv=40000, patches=[("random", "random", zero), ("core.book_selection", "suggest_reread", lambda *a, **k: {"title": "The Lighthouse Keeper", "reason": "it stayed with you"} if False else None)]),
        dict(name="mid_train", adv=40, node=lambda n: (setattr(n, "_train_len", 3), setattr(n, "_train_kind", "thought"),
                                                         setattr(n, "_train_thread", "whether the tide remembers the shore"),
                                                         setattr(n, "_train_state", "he is turning the tide over"))),
        dict(name="sleepy", adv=400, node=lambda n: setattr(n, "_thoughts_since_sleep", 900),
             state=lambda st: setattr(getattr(st, "affect", None), "arousal", 0.0) if getattr(st, "affect", None) else None),
        dict(name="redirect_outward", adv=400, node=lambda n: setattr(n, "_bored_streak", max(getattr(M, "REDIRECT_THRESHOLD", 3), 3) + 1)),
        dict(name="bored_deep", adv=400, node=lambda n: setattr(n, "_bored_streak", 12),
             patches=[("core.boredom", "felt_tier", lambda *a, **k: "sick")]),
        dict(name="hard_feeling", adv=900, patches=[("core.mood", "current_valence", lambda *a, **k: -0.9)]),
        dict(name="wandering_conv", adv=400, state=lambda st: setattr(st, "conversation_history", [{"role": "user", "content": "Do you remember the shore?", "ts": NOW[0] - 30}, {"role": "assistant", "content": "I do.", "ts": NOW[0] - 20}])),
    ]
    CANNED = {
        "quiet": [CAN],
        "curiosity_ask": [dict(CAN, thought="How do birds find the way, I wonder; it is the light and the field.", unresolved=True, about="birds", intention="to read about magnetoreception")],
        "mid_train": [dict(CAN, state="he turned the tide over and found the shore", thought="The tide remembers the shore in the shape of the sand.")],
        "study_directive": [dict(CAN, intention="open the book", thought="I will open the book and read it tonight.")],
        "goal_offer": [dict(CAN, set_down="I put the goal down for now", thought="Tides are patient and I could be too.")],
        "redirect_outward": [dict(CAN, thought="I will go down to the shore and look at the water.", intention="walk down to the shore")],
    }

    def mk_node():
        node = M.InnerMonologueNode()
        node._census_state = None; node._current_gap = 120.0; node._bored_streak = 0
        node._last_math_session_ts = 0.0; node._last_wake_ts = NOW[0]
        return node

    async def run_all():
        P._NET["block"] = True
        results = []
        sys.settrace(None)
        for si, sc in enumerate(SCEN):
            CUR[0] = sc["name"]
            if a.only and sc["name"] not in a.only.split(","):
                NOW[0] += sc.get("adv", 400); continue
            LC.rows.clear(); LLM["calls"].clear(); LLM["replies"] = CANNED.get(sc["name"], [CAN])
            NOW[0] += sc.get("adv", 400); random.seed(9000 + si)
            saved = []
            err = None; node = None
            before = snap_files(); HIT_S.clear()
            try:
                for modname, attr, val in sc.get("patches", []):
                    try:
                        mod = importlib.import_module(modname)
                    except Exception:
                        continue
                    saved.append((mod, attr, getattr(mod, attr, None), hasattr(mod, attr))); setattr(mod, attr, val)
                node = mk_node()
                st = CognitiveState(spirit_name="Du", axiom="J-4424 equivalence harness")
                for hook, tgt in ((sc.get("node"), node), (sc.get("state"), st)):
                    if hook:
                        hook(tgt)
                sys.settrace(global_tr)
                try:
                    await node._think(st)
                finally:
                    sys.settrace(None)
            except BaseException as e:      # a scenario error is recorded as data (the two sides must fail identically)
                err = type(e).__name__ + ": " + norm(str(e))[:200]
                if isinstance(e, (KeyboardInterrupt, SystemExit)):
                    raise
            finally:
                pass      # scenario patches are restored AFTER the drain below: a background worker (euclidean_recall shadow,
                          # 2026-11-26) read core.mood.current_valence either patched or restored, depending on thread timing
            # drain: a scenario's stray background tasks (scan_shadow etc.) would otherwise run during the NEXT scenario and
            # race its random draws. Cancel them and let any worker thread they started finish, on both sides alike.
            _cur = asyncio.current_task()
            _rest = [t for t in asyncio.all_tasks() if t is not _cur]
            for t in _rest:
                t.cancel()
            await asyncio.gather(*_rest, return_exceptions=True)
            await asyncio.sleep(1.0)
            for mod, attr, old, had in saved:
                if had:
                    setattr(mod, attr, old)
                else:
                    try: delattr(mod, attr)
                    except Exception: pass
            snapshot = {}
            if node is not None:
                for k, v in sorted(vars(node).items()):
                    _jv = norm_rec(json.dumps(jsonable(v), sort_keys=True))  # ids (t_xxxxxx, uuids) are random per run: normalised
                    snapshot[k] = hashlib.sha256(_jv.encode()).hexdigest()[:12] + " " + _jv[:80]
            calls = LLM["calls"]
            main = next((c for c in calls if c["kw"].get("temperature") in ("0.8", "0.75")), calls[0] if calls else None)
            results.append({"name": sc["name"], "sys": norm(main["sys"]) if main else None, "user": norm(main["user"]) if main else None,
                            "llm_calls": [{"n_sys": len(c["sys"]), "n_user": len(c["user"]), "kw": c["kw"], "user_sha": hashlib.sha256(norm(c["user"]).encode()).hexdigest()[:12], "sys_sha": hashlib.sha256(norm(c["sys"]).encode()).hexdigest()[:12]} for c in calls],
                            "hit": sorted(HIT_S), "self": snapshot, "files": diff_files(before), "db": db_fingerprint(), "log": [norm_rec(r) for r in LC.rows], "error": err})
            print(f"  [{a.mode}] {sc['name']}: llm_calls={len(calls)} files={len(results[-1]['files'])} log={len(LC.rows)} err={err}", flush=True)
        return results

    results = asyncio.run(run_all())
    flow_on = []
    try:       # report only (not compared): the flow switches this side's code saw on, from its data copy's file and the env
        import core.flow_switch as _fs
        _fs._reset_cache()
        flow_on = sorted(k for k in _fs.all_switches() if _fs.on(k))
    except Exception:
        flow_on = ["<core.flow_switch not readable>"]
    out = {"mode": a.mode, "flow_on": flow_on, "scenarios": results, "db": db_fingerprint(), "hit_lines": sorted(HIT), "blocks": BLOCKS,
           "node_sha": hashlib.sha256(src.encode()).hexdigest()[:12], "core_file": core.__file__}
    pathlib.Path(a.out).write_text(json.dumps(out), encoding="utf-8")


# =============================================================================================== main
def main():
    try:
        sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("edit", help="HEAD vs working tree, one command")
    e.add_argument("--scratch"); e.add_argument("--data-from"); e.add_argument("--paths", nargs="*"); e.add_argument("--prove", action="store_true")
    e.add_argument("--negative-control", action="store_true"); e.add_argument("--report")
    e.add_argument("--old-rev", help="commit for the old side (default HEAD)")
    e.add_argument("--new-rev", help="commit for the new side, as committed, no working-tree overlay (default: old rev + overlay)")
    c = sub.add_parser("compare"); c.add_argument("a"); c.add_argument("b")
    ch = sub.add_parser("child"); ch.add_argument("--mode", choices=MODES, required=True); ch.add_argument("--out", required=True); ch.add_argument("--only")
    a = ap.parse_args()
    if a.cmd == "edit":
        cmd_edit(a)
    elif a.cmd == "compare":
        n, lines = compare_runs(_load(a.a), _load(a.b)); print("IDENTICAL" if not n else "DIFFERENT"); print("\n".join(lines)); sys.exit(1 if n else 0)
    else:
        child(a)


if __name__ == "__main__":
    main()
