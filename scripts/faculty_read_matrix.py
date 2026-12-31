"""faculty_read_matrix.py -- J-6608: which faculty reads what another faculty writes.

Integration wave 10 (GPT review 2026-12-25: "the faculties do not read each other"). This is the instrument for choosing
wave 11: a writer-without-reader census over the data files and SQL tables that core/ and nodes/ touch.

What it does (AST only, over core/ and nodes/; nothing is imported or run, no model is called):
  1. Every expression that evaluates to a data path (a string ending .jsonl .json .db .txt .md .log .npy .npz .csv ...)
     is resolved through module constants, imports, self.attributes, Path / os.path.join arithmetic, small path-builder
     functions and function parameters.  The store key is the path below data/ (other repo files: "<repo>/...").
  2. Each use is classed: read (open r, read_text, np.load, a glob listing ...), write (open a/w, write_text, os.replace target,
     unlink ...), stat (exists / getsize only), dbopen (sqlite3.connect), or unknown.  A path handed to a helper is
     followed into the helper's parameter (and on through helpers that call helpers); only if the helper cannot be
     resolved is its NAME used (read_/load_ -> read, append_/write_/save_ -> write), and that evidence is graded lower.
  3. SQL tables: any table with a CREATE TABLE in core/ or nodes/ is a store "sql:<table>"; INSERT / UPDATE / DELETE /
     REPLACE are writes, FROM / JOIN are reads.
  4. Each module is put in a faculty by FACULTY_RULES below (first match wins; the rest are "infrastructure and cycle").
     The module -> faculty table is written out so a wrong row can be seen and overridden (--faculty-map FILE.json).

Outputs (the only things it writes):
  <out-dir>/faculty_read_matrix.json     every store: writers, readers, stat-only users, unknown uses, evidence grade
  <out-dir>/module_faculty.tsv           the module -> faculty table used
  <report>                               markdown: the matrix, and the stores with a writer and no reader

READ-ONLY on everything else.  --live-data only stats files (exists, size, mtime) so a dead store can be told from a
growing one; it opens nothing.  --offline-dirs (default scripts hud) is a plain text search for the store's file name, so
a log that only an offline reader script reads is told apart from one nothing reads.

Limits (the rule binds where the tool is silent): a path built from a value the AST cannot follow (a dict lookup by
runtime key, a config file, getattr) is missed or lands in "unknown use"; a store read back only through sqlite or a
vector index under another name is not joined; reading a store is not the same as its content reaching a prompt.

  python scripts/faculty_read_matrix.py --out-dir docs/reviews/J-6608_data --report docs/reviews/faculty_read_matrix_J-6608_2026-12-26.md --live-data C:/Nascence/data
  python scripts/faculty_read_matrix.py --root <tree> --out-dir <tmp>          (no report, prints the summary)
"""
from __future__ import annotations

import argparse
import ast
import collections
import datetime as _dt
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
sys.setrecursionlimit(20000)

SCAN_DIRS = ("core", "nodes")
DATA_EXT = r"(?:jsonl|json|db|sqlite|sqlite3|txt|log|md|csv|tsv|npy|npz|pkl|pickle|yaml|yml|faiss|bin|parquet|wav|png|jpg)"
_STORE_RX = re.compile(r"^[^\s]*\." + DATA_EXT + r"$", re.I)
_TOK_RX = re.compile("\x00[^\x00]*\x00")
MAX_ALT = 8

# ---------------------------------------------------------------- faculties
FACULTIES = ["memory", "affect", "senses", "hands and world", "goals and pursuits", "reflection", "dreams", "social",
             "school", "self-model"]
INFRA = "infrastructure and cycle"
# first match wins; matched against the repo-relative module path without .py (e.g. "core/memory/store")
FACULTY_RULES = [
    ("dreams", r"dream|/night|sleep_|drowsy|achieved_night|rewarm|wake_stall|sleep_dream"),
    ("school", r"school|teacher|math_|music_drill|essay_|drill_|lesson|/book_|/reading|library_hand|scholar|encyclopedia|"
               r"grounded_learning|guidance_|drawing_grade|work_grade|marked_work|ground_grade|tested_competence|stick_test|"
               r"nature_study|symbolic_reading|sentence_reader|sentence_veto|/study$|study_note"),
    ("social", r"peer|letter|companion|social|/cat($|_)|visitor|/told|conversation|common_ground|farewell|wrist_|"
               r"care_package|speech_function|speech_timing|reply_|objection_answer|challenge_return|voice_node|expression|"
               r"real_voice|phrasing|ask_back|travis_said|give_back"),
    ("self-model", r"self_|identity|mineness|competence|psyche|becoming|axiom|/profile|self_model|take_du_knows|"
                   r"take_reads_state|/t4_|attention_schema|voice_fidelity|first_person|own_musing|own_act|weakness_prior"),
    ("senses", r"sensorium|real_ear|real_sight|real_vad|image_eye|image_engine|audio_features|listening|soundscape|sound_|"
               r"/smell|/light|percept|perception_node|look_|second_look|source_sight|room_screen|thermal|somatic|/heard|"
               r"observation|salience_node|attention_no_pass|sighting|noticing|ingress_|like_scan"),
    ("affect", r"affect|emotion|mood|arousal|boredom|homeostasis|satisfaction|valence|opponent_process|affections|"
               r"/balance|modulation_field|stream_drive|loop_metabolism|climate_cup"),
    ("goals and pursuits", r"goal|pursuit|intentions|commitment|concerns|curiosity|interests|frontier|done_when|closure|"
                           r"task_|urgency|wager|promised|follow_|follows_|literal_will|stand_|lingering_question|"
                           r"deep_memory_question|author_ready"),
    ("memory", r"core/memory/|memory|recall|episodic|consolidation|librarian|curator|refinery|chapter|journal|assoc|gist|"
               r"symbol|theme_|epoch|provenance|source_record|source_model|noted_insight|ghost_tuples|experienced_tuple|"
               r"retrieval|skill_|cycle_fragment|keepsakes|deep_memory|readback"),
    ("hands and world", r"hands|_hand$|actions|affordances|locomotion|move_attempt|deed|enactments|errand|garden|shore|"
                        r"wood_|/life|world_|weather|/sky|heavens|tide|climate_engine|spatial|inventory|provisions|supply|"
                        r"object_|fieldcraft|procedures|present_act|sitting|wandering|nest_|plant_|creation_facts|"
                        r"exogenous|doing|moon_rollup|solstice_rollup|wood$"),
    ("reflection", r"reflection|critic|meta_awareness|inner_monologue|idle_|self_interrogation|deliberat|contradiction|"
                   r"belief|doubt|retraction|tension|conflict|composition|condensed_thought|monoculture|"
                   r"topic_perseveration|judge|watershed|emissary|left_lane|lane2|prediction_error|error_pathway|"
                   r"unified_inference|epistemic|hedge|narrative_quality|subconscious|thought"),
]


def faculty_of(rel_noext: str, override: dict) -> str:
    if rel_noext in override:
        return override[rel_noext]
    s = "/" + rel_noext
    for fac, rx in FACULTY_RULES:
        if re.search(rx, s):
            return fac
    return INFRA


# ---------------------------------------------------------------- op tables
OPEN_FUNCS = {"open", "io.open", "codecs.open", "gzip.open", "bz2.open", "lzma.open"}
READ_FUNCS = {"np.load", "numpy.load", "np.loadtxt", "np.genfromtxt", "pd.read_csv", "pd.read_json", "pd.read_parquet",
              "linecache.getline", "linecache.getlines", "fileinput.input", "wave.open", "Image.open", "glob.glob",
              "os.listdir", "os.scandir"}
WRITE_FUNCS = {"np.save", "numpy.save", "np.savez", "np.savez_compressed", "np.savetxt", "os.remove", "os.unlink",
               "os.truncate", "logging.FileHandler", "RotatingFileHandler", "logging.handlers.RotatingFileHandler",
               "FileHandler"}
STAT_FUNCS = {"os.path.exists", "os.path.isfile", "os.path.getsize", "os.path.getmtime", "os.path.getctime", "os.stat",
              "os.path.isdir", "os.makedirs", "os.path.lexists", "os.access"}
MOVE_FUNCS = {"os.replace", "os.rename", "shutil.move"}
COPY_FUNCS = {"shutil.copy", "shutil.copy2", "shutil.copyfile"}
DB_FUNCS = {"sqlite3.connect", "sqlite3.Connection", "aiosqlite.connect"}
NEUTRAL_FUNCS = {"print", "str", "repr", "len", "isinstance", "format", "type", "id", "hash", "bool", "sorted", "list",
                 "tuple", "set", "dict", "max", "min", "any", "all"}
GENERIC_METHODS = {"write", "writelines", "read", "append", "extend", "add", "put", "get", "update", "count", "format",
                   "join", "split", "setdefault", "pop", "remove", "discard", "index", "insert", "send", "encode"}
GENERIC_FUNCS = {"json.dump", "json.dumps", "json.loads", "json.load", "pickle.dump", "pickle.load", "hashlib.sha256",
                 "hashlib.md5", "hashlib.sha1"}
LOG_METHODS = {"debug", "info", "warning", "warn", "error", "exception", "critical", "log"}
READ_METHODS = {"read_text", "read_bytes", "iterdir", "glob", "rglob"}
WRITE_METHODS = {"write_text", "write_bytes", "unlink", "touch", "rename", "replace"}
STAT_METHODS = {"exists", "is_file", "is_dir", "stat", "mkdir", "lstat", "samefile", "relative_to", "is_absolute",
                "startswith", "endswith", "lower", "upper", "split", "rsplit"}
PATH_PASS_METHODS = {"resolve", "absolute", "expanduser", "as_posix", "__fspath__", "strip", "__str__"}
PATH_PASS_FUNCS = {"str", "os.fspath", "os.path.abspath", "os.path.normpath", "os.path.realpath", "os.path.expanduser",
                   "os.path.normcase"}
PATH_JOIN_FUNCS = {"Path", "pathlib.Path", "PurePath", "pathlib.PurePath", "WindowsPath", "PosixPath", "os.path.join",
                   "PurePosixPath", "PureWindowsPath"}
_NAME_READ = re.compile(r"(read|load|tail|iter_|parse|scan|fetch|lines|rows|count|recent|latest|last_)", re.I)
_NAME_WRITE = re.compile(r"(append|write|save|dump|record|persist|emit|atomic|store_|log_|_log$|put_|rotate|prune|trim)", re.I)

_SQL_RX = re.compile(
    r"\b(INSERT\s+(?:OR\s+\w+\s+)?INTO|REPLACE\s+INTO|UPDATE(?:\s+OR\s+\w+)?|DELETE\s+FROM|FROM|JOIN|"
    r"CREATE\s+(?:VIRTUAL\s+)?TABLE(?:\s+IF\s+NOT\s+EXISTS)?|ALTER\s+TABLE)\s+[\"'`\[]?([A-Za-z_][A-Za-z0-9_]*)", re.I)


def dotted(n):
    if isinstance(n, ast.Name):
        return n.id
    if isinstance(n, ast.Attribute):
        b = dotted(n.value)
        return (b + "." + n.attr) if b else None
    return None


def _dirname(s: str) -> str:
    s = s.rstrip("/")
    return s.rsplit("/", 1)[0] if "/" in s else ""


def _join(a: str, b: str) -> str:
    if not a:
        return b
    if not b:
        return a
    if b.startswith("/") or re.match(r"^[A-Za-z]:", b) or b.startswith("<R>"):
        return b
    return a.rstrip("/") + "/" + b


class Mod:
    def __init__(self, name, rel, tree):
        self.name, self.rel, self.tree = name, rel, tree
        self.parent, self.scope, self.fparent, self.fclass = {}, {}, {}, {}
        self.binds = collections.defaultdict(list)          # module-level name -> [value nodes]
        self.fbinds = collections.defaultdict(lambda: collections.defaultdict(list))   # id(func) -> name -> [(value)]
        self.attr_binds = collections.defaultdict(list)     # self.x / class-level x -> [(value node)]
        self.params = {}                                    # id(func) -> {pname: (index, default node or None)}
        self.top_funcs, self.classes, self.methods = {}, {}, {}
        self.any_funcs = collections.defaultdict(list)
        self.mod_alias, self.sym_import = {}, {}
        self.qual = {}


class Census:
    def __init__(self, root: Path, scan_dirs=SCAN_DIRS):
        self.root = root
        self.mods = {}
        self.syntax_errors = []
        for d in scan_dirs:
            base = root / d
            if not base.is_dir():
                continue
            for p in sorted(base.rglob("*.py")):
                if "__pycache__" in p.parts:
                    continue
                rel = p.relative_to(root).as_posix()
                name = rel[:-3].replace("/", ".")
                if name.endswith(".__init__"):
                    name = name[:-9]
                try:
                    tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
                except SyntaxError:
                    self.syntax_errors.append(rel)
                    continue
                self.mods[name] = Mod(name, rel, tree)
        for m in self.mods.values():
            self._index(m)
        self._memo, self._active, self._gmemo = {}, set(), {}
        self._cut = 0          # counts recursion-guard hits; a result computed across one is not memoised
        self.events = []       # (kind, raw, op, grade, mod, func, line)
        self.flows = []        # (raw, token, mod, func, line)
        self.sql = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(set)))
        self.sql_created = set()

    # ------------------------------------------------------------ indexing
    def _index(self, m: Mod):
        def bind(t, v, func, ctx, is_iter=False):
            if is_iter and isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and not v.args:
                if v.func.attr == "items" and isinstance(t, (ast.Tuple, ast.List)) and len(t.elts) == 2:
                    return bind(t.elts[1], v.func.value, func, ctx)
                if v.func.attr == "values":
                    return bind(t, v.func.value, func, ctx)
            if is_iter and isinstance(t, (ast.Tuple, ast.List)) and isinstance(v, (ast.Tuple, ast.List)) and v.elts \
                    and all(isinstance(e, (ast.Tuple, ast.List)) and len(e.elts) == len(t.elts) for e in v.elts):
                for i, tt in enumerate(t.elts):          # for a, b in ((a1, b1), (a2, b2)): bind by position
                    bind(tt, ast.Tuple(elts=[e.elts[i] for e in v.elts], ctx=ast.Load()), func, ctx)
                return
            if is_iter and isinstance(t, (ast.Tuple, ast.List)):
                return
            if isinstance(t, ast.Name):
                if ctx == "func":
                    m.fbinds[id(func)][t.id].append(v)
                elif ctx == "class":
                    m.attr_binds[t.id].append(v)
                else:
                    m.binds[t.id].append(v)
            elif isinstance(t, (ast.Tuple, ast.List)) and isinstance(v, (ast.Tuple, ast.List)) and len(t.elts) == len(v.elts):
                for a, b in zip(t.elts, v.elts):
                    bind(a, b, func, ctx)
            elif isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id in ("self", "cls"):
                m.attr_binds[t.attr].append(v)

        def rec(node, func, cls, ctx):
            for ch in ast.iter_child_nodes(node):
                m.parent[id(ch)] = node
                m.scope[id(ch)] = func
                if isinstance(ch, ast.Assign):
                    for t in ch.targets:
                        bind(t, ch.value, func, ctx)
                elif isinstance(ch, ast.AnnAssign) and ch.value is not None:
                    bind(ch.target, ch.value, func, ctx)
                elif isinstance(ch, ast.NamedExpr):
                    bind(ch.target, ch.value, func, "func" if func is not None else "module")
                elif isinstance(ch, (ast.For, ast.AsyncFor)):
                    bind(ch.target, ch.iter, func, ctx, True)
                elif isinstance(ch, ast.comprehension):
                    bind(ch.target, ch.iter, func, "func" if func is not None else "module", True)
                elif isinstance(ch, (ast.Import, ast.ImportFrom)):
                    self._imports(m, ch)
                if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                    m.fparent[id(ch)] = func
                    m.fclass[id(ch)] = cls
                    nm = getattr(ch, "name", "<lambda>")
                    m.qual[id(ch)] = ((cls.name + ".") if cls is not None else "") + nm + "@" + str(ch.lineno)
                    a = ch.args
                    plist = list(a.posonlyargs) + list(a.args)
                    defaults = [None] * (len(plist) - len(a.defaults)) + list(a.defaults)
                    pm = {}
                    for i, (p, d) in enumerate(zip(plist, defaults)):
                        pm[p.arg] = (i, d)
                    for p, d in zip(a.kwonlyargs, a.kw_defaults):
                        pm[p.arg] = (None, d)
                    m.params[id(ch)] = pm
                    if nm != "<lambda>":
                        m.any_funcs[nm].append(ch)
                        if ctx == "module" and func is None:
                            m.top_funcs.setdefault(nm, ch)
                        elif ctx == "class" and cls is not None:
                            m.methods[(cls.name, nm)] = ch
                    rec(ch, ch, cls, "func")
                elif isinstance(ch, ast.ClassDef):
                    if func is None:
                        m.classes.setdefault(ch.name, ch)
                    rec(ch, func, ch, "class")
                else:
                    rec(ch, func, cls, ctx)

        rec(m.tree, None, None, "module")

    def _imports(self, m: Mod, node):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name in self.mods or a.name.split(".")[0] in ("core", "nodes"):
                    m.mod_alias[a.asname or a.name] = a.name
        else:
            base = node.module or ""
            if node.level:
                pkg = m.name.split(".")
                if not m.rel.endswith("__init__.py"):
                    pkg = pkg[:-1]
                pkg = pkg[:len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                base = ".".join(pkg + ([base] if base else []))
            for a in node.names:
                full = base + "." + a.name if base else a.name
                if full in self.mods:
                    m.mod_alias[a.asname or a.name] = full
                elif base in self.mods:
                    m.sym_import[a.asname or a.name] = (base, a.name)

    # ------------------------------------------------------------ evaluation
    def token(self, m: Mod, func, pname):
        return "\x00%s|%s|%s\x00" % (m.name, m.qual[id(func)], pname)

    def ev_global(self, modname, name):
        key = (modname, name)
        if key in self._gmemo:
            return self._gmemo[key]
        if ("g",) + key in self._active:
            self._cut += 1
            return []
        m = self.mods.get(modname)
        if m is None:
            return []
        self._active.add(("g",) + key)
        out, cut0 = [], self._cut
        try:
            if name in m.binds:
                for v in m.binds[name]:
                    out += self.ev(v, m)
            elif name in m.sym_import:
                out = self.ev_global(*m.sym_import[name])
            elif name in m.mod_alias:
                out = []
        finally:
            self._active.discard(("g",) + key)
        out = _uniq(out)
        if self._cut == cut0:
            self._gmemo[key] = out
        return out

    def ev_name(self, name, m: Mod, func):
        if name == "__file__":
            return ["<R>/" + m.rel]
        f = func
        while f is not None:
            key = ("n", id(f), name)
            pm = m.params.get(id(f), {})
            if name in pm or name in m.fbinds.get(id(f), {}):
                if key in self._memo:
                    return self._memo[key]
                if key in self._active:
                    self._cut += 1
                    return []
                self._active.add(key)
                out, cut0 = [], self._cut
                try:
                    if name in pm:
                        out.append(self.token(m, f, name))
                        if pm[name][1] is not None:
                            out += self.ev(pm[name][1], m)
                    for v in m.fbinds.get(id(f), {}).get(name, []):
                        out += self.ev(v, m)
                finally:
                    self._active.discard(key)
                out = _uniq(out)
                if self._cut == cut0:
                    self._memo[key] = out
                return out
            f = m.fparent.get(id(f))
        return self.ev_global(m.name, name)

    def ev_attr_bind(self, m: Mod, attr):
        key = ("a", m.name, attr)
        if key in self._memo:
            return self._memo[key]
        if key in self._active:
            self._cut += 1
            return []
        self._active.add(key)
        out, cut0 = [], self._cut
        try:
            for v in m.attr_binds.get(attr, []):
                out += self.ev(v, m)
        finally:
            self._active.discard(key)
        out = _uniq(out)
        if self._cut == cut0:
            self._memo[key] = out
        return out

    def resolve_callee(self, call, m: Mod):
        """-> (mod, funcdef, shift) or None. shift = 1 when the first parameter (self/cls) is implicit."""
        f = call.func
        if isinstance(f, ast.Name):
            nm = f.id
            scope = m.scope.get(id(call))
            # nested def in an enclosing function
            for cand in m.any_funcs.get(nm, []):
                fp = m.fparent.get(id(cand))
                s = scope
                while s is not None:
                    if fp is s:
                        return (m, cand, 0)
                    s = m.fparent.get(id(s))
            if nm in m.top_funcs:
                return (m, m.top_funcs[nm], 0)
            if nm in m.classes and (nm, "__init__") in m.methods:
                return (m, m.methods[(nm, "__init__")], 1)
            if nm in m.sym_import:
                seen = set()
                mod2, n2 = m.sym_import[nm]
                while (mod2, n2) not in seen:
                    seen.add((mod2, n2))
                    m2 = self.mods.get(mod2)
                    if m2 is None:
                        return None
                    if n2 in m2.top_funcs:
                        return (m2, m2.top_funcs[n2], 0)
                    if n2 in m2.classes and (n2, "__init__") in m2.methods:
                        return (m2, m2.methods[(n2, "__init__")], 1)
                    if n2 in m2.sym_import:
                        mod2, n2 = m2.sym_import[n2]
                    else:
                        return None
            return None
        if isinstance(f, ast.Attribute):
            base = dotted(f.value)
            if base in ("self", "cls"):
                scope = m.scope.get(id(call))
                cls = m.fclass.get(id(scope)) if scope is not None else None
                if cls is not None and (cls.name, f.attr) in m.methods:
                    return (m, m.methods[(cls.name, f.attr)], 1)
                cands = [v for (c, n), v in m.methods.items() if n == f.attr]
                if len(cands) == 1:
                    return (m, cands[0], 1)
                return None
            target = m.mod_alias.get(base) if base else None
            if target is None and base in self.mods:
                target = base
            if target is None and base and base in m.sym_import:
                # from core import x  (x is a module that was not found as one) -- nothing to resolve
                return None
            if target and target in self.mods:
                m2 = self.mods[target]
                if f.attr in m2.top_funcs:
                    return (m2, m2.top_funcs[f.attr], 0)
                if f.attr in m2.classes and (f.attr, "__init__") in m2.methods:
                    return (m2, m2.methods[(f.attr, "__init__")], 1)
                if f.attr in m2.sym_import:
                    mod3, n3 = m2.sym_import[f.attr]
                    m3 = self.mods.get(mod3)
                    if m3 is not None and n3 in m3.top_funcs:
                        return (m3, m3.top_funcs[n3], 0)
            if base in m.classes and (base, f.attr) in m.methods:
                return (m, m.methods[(base, f.attr)], 1)
        return None

    def param_for_arg(self, m2: Mod, fdef, shift, idx, kw):
        pm = m2.params.get(id(fdef), {})
        if kw is not None:
            return kw if kw in pm else None
        for name, (i, _d) in pm.items():
            if i is not None and i == idx + shift:
                return name
        return None

    def ev(self, node, m: Mod):
        k = id(node)
        if k in self._memo:
            return self._memo[k]
        if k in self._active:
            self._cut += 1
            return []
        self._active.add(k)
        cut0 = self._cut
        try:
            out = _uniq(self._ev(node, m))[:MAX_ALT]
        finally:
            self._active.discard(k)
        if self._cut == cut0:
            self._memo[k] = out
        return out

    def _ev(self, node, m: Mod):
        if isinstance(node, ast.Constant):
            v = node.value
            if isinstance(v, str) and len(v) <= 200 and "\n" not in v:
                return [v.replace("\\", "/")]
            return []
        if isinstance(node, ast.Name):
            if not isinstance(node.ctx, ast.Load):
                return []
            return self.ev_name(node.id, m, m.scope.get(id(node)))
        if isinstance(node, ast.JoinedStr):
            alts = [""]
            for part in node.values:
                if isinstance(part, ast.Constant) and isinstance(part.value, str):
                    alts = [a + part.value.replace("\\", "/") for a in alts]
                else:
                    sub = self.ev(part.value, m) if isinstance(part, ast.FormattedValue) else []
                    sub = [s for s in sub if "." not in s.rsplit("/", 1)[-1] or "\x00" in s][:2] or ["{}"]
                    alts = [a + s for a in alts for s in sub][:MAX_ALT]
            return alts
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Div):
                L, R = self.ev(node.left, m), self.ev(node.right, m)
                if not L and not R:
                    return []
                L, R = (L or ["?"]), (R or ["{}"])
                return [_join(a, b) for a in L for b in R][:MAX_ALT]
            if isinstance(node.op, ast.Add):
                L, R = self.ev(node.left, m), self.ev(node.right, m)
                if L and R:
                    return [a + b for a in L for b in R][:MAX_ALT]
                if L and isinstance(node.left, (ast.Constant, ast.JoinedStr, ast.BinOp, ast.Call, ast.Name, ast.Attribute)):
                    return [a + "{}" for a in L if "/" in a or "\x00" in a]
                return []
            if isinstance(node.op, ast.Mod):
                L = self.ev(node.left, m)
                return [re.sub(r"%[sdr]", "{}", a) for a in L if "%" in a]
            return []
        if isinstance(node, ast.Attribute):
            if not isinstance(node.ctx, ast.Load):
                return []
            base = dotted(node.value)
            if base is not None:
                target = m.mod_alias.get(base) or (base if base in self.mods else None)
                if target:
                    return self.ev_global(target, node.attr)
                if base in ("self", "cls") or base in m.classes:
                    return self.ev_attr_bind(m, node.attr)
            if node.attr == "parent":
                return [_dirname(s) for s in self.ev(node.value, m)]
            if node.attr == "parents":
                return [_dirname(s) for s in self.ev(node.value, m)]
            return []
        if isinstance(node, ast.Subscript):
            if isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
                picked = self._dict_pick(node.value, node.slice.value, m)
                if picked is not None:
                    return picked
            v = self.ev(node.value, m)
            if isinstance(node.value, ast.Attribute) and node.value.attr == "parents":
                idx = node.slice.value if isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, int) else 0
                for _ in range(idx):
                    v = [_dirname(s) for s in v]
            return v
        if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
            out = []
            for e in node.elts:
                out += self.ev(e, m)
            return out
        if isinstance(node, ast.Dict):
            out = []
            for e in node.values:
                if e is not None:
                    out += self.ev(e, m)
            return out
        if isinstance(node, ast.IfExp):
            return self.ev(node.body, m) + self.ev(node.orelse, m)
        if isinstance(node, ast.BoolOp):
            out = []
            for e in node.values:
                out += self.ev(e, m)
            return out
        if isinstance(node, (ast.Starred, ast.NamedExpr, ast.Await)):
            return self.ev(node.value, m)
        if isinstance(node, ast.Call):
            return self._ev_call(node, m)
        return []

    def _dict_nodes(self, node, m: Mod, depth=0):
        """Dict literals a node stands for: itself, a name bound once to one, or what a resolved call returns."""
        if depth > 3:
            return []
        if isinstance(node, ast.Dict):
            return [(node, m, None)]
        if isinstance(node, ast.Name):
            f = m.scope.get(id(node))
            while f is not None:
                vals = m.fbinds.get(id(f), {}).get(node.id)
                if vals is not None:
                    break
                if node.id in m.params.get(id(f), {}):
                    return []
                f = m.fparent.get(id(f))
            else:
                vals = m.binds.get(node.id)
            out = []
            for v in vals or []:
                out += self._dict_nodes(v, m, depth + 1)
            return out
        if isinstance(node, ast.Call):
            res = self.resolve_callee(node, m)
            if res is None or isinstance(res[1], ast.Lambda):
                return []
            m2, fdef, shift = res
            out = []
            for n in ast.walk(fdef):
                if isinstance(n, ast.Return) and n.value is not None and m2.scope.get(id(n)) is fdef:
                    for (d, dm, _c) in self._dict_nodes(n.value, m2, depth + 1):
                        out.append((d, dm, (m2, fdef, shift, node, m)))
            return out
        return []

    def _dict_pick(self, node, key, m: Mod):
        ds = self._dict_nodes(node, m)
        if not ds:
            return None
        out = []
        for (d, dm, via) in ds:
            if not all(isinstance(k, ast.Constant) for k in d.keys if k is not None) or any(k is None for k in d.keys):
                return None
            for k, v in zip(d.keys, d.values):
                if k.value == key:
                    for raw in self.ev(v, dm):
                        out += self._subst(raw, *via) if via else [raw]
        return out

    def _ev_call(self, node, m: Mod):
        fn = dotted(node.func)
        if fn in PATH_JOIN_FUNCS or (fn and fn.endswith(".joinpath")):
            parts = []
            if fn and fn.endswith(".joinpath"):
                parts.append(self.ev(node.func.value, m) or ["?"])
            for i, a in enumerate(node.args):
                v = self.ev(a, m)
                if not v:
                    v = ["?"] if (i == 0 and not parts) else ["{}"]
                parts.append(v)
            if not parts:
                return [""]
            alts = parts[0]
            for p in parts[1:]:
                alts = [_join(a, b) for a in alts for b in p][:MAX_ALT]
            return alts
        if fn in PATH_PASS_FUNCS and node.args:
            return self.ev(node.args[0], m)
        if fn == "os.path.dirname" and node.args:
            return [_dirname(s) for s in self.ev(node.args[0], m)]
        if fn in ("os.environ.get", "os.getenv") and len(node.args) >= 2:
            return self.ev(node.args[1], m)
        if fn in ("Path.cwd", "os.getcwd", "pathlib.Path.cwd"):
            return [""]
        if fn in ("Path.home", "pathlib.Path.home"):
            return ["?"]
        if isinstance(node.func, ast.Attribute):
            at = node.func.attr
            if at in PATH_PASS_METHODS or (at == "values" and not node.args):
                return self.ev(node.func.value, m)
            if at == "get" and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                picked = self._dict_pick(node.func.value, node.args[0].value, m)
                if picked is not None:
                    return picked
            if at == "with_name" and node.args:
                B, N = self.ev(node.func.value, m), self.ev(node.args[0], m) or ["{}"]
                return [s if s.endswith("\x00") else _join(_dirname(s), n) for s in B for n in N][:MAX_ALT]
            if at == "with_suffix" and node.args:
                B, N = self.ev(node.func.value, m), self.ev(node.args[0], m) or [""]
                out = []
                for s in B:
                    if s.endswith("\x00"):
                        out.append(s)
                        continue
                    d, b = _dirname(s), s.rsplit("/", 1)[-1]
                    stem = b.rsplit(".", 1)[0] if "." in b else b
                    for n in N:
                        out.append(_join(d, stem + n))
                return out[:MAX_ALT]
        res = self.resolve_callee(node, m)
        if res is not None:
            m2, fdef, shift = res
            if isinstance(fdef, ast.Lambda):
                rets = [fdef.body]
            else:
                rets = [n.value for n in ast.walk(fdef)
                        if isinstance(n, ast.Return) and n.value is not None and m2.scope.get(id(n)) is fdef]
            out = []
            for r in rets[:6]:
                for raw in self.ev(r, m2):
                    out += self._subst(raw, m2, fdef, shift, node, m)
            return out
        return []

    def _subst(self, raw, m2, fdef, shift, call, m):
        prefix = "\x00%s|%s|" % (m2.name, m2.qual[id(fdef)])
        alts = [raw]
        for tk in set(_TOK_RX.findall(raw)):
            if not tk.startswith(prefix):
                continue
            pname = tk[len(prefix):-1]
            pm = m2.params.get(id(fdef), {})
            arg = None
            idx = pm.get(pname, (None, None))[0]
            for kwn in call.keywords:
                if kwn.arg == pname:
                    arg = kwn.value
            if arg is None and idx is not None and 0 <= idx - shift < len(call.args):
                arg = call.args[idx - shift]
            vals = self.ev(arg, m) if arg is not None else []
            if arg is None:
                vals = ["\x01DROP"]       # not passed: the default alternative already stands on its own
            vals = vals or ["{}"]
            alts = [a.replace(tk, v) for a in alts for v in vals][:MAX_ALT]
        return [a for a in alts if "\x01DROP" not in a]

    # ------------------------------------------------------------ classing a raw string
    @staticmethod
    def kind_of(raw):
        """-> ('param', token, prefix) | ('store', raw, bare) | None"""
        if not raw:
            return None
        toks = _TOK_RX.findall(raw)
        if toks:
            last = raw.rsplit("/", 1)[-1] if not raw.endswith("\x00") else None
            if raw.endswith("\x00"):
                tk = toks[-1]
                if raw.endswith(tk):
                    prefix = raw[:-len(tk)].rstrip("/")
                    if "\x00" in prefix:
                        prefix = _TOK_RX.sub("{}", prefix)
                    return ("param", tk, prefix)
            raw = _TOK_RX.sub("{}", raw)
            del last
        if len(raw) > 200 or " " in raw or not _STORE_RX.match(raw):
            return None
        base = raw.rsplit("/", 1)[-1]
        if base.startswith(".") and base.count(".") == 1:
            return None        # a bare suffix like ".json"
        return ("store", raw, "/" not in raw)

    def kinds(self, node, m):
        out = []
        for raw in self.ev(node, m):
            k = self.kind_of(raw)
            if k:
                out.append(k)
        return out

    # ------------------------------------------------------------ the walk
    def run(self):
        for m in self.mods.values():
            self._walk(m)
            self._sql_scan(m)
        return self

    def _emit(self, k, op, grade, m, node):
        func = m.scope.get(id(node))
        fq = m.qual.get(id(func), "<module>") if func is not None else "<module>"
        self.events.append((k, op, grade, m.name, fq, getattr(node, "lineno", 0)))

    def _walk(self, m: Mod):
        for node in ast.walk(m.tree):
            if not isinstance(node, (ast.Name, ast.Attribute, ast.Call, ast.BinOp, ast.Constant, ast.JoinedStr,
                                     ast.Subscript, ast.Tuple, ast.List, ast.Dict, ast.IfExp, ast.BoolOp, ast.Set)):
                continue
            if isinstance(node, ast.Constant) and not isinstance(node.value, str):
                continue
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("glob", "rglob") \
                    and len(node.args) == 1 and dotted(node.func) not in ("glob.glob",):
                # DIR.glob("WORK_*.md"): a listing of the files the pattern covers, counted as a read (grade glob)
                for b in (self.ev(node.func.value, m) or ["?"]):
                    for pat in self.ev(node.args[0], m):
                        k = self.kind_of(_join(b, pat))
                        if k and k[0] == "store":
                            self._emit(("store", k[1], False), "read", "glob", m, node)
                continue
            ks = self.kinds(node, m)
            if not ks:
                continue
            par = m.parent.get(id(node))
            if isinstance(par, ast.keyword):
                kwname, call = par.arg, m.parent.get(id(par))
                if isinstance(call, ast.Call):
                    self._class_call(ks, call, None, kwname, m, node)
                continue
            if isinstance(par, ast.expr) and not isinstance(par, (ast.Call, ast.Attribute)) and self.kinds(par, m):
                continue                                    # not maximal: the parent is itself the path
            if isinstance(par, ast.Call):
                if node is par.func:
                    continue
                if isinstance(par.func, ast.Attribute) and par.func.attr in ("glob", "rglob"):
                    continue                                # handled at the glob call itself
                if self.kinds(par, m):
                    continue                                # a path-builder call; the Call node carries the use
                idx = par.args.index(node) if node in par.args else None
                if idx is None:
                    continue
                self._class_call(ks, par, idx, None, m, node)
                continue
            if isinstance(par, ast.Attribute) and par.value is node:
                gp = m.parent.get(id(par))
                if self.kinds(par, m):
                    continue
                if isinstance(gp, ast.Call) and gp.func is par:
                    if self.kinds(gp, m):
                        continue
                    self._class_method(ks, par.attr, gp, m, node)
                else:
                    for k in ks:
                        self._emit(k, "mention", "direct", m, node)
                continue
            if isinstance(par, (ast.Assign, ast.AnnAssign)):
                if m.scope.get(id(node)) is None:
                    for k in ks:
                        self._emit(k, "def", "direct", m, node)
                continue
            if isinstance(par, (ast.NamedExpr, ast.Return, ast.For, ast.AsyncFor, ast.comprehension, ast.arguments,
                                ast.Yield, ast.Starred)):
                continue
            if isinstance(par, (ast.JoinedStr, ast.FormattedValue, ast.Compare, ast.BinOp, ast.Expr, ast.withitem,
                                ast.If, ast.While, ast.UnaryOp, ast.BoolOp, ast.IfExp, ast.Assert)):
                for k in ks:
                    self._emit(k, "mention", "direct", m, node)
                continue
            for k in ks:
                self._emit(k, "ref", "direct", m, node)

    def _mode_op(self, call, pos):
        mode = None
        if len(call.args) > pos:
            mode = call.args[pos]
        for kw in call.keywords:
            if kw.arg == "mode":
                mode = kw.value
        if mode is None:
            return ["read"]
        if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
            mv = mode.value
            ops = []
            if any(c in mv for c in "wax+"):
                ops.append("write")
            if "r" in mv or ("+" in mv and "w" not in mv):
                ops.append("read")
            return ops or ["read"]
        return ["unknown"]

    def _class_method(self, ks, attr, call, m, node):
        if attr == "open":
            ops = self._mode_op(call, 0)
        elif attr in READ_METHODS:
            ops = ["read"]
        elif attr in WRITE_METHODS:
            ops = ["write"]
        elif attr in STAT_METHODS:
            ops = ["stat"]
        else:
            ops = ["mention"]
        for k in ks:
            for op in ops:
                self._emit(k, op, "direct", m, node)
        if attr in ("rename", "replace") and call.args:
            for k in self.kinds(call.args[0], m):
                self._emit(k, "write", "direct", m, node)

    def _class_call(self, ks, call, idx, kw, m, node):
        fn = dotted(call.func) or ""
        last = fn.rsplit(".", 1)[-1] if fn else (call.func.attr if isinstance(call.func, ast.Attribute) else "")
        ops, grade = None, "direct"
        first = (idx == 0) or (kw in ("file", "filename", "path", "name", "database", "fname"))
        if fn in OPEN_FUNCS:
            ops = self._mode_op(call, 1) if first else ["mention"]
        elif fn in READ_FUNCS:
            ops = ["read"] if first else ["mention"]
        elif fn in WRITE_FUNCS:
            ops = ["write"] if first else ["mention"]
        elif fn in STAT_FUNCS:
            ops = ["stat"]
        elif fn in MOVE_FUNCS:
            ops = ["write"] if idx == 1 or kw == "dst" else ["mention"]
        elif fn in COPY_FUNCS:
            ops = ["write"] if idx == 1 or kw == "dst" else ["read"]
        elif fn in DB_FUNCS:
            ops = ["dbopen"]
        elif fn in NEUTRAL_FUNCS or fn in GENERIC_FUNCS or (isinstance(call.func, ast.Attribute) and (
                last in LOG_METHODS or (last in GENERIC_METHODS and self.resolve_callee(call, m) is None))):
            ops = ["mention"]
        elif isinstance(call.func, ast.Attribute) and last in ("replace", "rename") and idx == 0 and len(call.args) == 1:
            ops = ["write"]               # tmp.replace(STORE): the atomic-write idiom, STORE is the target
        if ops is None:
            res = self.resolve_callee(call, m)
            if res is not None:
                m2, fdef, shift = res
                pname = self.param_for_arg(m2, fdef, shift, idx if idx is not None else -99, kw)
                if pname is not None:
                    tk = self.token(m2, fdef, pname)
                    func = m.scope.get(id(node))
                    fq = m.qual.get(id(func), "<module>") if func is not None else "<module>"
                    for k in ks:
                        self.flows.append((k, tk, m.name, fq, getattr(node, "lineno", 0), last))
                    return
            grade = "name"
            r, w = bool(_NAME_READ.search(last)), bool(_NAME_WRITE.search(last))
            ops = (["read"] if r else []) + (["write"] if w else []) or ["unknown"]
        for k in ks:
            for op in ops:
                if k[0] == "store" and k[2] and grade == "name":
                    continue              # a bare "x.json" handed to something unresolved: not evidence of a store
                self._emit(k, op, grade, m, node)

    def _sql_scan(self, m: Mod):
        for node in ast.walk(m.tree):
            if isinstance(node, ast.JoinedStr):
                s = "".join(p.value if isinstance(p, ast.Constant) and isinstance(p.value, str) else " {} "
                            for p in node.values)
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                if isinstance(m.parent.get(id(node)), ast.JoinedStr):
                    continue
                s = node.value
            else:
                continue
            if len(s) < 12:
                continue
            for mt in _SQL_RX.finditer(s):
                verb, tab = mt.group(1).upper().split()[0], mt.group(2).lower()
                if verb == "CREATE":
                    if not re.match(r"[\"'`\]]?\s*(\(|USING\b|AS\b)", s[mt.end():mt.end() + 12], re.I):
                        continue          # prose such as "create table for ...", not a statement
                    self.sql_created.add(tab)
                    op = "def"
                elif verb in ("INSERT", "REPLACE", "UPDATE", "DELETE", "ALTER"):
                    op = "write"
                else:
                    pre = s[max(0, mt.start() - 8):mt.start()].upper()
                    if verb == "FROM" and "DELETE" in pre:
                        continue
                    op = "read"
                self.sql[tab][op][m.name].add(getattr(node, "lineno", 0))

    # ------------------------------------------------------------ resolve
    def resolve(self):
        tok_ops = collections.defaultdict(set)
        tok_prefix = {}
        tok_flow = collections.defaultdict(set)
        store_events, store_flows = [], []
        for (k, op, grade, mod, fq, line) in self.events:
            if k[0] == "param":
                if op in ("read", "write", "stat", "dbopen"):
                    tok_ops[k[1]].add(op)
                if k[2] and k[1] not in tok_prefix:
                    tok_prefix[k[1]] = k[2]
            else:
                store_events.append((k, op, grade, mod, fq, line))
        for (k, tk, mod, fq, line, callee) in self.flows:
            if k[0] == "param":
                tok_flow[k[1]].add(tk)
                if k[2] and k[1] not in tok_prefix:
                    tok_prefix[k[1]] = k[2]
            else:
                store_flows.append((k, tk, mod, fq, line, callee))

        def closure(tk):
            seen, stack, ops, prefix = set(), [tk], set(), None
            while stack:
                t = stack.pop()
                if t in seen:
                    continue
                seen.add(t)
                ops |= tok_ops.get(t, set())
                if prefix is None and t in tok_prefix:
                    prefix = tok_prefix[t]
                stack.extend(tok_flow.get(t, ()))
            return ops, prefix

        cmemo = {}
        stores = {}

        def rec(key):
            return stores.setdefault(key, {"write": {}, "read": {}, "stat": {}, "dbopen": {}, "unknown": {}, "ref": {},
                                           "mention": {}, "def": {}})

        def add(key, op, grade, mod, fq, line):
            d = rec(key)[op].setdefault(mod, {"grade": grade, "at": []})
            order = {"direct": 0, "helper": 1, "glob": 2, "name": 3}
            if order.get(grade, 3) < order.get(d["grade"], 3):
                d["grade"] = grade
            if len(d["at"]) < 4:
                d["at"].append("%s:%d" % (fq, line))

        for (k, op, grade, mod, fq, line) in store_events:
            if k[2] and op in ("ref", "mention", "unknown", "def"):
                continue
            add(norm_key(k[1]), op, grade, mod, fq, line)
        for (k, tk, mod, fq, line, callee) in store_flows:
            if tk not in cmemo:
                cmemo[tk] = closure(tk)
            ops, prefix = cmemo[tk]
            raw = k[1]
            if k[2] and prefix:
                raw = _join(prefix, raw)
            elif k[2] and not ops:
                continue
            key = norm_key(raw)
            if not ops:
                r, w = bool(_NAME_READ.search(callee)), bool(_NAME_WRITE.search(callee))
                if r or w:
                    for op in (["read"] if r else []) + (["write"] if w else []):
                        add(key, op, "name", mod, fq, line)
                else:
                    add(key, "unknown", "helper", mod, fq, line)
                continue
            for op in ops:
                add(key, op, "helper", mod, fq, line)

        # merge unresolved-directory keys into the one resolved key with the same file name
        by_base = collections.defaultdict(set)
        for key in stores:
            if not key.startswith("?/"):
                by_base[key.rsplit("/", 1)[-1]].add(key)
        merged = {}
        for key, d in stores.items():
            tgt = key
            if key.startswith("?/"):
                c = by_base.get(key.rsplit("/", 1)[-1], set())
                if len(c) == 1:
                    tgt = next(iter(c))
            if tgt not in merged:
                merged[tgt] = d if tgt == key else {op: {} for op in d}
            if merged[tgt] is not d:
                for op, mods in d.items():
                    for mod, info in mods.items():
                        cur = merged[tgt][op].setdefault(mod, {"grade": info["grade"], "at": []})
                        cur["at"] = (cur["at"] + info["at"])[:4]
        # SQL tables
        for tab in sorted(self.sql_created):
            d = {"write": {}, "read": {}, "stat": {}, "dbopen": {}, "unknown": {}, "ref": {}, "mention": {}, "def": {}}
            for op, mods in self.sql[tab].items():
                for mod, lines in mods.items():
                    d[op][mod] = {"grade": "sql", "at": ["line:%d" % x for x in sorted(lines)[:4]]}
            merged["sql:" + tab] = d
        return merged


def _uniq(xs):
    seen, out = set(), []
    for x in xs:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def norm_key(raw: str) -> str:
    raw = raw.replace("\\", "/").replace("{}", "*")
    raw = re.sub(r"\*+", "*", raw)
    segs = []
    for s in raw.split("/"):
        if s in ("", "."):
            continue
        if s == ".." and segs and segs[-1] not in ("?", "<R>", ".."):
            segs.pop()
            continue
        segs.append(s)
    low = [s.lower() for s in segs]
    if "data" in low[:-1]:
        i = low.index("data")
        rest = segs[i + 1:]
        return "/".join(rest)
    if segs and segs[0] == "<R>":
        return "<repo>/" + "/".join(segs[1:])
    unresolved = False
    while segs and (segs[0] in ("?", "~", "*") or re.match(r"^[A-Za-z]:$", segs[0])):
        unresolved = True
        segs.pop(0)
    key = "/".join(segs)
    if unresolved or "/" not in key:
        return "?/" + key
    return key


# ---------------------------------------------------------------- analysis and report
def store_class(key: str) -> str:
    k = key.lower()
    if k.startswith("sql:"):
        return "sql table"
    if k.endswith((".db", ".sqlite", ".sqlite3")):
        return "database file"
    if k.startswith("training/"):
        return "training log"
    if "shadow" in k:
        return "shadow log"
    if k.endswith(".log") or k.endswith(".jsonl"):
        return "append log"
    return "state file"


def analyse(stores: dict, fac_of) -> dict:
    rows = []
    for key in sorted(stores):
        d = stores[key]
        w, r = sorted(d["write"]), sorted(d["read"])
        if key.startswith("sql:"):
            pass
        grades = sorted({d["write"][x]["grade"] for x in w})
        rows.append({
            "store": key, "class": store_class(key),
            "writers": w, "readers": r,
            "writer_faculties": sorted({fac_of(x) for x in w}),
            "reader_faculties": sorted({fac_of(x) for x in r}),
            "write_grade": grades, "read_grade": sorted({d["read"][x]["grade"] for x in r}),
            "stat_only": sorted(set(d["stat"]) - set(w) - set(r)),
            "dbopen": sorted(d["dbopen"]),
            "unknown": sorted(set(d["unknown"]) | set(d["ref"])),
            "where": {op: {mod: info["at"] for mod, info in d[op].items()} for op in ("write", "read", "unknown", "ref")
                      if d[op]},
        })
    # a file-name pattern and the files it covers are one store for this purpose: a reader that globs
    # Journal/*.md reads what a writer of Journal/WEEK_*.md wrote (and the reverse)
    import fnmatch
    pat = [r for r in rows if "*" in r["store"] and not r["store"].startswith(("?/", "sql:"))]
    for r in rows:
        if r["readers"] or not r["writers"] or r["store"].startswith(("?/", "sql:")):
            continue
        via = {}
        for o in (pat if "*" not in r["store"] else rows):
            if o is r or not o["readers"] or o["store"].startswith(("?/", "sql:")):
                continue
            if ("*" in o["store"] and fnmatch.fnmatchcase(r["store"], o["store"])) or \
                    ("*" in r["store"] and fnmatch.fnmatchcase(o["store"], r["store"])):
                via[o["store"]] = o["readers"]
        if via:
            r["readers_via_pattern"] = via
            r["readers"] = sorted({x for v in via.values() for x in v})
            r["reader_faculties"] = sorted({fac_of(x) for x in r["readers"]})
            r["read_grade"] = ["pattern"]
    return {"stores": rows}


def summarise(rows):
    facs = FACULTIES + [INFRA]
    matrix = {a: {b: 0 for b in facs + ["(no reader)"]} for a in facs}
    written = [r for r in rows if r["writers"] and r["class"] != "database file"]
    for r in written:
        for a in r["writer_faculties"]:
            if not r["reader_faculties"]:
                matrix[a]["(no reader)"] += 1
            for b in r["reader_faculties"]:
                matrix[a][b] += 1
    orphans = [r for r in written if not r["readers"]]
    clean = [r for r in orphans if not r["unknown"]]
    own_module = [r for r in written if r["readers"] and set(r["readers"]) <= set(r["writers"])]
    own_faculty = [r for r in written if r["readers"] and set(r["reader_faculties"]) <= set(r["writer_faculties"])]
    cross = [r for r in written if r["readers"] and not set(r["reader_faculties"]) <= set(r["writer_faculties"])]
    cross_named = [r for r in cross
                   if (set(r["reader_faculties"]) - set(r["writer_faculties"]) - {INFRA}) and set(r["writer_faculties"]) - {INFRA}]
    read_only = [r for r in rows if r["readers"] and not r["writers"] and r["class"] != "database file"]
    return {"facs": facs, "matrix": matrix, "written": written, "orphans": orphans, "clean_orphans": clean,
            "own_module": own_module, "own_faculty": own_faculty, "cross": cross, "cross_named": cross_named,
            "read_only": read_only}


def live_stat(key: str, live: Path):
    if key.startswith(("sql:", "<repo>", "?/")) or "*" in key:
        return None
    p = live / key
    try:
        st = os.stat(p)
    except OSError:
        return {"exists": False}
    return {"exists": True, "bytes": st.st_size,
            "mtime": _dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d")}


def offline_index(root: Path, dirs):
    idx = {}
    for d in dirs:
        base = root / d
        if not base.is_dir():
            continue
        for p in base.rglob("*"):
            if p.suffix.lower() not in (".py", ".ps1", ".js", ".html", ".ts") or "__pycache__" in p.parts:
                continue
            if p.name == "faculty_read_matrix.py" or "J-6608" in p.name:
                continue
            try:
                idx[p.relative_to(root).as_posix()] = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                pass
    return idx


def offline_hits(key: str, idx: dict):
    needle = key[4:] if key.startswith("sql:") else key.rsplit("/", 1)[-1]
    if "*" in needle or len(needle) < 6:
        return None
    rx = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(needle) + r"(?![A-Za-z0-9_])")
    return sorted(f for f, t in idx.items() if needle in t and rx.search(t))


def _short(mods, n=3):
    mods = [x.split(".", 1)[-1] if x.startswith(("core.", "nodes.")) and x.startswith("core.") else x for x in mods]
    return ", ".join(mods[:n]) + (" +%d" % (len(mods) - n) if len(mods) > n else "")


def write_report(path: Path, rows, S, meta):
    L = []
    a = L.append
    a("# Faculty read matrix: stores with a writer and no reader (J-6608)")
    a("")
    a("Generated %s by `scripts/faculty_read_matrix.py` (AST over core/ and nodes/, %d modules, %d not parsed). "
      "Read-only: nothing was imported, run or opened for writing; live files were only stat-ed."
      % (meta["when"], meta["modules"], meta["syntax_errors"]))
    a("")
    a("## What it found")
    a("")
    a("| measure | count |")
    a("|---|---|")
    a("| stores seen (data files, file patterns, SQL tables) | %d |" % len(rows))
    a("| stores with a writer in core/ or nodes/ | %d |" % len(S["written"]))
    a("| ...with NO reader in core/ or nodes/ | %d (%.0f%%) |" % (len(S["orphans"]), 100.0 * len(S["orphans"]) / max(1, len(S["written"]))))
    a("| ...no reader and no unclassified use either | %d |" % len(S["clean_orphans"]))
    a("| ...no reader, and no other file in core/, nodes/, scripts/ or hud/ even names it | %d |" % meta["nobody"])
    a("| ...no reader found, but another core/nodes module names the file (possible missed reader) | %d |" % meta["named_elsewhere"])
    a("| ...read only by the module that writes it | %d |" % len(S["own_module"]))
    a("| ...read only inside the writing faculty | %d |" % len(S["own_faculty"]))
    a("| ...read by a module of another group (faculty or infrastructure) | %d |" % len(S["cross"]))
    a("| ...written by one named faculty and read by a different named faculty | %d |" % len(S["cross_named"]))
    a("| stores read but with no writer found (hand-made, written offline, or a writer the AST missed) | %d |" % len(S["read_only"]))
    a("")
    a("Writer-without-reader by class: " + ", ".join("%s %d" % kv for kv in sorted(
        collections.Counter(r["class"] for r in S["orphans"]).items(), key=lambda kv: -kv[1])) + ".")
    a("")
    a("## The matrix")
    a("")
    a("Rows: the faculty that writes. Columns: the faculty that reads. A cell is the number of stores. A store with "
      "writers or readers in two faculties is counted in each. The diagonal is a faculty reading its own stores.")
    a("")
    facs = S["facs"]
    cols = facs + ["(no reader)"]
    a("| writes \\ reads | " + " | ".join(cols) + " | stores written |")
    a("|---|" + "---|" * (len(cols) + 1))
    for f in facs:
        n = sum(1 for r in S["written"] if f in r["writer_faculties"])
        a("| **%s** | " % f + " | ".join(str(S["matrix"][f][c]) if S["matrix"][f][c] else "." for c in cols) + " | %d |" % n)
    a("")
    a("Modules per faculty (rule table `FACULTY_RULES` in the script, first match wins; the full table is "
      "`%s/module_faculty.tsv`): " % meta["out_rel"] + ", ".join("%s %d" % (f, meta["fac_counts"].get(f, 0)) for f in facs) + ".")
    a("")
    a("## Stores with a writer and no reader: state files, tables, append logs, then shadow and training logs")
    a("")
    a("`unclassified` = modules that hold the path but whose use the AST could not class. `named elsewhere` = other "
      "core/nodes modules whose text contains the file name with no use classed (a comment, or a reader the AST missed: "
      "check these by hand before calling the store dead). `offline` = files under scripts/ or hud/ that name the store. `live` = the file in the "
      "live data directory (size, last change). Evidence grade for the write: direct (an open/write on the path), helper "
      "(followed into a helper's parameter), name (helper not resolved, judged by its name), sql.")
    a("")
    order = {"state file": 0, "sql table": 1, "append log": 2, "shadow log": 3, "training log": 4}
    cur = None
    for r in sorted(S["orphans"], key=lambda r: (order.get(r["class"], 9), r["writer_faculties"], r["store"])):
        if r["class"] != cur:
            cur = r["class"]
            n = sum(1 for x in S["orphans"] if x["class"] == cur)
            a("")
            a("### %s (%d)" % (cur, n))
            a("")
            a("| store | written by (faculty) | writer modules | grade | unclassified | named elsewhere in core/nodes | offline | live |")
            a("|---|---|---|---|---|---|---|---|")
        lv = r.get("live")
        lvs = "-" if lv is None else ("absent" if not lv["exists"] else "%s, %s" % (_size(lv["bytes"]), lv["mtime"]))
        off = r.get("offline")
        a("| `%s` | %s | %s | %s | %s | %s | %s | %s |" % (
            r["store"], "; ".join(r["writer_faculties"]), _short(r["writers"]), "/".join(r["write_grade"]),
            _short(r["unknown"], 2) or "-", _short(r.get("named_elsewhere") or [], 2) or "-",
            "-" if off is None else (str(len(off)) if off else "none"), lvs))
    a("")
    a("## Stores one named faculty writes and a different named faculty reads")
    a("")
    a("| store | written by | read by |")
    a("|---|---|---|")
    for r in sorted(S["cross_named"], key=lambda r: (r["writer_faculties"], r["store"])):
        a("| `%s` | %s | %s |" % (r["store"], "; ".join(r["writer_faculties"]), "; ".join(r["reader_faculties"])))
    a("")
    a("## How to read this, and its limits")
    a("")
    a("- A reader here means code in core/ or nodes/ opens the store for reading. It does not mean the content reaches a "
      "prompt or changes a decision; that is the next question for any store picked for wave 11.")
    a("- A glob over a folder (`DIR.glob('WORK_*.md')`) is counted as a read of every file the pattern covers, even where "
      "the code only counts the files.")
    a("- A path the AST cannot follow (a dict lookup by runtime key, getattr, a config value) is missed or shows as "
      "unclassified. `name`-grade evidence is a guess from a helper's name.")
    a("- The faculty of a module comes from a rule table over file names. It is a first sort, not a ruling; override a "
      "row with `--faculty-map`.")
    a("- Training logs and shadow logs are write-only on purpose (offline training, offline shadow reads); they are "
      "listed last for that reason.")
    a("- Re-run: `python scripts/faculty_read_matrix.py --out-dir %s --report %s --live-data C:/Nascence/data`."
      % (meta["out_rel"], meta["report_rel"]))
    a("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L), encoding="utf-8")


def _size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%d %s" % (n, unit)) if unit == "B" else ("%.1f %s" % (n, unit))
        n /= 1024.0


def build(root: Path, faculty_override=None, scan_dirs=SCAN_DIRS):
    c = Census(root, scan_dirs).run()
    stores = c.resolve()
    override = faculty_override or {}
    rel_of = {m.name: m.rel[:-3] for m in c.mods.values()}

    def fac_of(modname):
        return faculty_of(rel_of.get(modname, modname.replace(".", "/")), override)

    res = analyse(stores, fac_of)
    return c, res["stores"], fac_of


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--report", default=None)
    ap.add_argument("--live-data", default=None, help="live data dir; files are stat-ed only")
    ap.add_argument("--offline-dirs", default="scripts,hud")
    ap.add_argument("--faculty-map", default=None, help='json {"core/x": "memory", ...} overriding the rule table')
    a = ap.parse_args()
    root = Path(a.root).resolve()
    override = json.loads(Path(a.faculty_map).read_text(encoding="utf-8")) if a.faculty_map else {}
    c, rows, fac_of = build(root, override)
    if a.live_data:
        live = Path(a.live_data)
        for r in rows:
            r["live"] = live_stat(r["store"], live)
    S = summarise(rows)
    idx = offline_index(root, [d for d in a.offline_dirs.split(",") if d])
    core_idx = {m.name: (root / m.rel).read_text(encoding="utf-8", errors="replace") for m in c.mods.values()}
    for r in S["orphans"]:
        r["offline"] = offline_hits(r["store"], idx)
        # safety net for the AST: other core/nodes modules whose text names the file but where no use was classed
        hit = offline_hits(r["store"], core_idx)
        r["named_elsewhere"] = None if hit is None else sorted(set(hit) - set(r["writers"]) - set(r["unknown"]))
    nobody = sum(1 for r in S["orphans"] if not r.get("offline") and not r.get("named_elsewhere"))
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    fac_counts = collections.Counter(fac_of(m) for m in c.mods)
    (out / "module_faculty.tsv").write_text(
        "\n".join("%s\t%s" % (m.rel, fac_of(m.name)) for m in sorted(c.mods.values(), key=lambda m: m.rel)) + "\n",
        encoding="utf-8")
    meta = {"when": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "modules": len(c.mods),
            "syntax_errors": len(c.syntax_errors), "fac_counts": dict(fac_counts), "nobody": nobody,
            "named_elsewhere": sum(1 for r in S["orphans"] if r.get("named_elsewhere")),
            "out_rel": Path(a.out_dir).as_posix(), "report_rel": Path(a.report).as_posix() if a.report else "-"}
    (out / "faculty_read_matrix.json").write_text(json.dumps({
        "meta": meta, "matrix": S["matrix"],
        "counts": {k: len(S[k]) for k in ("written", "orphans", "clean_orphans", "own_module", "own_faculty", "cross",
                                          "cross_named", "read_only")},
        "stores": rows}, indent=1), encoding="utf-8")
    if a.report:
        write_report(Path(a.report), rows, S, meta)
    print("modules %d (unparsed %d) | stores %d | written %d | no reader %d (clean %d, named nowhere offline %d) | "
          "own-module only %d | own-faculty only %d | cross-group %d | cross named-faculty %d | read-only %d"
          % (len(c.mods), len(c.syntax_errors), len(rows), len(S["written"]), len(S["orphans"]), len(S["clean_orphans"]),
             nobody, len(S["own_module"]), len(S["own_faculty"]), len(S["cross"]), len(S["cross_named"]),
             len(S["read_only"])))
    print("by class (no reader): " + ", ".join("%s %d" % kv for kv in collections.Counter(
        r["class"] for r in S["orphans"]).most_common()))
    print("faculty modules: " + ", ".join("%s %d" % kv for kv in fac_counts.most_common()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
