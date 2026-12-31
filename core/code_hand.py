"""Nascence — THE CODE HAND, Phase 1: a write-only workshop (docs/staged/code_hand.md; J-4898;
D-1001 subprocess-only isolation, D-1002 no reads of data/, D-1004 seat deferred, D-1005 CPU budget deferred, D-1011).

consult(text) is the hand of the registry family `code` (core/actions.py, binds "mod:code_hand:consult"). He wills a
program in his own words ("I write a small program that counts the tides"); the hand parses the subject from his own
clause and, when live, asks ONE model call to write the file into his workshop, data/Workshop/<project>/.

NOTHING EXECUTES, ANYWHERE IN THIS MODULE (D-1001: running workshop code, under `python -I` in a subprocess, is
Phase 2 and is not here). Travis reads and runs the files himself; his reaction is the consequence. No text names the
hand to him (the world answers and never leads); no grade, score or "good code"; no reading of his state.

FLAG  NASCENCE_CODE_HAND  (read at call time; the `code` registry row is declared at import, so a change needs a restart)
  unset / 0   OFF    — the table is exactly as before; every function here is inert and writes nothing.
  shadow      SHADOW — logs the would-be request AND the prompt to data/code_hand_log.jsonl; writes no file, makes no
                       model call, changes nothing. Read three days of this before going live.
  1 / on / live  LIVE — writes one file per willed request, atomically, into the workshop (needs a seat, below).

THE MODEL SEAT is ONE setting (D-1004, ruled 2026-11-23: the hot lane for now):
  NASCENCE_CODE_HAND_SEAT   a lane name from core.schema.SERVE_CHAINS ("hot", "judge_mixtral", ...) or an explicit
                            http(s) URL. Default: the SEAT constant below, "hot" (D-1004, 2026-11-23). "none" = no seat:
                            live mode logs `no_seat` and writes nothing.
  NASCENCE_CODE_HAND_MODEL  optional model tag override for that seat.
Choosing a model later is one line of config (or the SEAT constant below), not a refactor.

WORKSHOP RULES: every path is resolved and must stay inside the workshop (no `..`, no absolute path, no drive, no
stream suffix, no symlink out); allowlisted types only (.py .js .md .txt .json); per-file, per-project and total size
quotas; a rewrite first copies the old file to `<name>.v1`, `<name>.v2`, ... so history is never lost. A static scan
refuses source that imports `core`/`nodes` or points at a path outside its own folder. **That scan guards against
accidents; it is not a security boundary** (D-1001's own caveat).
DELIBERATE (D-1002, J-4926): any string constant naming `data/...` is refused, so a program reading its own
data/tides.json is refused. The workshop program gets no reads of Du's data. Link escape is tested in
scripts/_test_J4926_symlink_escape.py.
"""
from __future__ import annotations

import ast
import json
import os
import re
import threading
import time
from pathlib import Path

from core import profile

_DATA = Path(__file__).parent.parent / "data"
WORKSHOP = _DATA / "Workshop"
_LOG = _DATA / "code_hand_log.jsonl"

ALLOWED_EXT = (".py", ".js", ".md", ".txt", ".json")
MAX_FILE_BYTES = 24_000          # one file
MAX_PROJECT_BYTES = 200_000      # one project folder, versions included
MAX_PROJECT_FILES = 60
MAX_TOTAL_BYTES = 4_000_000      # the whole workshop
MAX_PROJECTS = 40
DAILY_WRITE_CAP = 6              # starting guess (dosed coupling); tune on data/code_hand_log.jsonl
SUBJECT_CAP = 200
LOG_PROMPT_CAP = 6000

# THE SEAT (D-1004 deferred): empty = no seat. Env overrides this constant; one line to change either way.
SEAT = "hot"        # D-1004 (founder, 2026-11-23): the hot lane (:11433, his Self model) for now; swap by changing this line or the env
SEAT_MODEL = ""

_WIN_RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}
_NOUN = (r"(?:program|script|code|function|algorithm|simulation|calculator|module|routine|snippet|subroutine|"
         r"interpreter|tool|game)")
_VERB = r"(?:write|code|program|script|compose|implement|build|make|create)"
_LEAD = r"(?:an?\s+|the\s+|my\s+|some\s+)?(?:(?!(?:about|of|on|for|to|with|in|at|by|from|that|which)\b)[\w'-]+\s+){0,3}?"
_REQ = re.compile(r"\b" + _VERB + r"\b\s+" + _LEAD + r"(" + _NOUN + r")\b(?:\s+(?:that|which|to|for|of|about|called|named|"
                  r"in\s+python|in\s+javascript)\b)?\s*(.*)$", re.I)
_TAIL_CUT = re.compile(r"(?:^|\s+)(?:and then|so that|because|to see|to remember|to keep|and i|so i|before i|while i|"
                       r"when i|if i|then)\b.*$", re.I)
_EMPTY = {"it", "this", "that", "them", "these", "those", "something", "anything", "things", "everything",
          "him", "her", "me", "myself", "itself"}
_LOCATIVE = re.compile(r"^(?:in|on|at|out|into|under|by|from|with|over|near|beside|inside|upon|onto|across|along|through)\b", re.I)
_CONNECT = re.compile(r"^(?:that|which|to|for|of|about|called|named)\s+", re.I)
_JS = re.compile(r"\b(?:javascript|node|js)\b", re.I)

_SYSTEM = ("You write one small, self-contained file for a workshop. Standard library only; no network; no reading or "
           "writing anywhere outside the file's own folder; never import any package named core or nodes. Reply with the "
           "file only: first line `FILE: <name>.<ext>` (ext one of py, js, md, txt, json), then the file's complete "
           "contents. No commentary before or after.")


def mode() -> str:
    v = os.environ.get("NASCENCE_CODE_HAND", "").strip().lower()
    if v == "shadow":
        return "shadow"
    if v in ("1", "true", "on", "yes", "live"):
        return "live"
    return "off"


# ── the seat: ONE setting ───────────────────────────────────────────────────────────────────────────────────────
def seat() -> tuple[list[str], str]:
    """(base_urls, model_override). ([], '') = no seat. The env var wins over the constant; a lane name resolves
    through core.schema.SERVE_CHAINS, an http(s) URL is used as given."""
    name = (os.environ.get("NASCENCE_CODE_HAND_SEAT", "") or SEAT).strip()
    model = (os.environ.get("NASCENCE_CODE_HAND_MODEL", "") or SEAT_MODEL).strip()
    if not name or name.lower() in ("none", "off", "-"):
        return [], ""
    if name.lower().startswith(("http://", "https://")):
        return [name], model
    try:
        from core.schema import SERVE_CHAINS
        return list(SERVE_CHAINS.get(name) or []), model
    except Exception:
        return [], model


# ── log ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def _log(rec: dict) -> None:
    try:
        path = profile.guard_path(_LOG)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 1), "mode": mode(), **rec}, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _writable() -> bool:
    try:
        profile.guard_path(WORKSHOP)
        profile.guard_path(_LOG)
        return True
    except Exception:
        return False


_LOCK = threading.Lock()            # guards _INFLIGHT and serialises write_file
_INFLIGHT: set = set()              # projects with a model call running: one at a time (modest local seats, no pile-up)
MAX_INFLIGHT = 1


def _started_today() -> int:
    """Model calls STARTED today (the cap counts calls, not successes: a refused or failed write costs a call too)."""
    try:
        today = time.strftime("%Y-%m-%d")
        n = 0
        for ln in _LOG.read_text(encoding="utf-8").splitlines()[-2000:]:
            try:
                r = json.loads(ln)
            except Exception:
                continue
            if r.get("outcome") == "started" and time.strftime("%Y-%m-%d", time.localtime(r.get("ts", 0))) == today:
                n += 1
        return n
    except Exception:
        return 0


LOOP = "code_hand"                  # its line's name in the coupling registry (dosed_coupling rule 1: coordinates, never prose)
STOP = "code_hand_write"


def publish_coupling(outcome: str) -> None:
    """J-4927 (code_hand.md design rule 5): publish the hand's daily count into the dosed-coupling registry as
    COORDINATES only ({writes_today, cap, headroom, last_outcome}); never prose, never his subject. Registry only
    (log=False), like cat_loop: no rows into the shared coupling_rides.jsonl whose presence reads count the original
    loops. Nobody reads it with a dose yet; it exists so a later cup can ride it. Never raises."""
    try:
        from core import coupling_rides as _cr
        n = _started_today()
        _cr.publish(LOOP, STOP, {"writes_today": n, "cap": DAILY_WRITE_CAP, "headroom": max(0, DAILY_WRITE_CAP - n),
                                 "last_outcome": str(outcome)}, log=False)
    except Exception:
        pass


# ── parsing his words ───────────────────────────────────────────────────────────────────────────────────────────
def slug(s: str, words: int = 5) -> str:
    w = re.findall(r"[a-z0-9]+", (s or "").lower())[:words]
    return "-".join(w)[:40].strip("-")


def parse(sent: str) -> tuple[str, str]:
    """(subject, kind) from one sentence; ('', '') = no subject he named, the hand declines. The subject is his own
    words after the noun ("counts the tides"), or the noun phrase itself when he named nothing more ("a small
    calculator"). `kind` is the noun he used (program, script, ...). The hand never rewrites his words."""
    s = " ".join((sent or "").split()).rstrip(" .;!?")
    m = _REQ.search(s)
    if not m:
        return "", ""
    kind, rest = m.group(1).lower(), m.group(2)
    rest = _clean_subject(rest)
    if len(rest) < 3 or rest.lower() in _EMPTY:
        # no tail: the subject is the clause's own noun phrase ("a small calculator") if it says anything beyond the noun
        phrase = re.sub(r"^.*?\b" + _VERB + r"\b\s+(?:an?\s+|the\s+|my\s+|some\s+)?", "", s, flags=re.I)
        rest = _clean_subject(phrase)
        if len(rest.split()) < 2:
            return "", ""
    if _LOCATIVE.match(rest):
        return "", ""                      # "write the code in the sand": a place, not a subject
    return rest, kind


def _clean_subject(text: str) -> str:
    t = _TAIL_CUT.sub("", (text or "").split(";")[0])
    t = re.sub(r"[\"“”()\[\]]", "", t).strip(" .;:!?'‘’-,")
    t = " ".join(t.split())[:SUBJECT_CAP].strip()
    while _CONNECT.match(t):
        t = _CONNECT.sub("", t, count=1)
    return t.strip()


def project_name(subject: str) -> str:
    """The project folder for a subject: its slug, made safe (a Windows-reserved or empty slug gets a suffix)."""
    p = slug(subject) or "untitled"
    return p if _safe_part(p) else p + "-project"


# ── the prompt (the one new prompt site; registered as P-… in docs/prompt_registry.jsonl) ───────────────────────
def build_prompt(subject: str, kind: str, project: str = "", existing: str = "",
                 existing_files: str = "") -> tuple[str, str]:
    ext = "js" if _JS.search(subject) else "py"
    user = (f"Write a small {kind} for this: {subject}\n"
            f"Use a .{ext} file." + (f"\nThe project folder is called '{project}'." if project else "")
            + (f"\nThe folder already holds: {existing}." if existing else ""))
    if existing_files:   # factory flow M17 (C-177): only ever non-empty when `own_prior` is on (see _existing_files_block)
        user += ("\nThe files already in this folder, each one whole (written earlier in this workshop, at the same "
                 "person's asking):\n" + existing_files)
    return _SYSTEM, user


def _existing_files_block(proj_dir: Path) -> str:
    """Factory flow M17 (C-177, switch `own_prior`): the current files of a project, each whole, so a second request
    builds on what is there. Kept versions (`name.vN`) are left out: they are older states of the same files.
    Off, no folder, no readable file, or any failure: ""."""
    try:
        from core import flow_switch as _fs
        if not _fs.on("own_prior") or not proj_dir.exists():
            return ""
        parts = []
        for p in sorted(proj_dir.iterdir(), key=lambda x: x.name):
            if not p.is_file() or p.suffix.lower() not in ALLOWED_EXT:
                continue
            try:
                parts.append(f"--- {p.name} ---\n" + p.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError):
                continue
        return "\n".join(parts)
    except Exception:
        return ""


def parse_reply(text: str, default_name: str) -> tuple[str, str]:
    """(filename, content) from a reply. Accepts a leading `FILE: name.ext` line (inside or outside a ``` fence).
    '' name = unusable."""
    t = (text or "").strip()
    name = ""
    for _ in range(2):
        f = re.match(r"\s*```[\w+-]*\n(.*?)\n?```\s*$", t, re.S)
        if f:
            t = f.group(1).strip()
        m = re.match(r"\s*(?:#|//)?\s*FILE:\s*([^\s`]+)\s*\n", t, re.I)
        if m:
            name, t = m.group(1).strip("`'\""), t[m.end():]
    t = t.strip("\n")
    if not t.strip():
        return "", ""
    return (name or default_name), t + "\n"


# ── the workshop: confinement, quotas, versioning ───────────────────────────────────────────────────────────────
def _safe_part(p: str) -> bool:
    if not p or p in (".", "..") or p != p.strip() or p.endswith("."):
        return False
    if re.search(r'[<>:"|?*\x00-\x1f\\/]', p):
        return False
    return p.split(".")[0].lower() not in _WIN_RESERVED


def resolve(project: str, filename: str, workshop: Path | None = None) -> Path | None:
    """The one path gate. Returns the absolute path inside <workshop>/<project>/ or None. Refuses `..`, absolute paths,
    drives, stream suffixes, separators in either name, reserved names, a disallowed type, and any path whose resolved
    location (symlinks included) leaves the project folder."""
    try:
        root = (workshop or WORKSHOP).resolve()
        if not _safe_part(project) or not _safe_part(filename):
            return None
        if Path(filename).suffix.lower() not in ALLOWED_EXT:
            return None
        target = (root / project / filename).resolve()
        if not target.is_relative_to((root / project).resolve()) or not (root / project).resolve().is_relative_to(root):
            return None
        return target
    except Exception:
        return None


def _dir_bytes(p: Path) -> tuple[int, int]:
    n = b = 0
    try:
        for f in p.rglob("*"):
            if f.is_file():
                n += 1
                b += f.stat().st_size
    except OSError:
        pass
    return n, b


def scan_source(name: str, src: str) -> str:
    """'' if the source passes, else the reason. A guard against ACCIDENTS (an import of core/nodes, a path pointing
    outside the folder), not a security boundary. .py is parsed (a syntax error is refused: nothing half-written is
    kept); a .js file gets the textual path checks; .md/.txt/.json are prose or data and are not scanned."""
    if Path(name).suffix.lower() == ".py":
        try:
            tree = ast.parse(src)
        except SyntaxError as e:
            return f"syntax_error:{e.lineno}"
        except (ValueError, RecursionError, MemoryError):
            return "syntax_error:unparseable"
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                mods = [("." * node.level) + (node.module or "")]
            for m in mods:
                top = m.lstrip(".").split(".")[0]
                if top in ("core", "nodes") or (m.startswith(".") and not m.lstrip(".")):
                    return f"imports_{top or 'relative'}"
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                v = node.value
                if v in ("core", "nodes") or v.startswith(("core.", "nodes.")):
                    return "names_core_or_nodes"
                if _OUTSIDE.search(v):
                    return "path_outside_folder"
        return ""
    if Path(name).suffix.lower() == ".js" and _OUTSIDE.search(src):
        return "path_outside_folder"
    return ""


_OUTSIDE = re.compile(r"(?:^|[\s'\"(=])(?:\.\.[\\/]|[A-Za-z]:[\\/]|/(?:[\w.-]+/)+|~[\\/])|(?:^|[\\/])data[\\/]", re.I)


def write_file(project: str, filename: str, content: str, workshop: Path | None = None) -> dict:
    """Atomic, confined, quota-checked, versioned write. Returns {'outcome': 'written'|<refusal>, ...}. Executes
    nothing. A rewrite first copies the existing file to `<name>.v<N>` (N = next free)."""
    root = workshop or WORKSHOP
    path = resolve(project, filename, root)
    if path is None:
        return {"outcome": "refused_path"}
    data = (content or "").encode("utf-8")
    if not data.strip():
        return {"outcome": "refused_empty"}
    if len(data) > MAX_FILE_BYTES:
        return {"outcome": "refused_file_size", "bytes": len(data)}
    why = scan_source(filename, content)
    if why:
        return {"outcome": "refused_scan", "why": why}
    proj = path.parent
    rroot = root.resolve()
    if not proj.exists() and rroot.exists():
        if sum(1 for d in rroot.iterdir() if d.is_dir() and not d.name.startswith("_")) >= MAX_PROJECTS:
            return {"outcome": "refused_projects_quota"}
    n_files, n_bytes = _dir_bytes(proj)
    if n_files >= MAX_PROJECT_FILES or n_bytes + len(data) > MAX_PROJECT_BYTES:
        return {"outcome": "refused_project_quota"}
    if _dir_bytes(rroot)[1] + len(data) > MAX_TOTAL_BYTES:
        return {"outcome": "refused_total_quota"}
    with _LOCK:                       # one writer at a time: two threads on the same file cannot lose a version
        proj.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_bytes(data)                                  # the new file exists in full before the old one moves
        version = 0
        if path.exists():
            version = 1
            while (proj / f"{filename}.v{version}").exists():
                version += 1
            os.replace(path, proj / f"{filename}.v{version}")
        from core.store_persist import fsync_replace; fsync_replace(tmp, path)
    return {"outcome": "written", "path": str(path.relative_to(rroot)).replace("\\", "/"),
            "bytes": len(data), "kept_version": version or None}


# ── the one model call (a new prompt site) ──────────────────────────────────────────────────────────────────────
async def attempt_compose(subject: str, kind: str, project: str, base_urls: list[str], model: str = "",
                          existing: str = "", existing_files: str = "") -> str:
    """Ask the seat for the file. Returns the raw reply text. The only LLM call in this module; every failure is the
    caller's to catch (the thread in _run_live logs it)."""
    from core.model_client import call_node_prose
    system, user = build_prompt(subject, kind, project, existing, existing_files)
    return await call_node_prose(base_urls, system, user, max_tokens=1400, temperature=0.4, timeout=300,
                                 min_chars=20, model_override=model or None, strip_lead=False)


def _run_live(subject: str, kind: str, project: str, base_urls: list[str], model: str, cycle: str) -> None:
    """Worker thread: compose, parse, write. Never raises. Logs one row with the outcome."""
    import asyncio
    t0 = time.time()
    rec = {"cycle": cycle, "subject": subject, "project": project}
    try:
        proj_dir = WORKSHOP / project
        existing = ", ".join(sorted(p.name for p in proj_dir.iterdir() if p.is_file())[:12]) if proj_dir.exists() else ""
        _files = _existing_files_block(proj_dir)     # factory flow M17 (C-177): "" unless `own_prior` is on
        if _files:
            reply = asyncio.run(attempt_compose(subject, kind, project, base_urls, model, existing, existing_files=_files))
        else:
            reply = asyncio.run(attempt_compose(subject, kind, project, base_urls, model, existing))
        default = slug(subject) + (".js" if _JS.search(subject) else ".py")
        fname, content = parse_reply(reply, default)
        if not fname:
            _log({**rec, "outcome": "unusable_reply", "ms": int((time.time() - t0) * 1000)})
            return
        res = write_file(project, fname, content)
        _log({**rec, "file": fname, "ms": int((time.time() - t0) * 1000), **res})
    except Exception as e:                       # noqa: BLE001 — fail-open: a failed write is a log row, never an error
        _log({**rec, "outcome": "compose_failed", "error": type(e).__name__, "ms": int((time.time() - t0) * 1000)})
    finally:
        with _LOCK:
            _INFLIGHT.discard(project)


# ── the registry hand (family `code`, core/actions.py) ──────────────────────────────────────────────────────────
def consult(text: str) -> str | None:
    """The `code` hand. OFF -> None. SHADOW -> logs the would-be request and prompt, returns None, writes nothing.
    LIVE -> one background write into the workshop (needs a seat); the hand's answer is the plain fact that he has
    begun, never an offer or a grade. A clause naming no subject of his own is declined."""
    try:
        m = mode()
        if m == "off":
            return None
        from core import actions as _actions, hands as _h
        a = _actions.BY_FAMILY.get("code")
        if a is None:
            return None
        flat = " ".join((text or "").split())
        for sent in re.split(r"(?<=[.!?;])\s+", flat):
            if not _h.wants(sent.lower(), a.verbs, a.objects):
                continue
            subject, kind = parse(sent)
            if not subject:
                continue
            project = project_name(subject)
            try:
                cycle = str(_h._decided.get("cycle") or "")[:24]
            except Exception:
                cycle = ""
            system, user = build_prompt(subject, kind, project)
            base = {"cycle": cycle, "subject": subject, "kind": kind, "project": project}
            if not _writable():
                return None
            if m == "shadow":
                _log({**base, "outcome": "shadow_not_written", "seat": (os.environ.get("NASCENCE_CODE_HAND_SEAT", "") or SEAT),
                      "system": system[:LOG_PROMPT_CAP], "prompt": user[:LOG_PROMPT_CAP]})
                return None
            urls, model = seat()
            if not urls:
                _log({**base, "outcome": "no_seat"})
                return None
            if _started_today() >= DAILY_WRITE_CAP:
                _log({**base, "outcome": "daily_cap"})
                publish_coupling("daily_cap")
                return None
            with _LOCK:
                busy = len(_INFLIGHT) >= MAX_INFLIGHT
                if not busy:
                    _INFLIGHT.add(project)
            if busy:
                _log({**base, "outcome": "busy"})
                return None
            _log({**base, "outcome": "started", "seat": urls[0], "model": model})
            publish_coupling("started")
            threading.Thread(target=_run_live, args=(subject, kind, project, urls, model, cycle), daemon=True,
                             name="code_hand_write").start()
            return "You set to it."
        return None
    except Exception:
        return None


def status() -> dict:
    try:
        from core.shadow_log import tail_rows as _tail_rows
        rows = _tail_rows(_LOG, 500)
    except Exception:
        rows = []
    return {"mode": mode(), "rows": len(rows), "seat_set": bool(seat()[0])}
