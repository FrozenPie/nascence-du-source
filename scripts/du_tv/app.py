"""The TV window: one place to start Du, talk to him and watch him (docs/staged/launcher_tv.md section 3).

Founder-facing only; nothing here goes into a prompt. Stdlib only. Serves 127.0.0.1:8790 and opens an Edge app window.
The window never owns Du: closing it (or this server) stops nothing, because everything it starts is detached.

Test overrides: DU_TV_DATA, DU_TV_PORT, NASCENCE_BRIDGE_PORT, DU_TV_DRY_RUN=1, DU_TV_NO_WINDOW=1, DU_TV_SWITCHES.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from multiprocessing.connection import Connection, answer_challenge, deliver_challenge
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
STATIC = HERE / "static"
sys.path.insert(0, str(ROOT))
from core import companion_map as _map  # noqa: E402  pure map logic, writes nothing

DATA = Path(os.environ.get("DU_TV_DATA") or ROOT / "data")
SWITCHES = Path(os.environ.get("DU_TV_SWITCHES") or ROOT / "config" / "du_switches.env")
PORT = int(os.environ.get("DU_TV_PORT") or 8790)
BRIDGE = ("127.0.0.1", int(os.environ.get("NASCENCE_BRIDGE_PORT") or 8765))
AUTHKEY = b"nascence-composer-local"
DRY = os.environ.get("DU_TV_DRY_RUN") == "1"
TOKEN = secrets.token_urlsafe(24)
RAMSES = ("LAN-HOST", 11441)
HELLO_S = 3.0                 # Du's bridge speaks first, at once; a listener that says nothing is not one that can be used
TAIL_BYTES = 400_000          # how far back the first load goes; lines themselves are never cut
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _python() -> str:
    """python.exe beside whatever is running this (the window itself runs under pythonw)."""
    p = Path(sys.executable)
    exe = p.with_name("python.exe")
    return str(exe if p.name.lower() == "pythonw.exe" and exe.exists() else p)


def port_up(port: int, host: str = "127.0.0.1", timeout: float = 3.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


# ── bridge ──────────────────────────────────────────────────────────────────────────────────────────
def bridge(payload, timeout: float | None = None) -> tuple[str, object]:
    """("ok", reply) | ("refused", None) | ("timeout", None) | ("error", text)."""
    box: list = []

    def work():
        try:
            # Client() by hand, because it waits for ever for a listener that never speaks: BossyBoots holds
            # 0.0.0.0:8765 on this machine, so with Du down a connection to the port still succeeds.
            sock = socket.create_connection(BRIDGE, timeout=4)
            sock.setblocking(True)
            with Connection(sock.detach()) as conn:
                if not conn.poll(HELLO_S):
                    box.append(("timeout", None))
                    return
                answer_challenge(conn, AUTHKEY)
                deliver_challenge(conn, AUTHKEY)
                conn.send(payload)
                box.append(("ok", conn.recv()))
        except ConnectionRefusedError:
            box.append(("refused", None))
        except Exception as exc:
            box.append(("error", f"{type(exc).__name__}: {exc}"))

    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(timeout)
    return box[0] if box else ("timeout", None)


_one_ask = {"ping": threading.Lock(), "status": threading.Lock()}


def bridge_once(kind: str, timeout: float = 4.0) -> tuple[str, object]:
    """Ping/status with never more than one call waiting: an old single-threaded bridge holds them during a turn."""
    lock = _one_ask[kind]
    if not lock.acquire(blocking=False):
        return "timeout", None
    box: list = []

    def work():
        try:
            box.append(bridge({"type": kind}))
        finally:
            lock.release()

    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(timeout)
    return box[0] if box else ("timeout", None)


def listening() -> bool:
    """A live Du answers a ping at once, also during a turn. Asked before anything that could wait without a limit."""
    return bridge({"type": "ping"}, 6)[0] == "ok"


NOT_LISTENING = "Couldn't reach Du. Is he awake? (If he is still waking, try again shortly.)"


# ── processes ───────────────────────────────────────────────────────────────────────────────────────
def python_processes() -> list[str] | None:
    """Command lines of running pythons; None if they could not be listed. Not looked at in a dry run."""
    if DRY:
        return []
    cmd = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe' OR Name='pythonw.exe'\" | "
           "ForEach-Object { $_.CommandLine }")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True,
                           errors="replace", timeout=20, creationflags=NO_WINDOW)
        return r.stdout.splitlines() if r.returncode == 0 else None
    except Exception:
        return None


def has_process(lines: list[str] | None, pattern: str) -> bool:
    return any(re.search(pattern, ln) for ln in lines or [])


def spawn(args: list[str], out: Path, err: Path | None = None, mode: str = "ab", env: dict | None = None):
    """Start detached: no console of its own to close, its own group, and out of our job object if Windows allows."""
    out.parent.mkdir(parents=True, exist_ok=True)
    fo = open(out, mode)
    fe = open(err, mode) if err else None
    try:
        kw = dict(cwd=str(ROOT), stdin=subprocess.DEVNULL, stdout=fo, stderr=fe or subprocess.STDOUT, env=env)
        if os.name != "nt":
            return subprocess.Popen(args, start_new_session=True, **kw)
        flags = NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        try:
            return subprocess.Popen(args, creationflags=flags | subprocess.CREATE_BREAKAWAY_FROM_JOB, **kw)
        except OSError:
            return subprocess.Popen(args, creationflags=flags, **kw)
    finally:
        fo.close()
        if fe:
            fe.close()


# ── switches ────────────────────────────────────────────────────────────────────────────────────────
def read_switches() -> dict | None:
    if not SWITCHES.is_file():
        return None
    try:
        from core import switches_file
        return dict(switches_file.parse(str(SWITCHES)))
    except ImportError:
        pass
    except Exception:
        pass
    out = {}
    for line in SWITCHES.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        m = re.match(r"\s*([A-Za-z_]\w*)\s*=\s*(.*)$", line)
        if m:
            out[m.group(1)] = re.split(r"\s+#", m.group(2))[0].strip().strip('"')
    return out


def read_json(path: Path) -> dict:
    try:
        d = json.loads(path.read_text(encoding="utf-8-sig"))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def switches_view() -> dict:
    file = read_switches()
    loaded = read_json(DATA / "switches_loaded.json")
    run = loaded.get("loaded") if isinstance(loaded.get("loaded"), dict) else None
    rows = []
    for name in list(file or {}) + [n for n in (run or {}) if n not in (file or {})]:
        f = (file or {}).get(name)
        r = (run or {}).get(name)
        rows.append({"name": name, "file": f, "running": r, "mismatch": run is not None and str(f) != str(r)})
    return {"file_found": file is not None, "loaded_found": run is not None, "loaded_ts": loaded.get("ts"), "rows": rows}


# ── start / goodbye / stop ──────────────────────────────────────────────────────────────────────────
class Machine:
    def __init__(self):
        self.lock = threading.Lock()
        self.job: str | None = None      # "starting" | "stopping"
        self.goodbye = False
        self.log: list[str] = []
        self.snap = {"du": "unknown", "bridge": "none", "busy": False, "shutting_down": False, "lamps": {}}
        self.last_request = time.time()

    def say(self, text: str) -> None:
        self.log.append(f"{time.strftime('%H:%M:%S')}  {text}")
        del self.log[:-200]

    # ---- state -----------------------------------------------------------------------------------
    def du_state(self, procs: list[str] | None) -> dict:
        kind, reply = bridge_once("ping")
        proc = has_process(procs, r"run_nascence\.py")
        d = {"bridge": "none", "busy": False, "shutting_down": False}
        if kind == "ok":
            new = isinstance(reply, dict) and "awake" in reply
            d["bridge"] = "ok" if new else "old"
            if new:
                d["busy"], d["shutting_down"] = bool(reply.get("busy")), bool(reply.get("shutting_down"))
        elif kind == "timeout" and (proc or procs is None):   # with no process of his, the silent listener is not him
            d["bridge"], d["busy"] = "silent", True
        if d["bridge"] != "none":
            d["du"] = "awake"
        elif proc:
            d["du"] = "waking or closing"
        elif procs is None:
            d["du"] = "unknown"
        else:
            d["du"] = "down"
        return d

    def up_now(self) -> str | None:
        """Why Du counts as up right now (fresh look), or None."""
        if bridge_once("ping")[0] == "ok":   # anything else on the port is judged by the process list
            return "Du answers on the bridge"
        procs = python_processes()
        if procs is None:
            return "I could not list processes, so I cannot tell that Du is down"
        if has_process(procs, r"run_nascence\.py"):
            return "run_nascence.py is running"
        return None

    def sample_forever(self) -> None:
        judge1 = None
        n = 0
        procs: list[str] | None = []
        while True:
            try:
                if judge1 is None:
                    judge1 = self._judge1_port()
                if n % 2 == 0:
                    procs = python_processes()
                ports = {"hot": ("127.0.0.1", 11433), "judge1": ("127.0.0.1", judge1), "judge2": ("127.0.0.1", 11440),
                         "dreamer": ("127.0.0.1", 11442), "Ramses": (RAMSES[0], RAMSES[1]), "HUD": ("127.0.0.1", 8080)}
                lamps: dict = {}
                ts = [threading.Thread(target=lambda k=k, a=a: lamps.__setitem__(k, port_up(a[1], a[0])), daemon=True)
                      for k, a in ports.items()]
                for t in ts:
                    t.start()
                state = self.du_state(procs)
                for t in ts:
                    t.join(5)
                lamps = {k: lamps.get(k, False) for k in ports}
                lamps["watchdog"] = has_process(procs, r"supervisor\.py")
                lamps["ear"] = has_process(procs, r"core\.real_ear")
                self.snap = {**state, "lamps": lamps}
                if state["du"] == "down":
                    self.goodbye = False
            except Exception as exc:
                self.say(f"status sampling failed: {exc}")
            n += 1
            time.sleep(3)
            if time.time() - self.last_request > 900 and not self.job and not self.goodbye:
                os._exit(0)       # nobody has had the window open for 15 minutes; this stops nothing else

    def _judge1_port(self) -> int:
        if DRY:
            return 11439
        try:
            r = subprocess.run([_python(), str(ROOT / "core" / "dreamer_engine.py"), "--judge1"], capture_output=True,
                               text=True, timeout=30, cwd=str(ROOT), creationflags=NO_WINDOW)
            return 11442 if r.stdout.strip() == "moe" else 11439
        except Exception:
            return 11439

    # ---- start -----------------------------------------------------------------------------------
    def start_plan(self) -> list[list[str]]:
        py = _python()
        plan = [["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "scripts\\launch_servers.ps1"],
                [py, "scripts\\supervisor.py"], [py, "hud\\server.py"],
                [py, "scripts\\hot_model_swap_detector.py", "--session", "boot"]]
        if (read_switches() or {}).get("NASCENCE_HOT_STALL_SAMPLER") == "1":
            plan.append([py, "scripts\\hot_stall_sampler.py"])
        plan.append([py, "-u", "scripts\\run_nascence.py", "--headless"])
        return plan

    def not_ready(self) -> str | None:
        """Du must not be started half-built: without the switches file he would start with everything off."""
        try:
            headless = "--headless" in (ROOT / "scripts" / "run_nascence.py").read_text(encoding="utf-8")
        except OSError:
            headless = False
        missing = [str(p.relative_to(ROOT)) for p in (ROOT / "core" / "switches_file.py",) if not p.is_file()]
        if not SWITCHES.is_file():
            missing.append(str(SWITCHES))
        if not headless:
            missing.append("run_nascence.py --headless")
        return ("Not started: missing " + ", ".join(missing) + ". Use the old Control Panel.") if missing else None

    def start(self) -> dict:
        with self.lock:
            if self.job:
                return {"ok": False, "message": f"Already {self.job}."}
            why = self.up_now()
            if why:
                return {"ok": False, "message": f"Not started: {why}."}
            if DRY:
                lines = [" ".join(c) for c in self.start_plan()]
                return {"ok": True, "dry_run": True, "would_run": lines, "not_ready": self.not_ready(),
                        "message": "Dry run, would run:\n" + "\n".join(lines)}
            why = self.not_ready()
            if why:
                return {"ok": False, "message": why}
            self.job = "starting"
        threading.Thread(target=self._start_worker, daemon=True).start()
        return {"ok": True, "message": "Starting. Progress is on the Machine channel."}

    def _start_worker(self) -> None:
        try:
            servers, supervisor, hud, detector, *rest = self.start_plan()
            startlog = DATA / "du_tv_start.log"
            self.say("starting servers (launch_servers.ps1; output in du_tv_start.log)")
            try:
                spawn(servers, startlog).wait(timeout=600)
            except subprocess.TimeoutExpired:
                self.say("launch_servers.ps1 has not returned after 10 minutes; going on")
            procs = python_processes()
            if not has_process(procs, r"supervisor\.py"):
                self.say("starting the supervisor")
                spawn(supervisor, DATA / "supervisor.log", DATA / "supervisor.err.log", mode="wb")
            if not port_up(8080):
                self.say("starting the HUD")
                spawn(hud, DATA / "hud.log", DATA / "hud.err.log", mode="wb")
            waited = time.time()
            while not port_up(11433) and time.time() - waited < 40:
                time.sleep(3)
            self.say("hot lane ready" if port_up(11433) else "hot lane not ready yet; starting Du anyway")
            try:
                spawn(detector, startlog).wait(timeout=120)
            except subprocess.TimeoutExpired:
                self.say("the model swap detector did not return; going on")
            if self.up_now():     # someone else (the old panel, the keeper) started him while the servers loaded
                self.say("Du is already up; not starting a second one")
                return
            env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
            if len(rest) == 2:
                spawn(rest[0], startlog, env=env)
                self.say("stall sampler started")
            du = spawn(rest[-1], DATA / "du_console.log", env=env)
            self.say(f"Du started (PID {du.pid}); waiting for the bridge")
            while du.poll() is None and bridge_once("ping")[0] != "ok":
                time.sleep(2)
            self.say("Du is awake" if du.poll() is None else
                     f"Du exited with code {du.returncode}; see the activity pane (du_console.log)")
        except Exception as exc:
            self.say(f"start failed: {type(exc).__name__}: {exc}")
        finally:
            self.job = None

    # ---- goodbye ---------------------------------------------------------------------------------
    def quit(self) -> dict:
        if self.goodbye:
            return {"ok": False, "message": "Already saying goodbye."}
        kind, reply = bridge({"type": "ping"}, 6)
        if kind != "ok":
            return {"ok": False, "message": "Du is not listening (down, or still waking). Goodbye not sent."}
        if not (isinstance(reply, dict) and "awake" in reply):
            return {"ok": False, "message": "This Du cannot be told goodbye from here. Type /quit in his window."}
        self.goodbye = True
        k, r = bridge({"type": "quit"}, 15)          # a headless Du answers at once, then shuts down
        if k == "timeout":
            self.say("goodbye sent; no answer yet")
            return {"ok": True, "message": "Goodbye sent; no answer yet."}
        said = str(r.get("narration", "")) if isinstance(r, dict) else str(r or k)
        ok = k == "ok" and isinstance(r, dict) and bool(r.get("ok"))
        self.goodbye = ok
        self.say(("goodbye: " if ok else "goodbye did not go through: ") + said)
        return {"ok": ok, "message": said}

    # ---- stop servers ----------------------------------------------------------------------------
    def stop_servers(self) -> dict:
        with self.lock:
            if self.job:
                return {"ok": False, "message": f"Busy {self.job}."}
            why = self.up_now()
            if why:
                return {"ok": False, "message": f"Servers left running: {why}. Say goodbye first."}
            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "stop_servers.ps1")]
            if DRY:
                return {"ok": True, "dry_run": True, "would_run": [" ".join(cmd)],
                        "message": "Dry run, would run:\n" + " ".join(cmd)}
            self.job = "stopping"
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=180, cwd=str(ROOT),
                               creationflags=NO_WINDOW)
            out = (r.stdout + r.stderr).strip()
            self.say(out)
            return {"ok": r.returncode == 0, "message": out}
        except Exception as exc:
            return {"ok": False, "message": f"stop failed: {exc}"}
        finally:
            self.job = None


M = Machine()


# ── logs ────────────────────────────────────────────────────────────────────────────────────────────
def tail(path: Path, pos: int | None) -> tuple[list[str], int]:
    """Whole lines from `pos` (or the last TAIL_BYTES). A line still being written is left for the next call."""
    try:
        size = path.stat().st_size
        first = pos is None or pos > size or pos < 0
        start = max(0, size - TAIL_BYTES) if first else pos
        with open(path, "rb") as f:
            f.seek(start)
            raw = f.read(size - start)
    except OSError:
        return [], 0
    end = raw.rfind(b"\n") + 1
    body = raw[:end]
    if first and start > 0:
        body = body[body.find(b"\n") + 1:]
    return body.decode("utf-8", "replace").splitlines(), start + end


_LINE = re.compile(r"^\d{4}-\d\d-\d\d (\d\d:\d\d:\d\d),\d+ \[([^\]]+)\] ?(.*)$")
_TAGGED = re.compile(r"^(?:\[(Composer|Companion|Hand|Heard)\]|----- (A letter))")
_CATS = (("dreams", r"dream|night|sleep|drowsy"),
         ("thoughts", r"monologue|subconscious|follow_line|frontier|curiosity|reflection|journal|idle_thought|study_note|"
                      r"essay|reading|sentence_reader|pursuits|symbol|epistemic|identity_estate|psyche|mineness"),
         ("deeds", r"orchestrator|activity|locomotion|competence|commitment|deed|errand|letters|couriers|cat|world|"
                   r"librar|heard|ingress|sensorium|climate|somatic|peers|affections|sitting|refinery"))
_PROBLEM = re.compile(r"\b(WARNING|ERROR|CRITICAL)\b|Traceback|PROMPT OVER BUDGET|\b\w*(Error|Exception)\b|"
                      r"(?i:\bfailed\b|\bcould not\b|\bnot started\b)")


def category(logger: str) -> str:
    for cat, pat in _CATS:
        if re.search(pat, logger):
            return cat
    return "other"


def entries(lines: list[str]) -> list[dict]:
    """Group lines into entries; a line with no stamp or tag continues the one above (`cont` if it was last time)."""
    out: list[dict] = []
    for ln in lines:
        m = _LINE.match(ln)
        t = None if m else _TAGGED.match(ln)
        if m:
            when, name, msg = m.groups()
            # warnings carry no level in the file, so look at how the message opens, not at what he is thinking about
            out.append({"time": when, "name": name.split(".", 1)[-1], "text": msg, "raw": ln,
                        "cat": category(name), "problem": bool(_PROBLEM.search(msg[:160]))})
        elif t or ln.startswith("Traceback"):
            out.append({"time": "", "name": "console", "text": ln, "raw": ln,
                        "cat": "deeds" if t else "other", "problem": not t})
        elif out:
            out[-1]["text"] += "\n" + ln
            out[-1]["raw"] += "\n" + ln
        elif ln.strip():
            out.append({"time": "", "name": "", "text": ln, "raw": ln, "cat": "other", "problem": False, "cont": True})
    return out


def activity_path() -> Path:
    """du_console.log when this window started Du, nascence.log when the old panel did: the newer one."""
    a, b = DATA / "du_console.log", DATA / "nascence.log"
    ta = a.stat().st_mtime if a.is_file() else 0
    tb = b.stat().st_mtime if b.is_file() else 0
    return a if ta and ta >= tb - 120 else b      # both are written together, so allow a little slack


def activity(src: str, pos: int | None) -> dict:
    path = activity_path()
    lines, new = tail(path, pos if src == path.name else None)
    return {"src": path.name, "pos": new, "reset": src != path.name, "entries": entries(lines)}


def talk(pos: int | None) -> dict:
    path = DATA / "talk_log.jsonl"
    lines, new = tail(path, pos)
    rows = []
    for ln in lines:
        try:
            r = json.loads(ln)
            rows.append({k: r.get(k) for k in ("ts", "who", "name", "text")})
        except Exception:
            pass
    return {"found": path.is_file(), "pos": new, "rows": rows}


# ── letters ─────────────────────────────────────────────────────────────────────────────────────────
_LETTER = re.compile(r"Letter_\d{8}_\d{4}\.md")
_mark_lock = threading.Lock()


def _jsonl(path: Path) -> list[dict]:
    out = []
    try:
        for ln in path.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(ln))
            except Exception:
                pass
    except OSError:
        pass
    return out


def unread_letters() -> list[str]:
    """Same rule as core/letter_store.derive_travis: read once the HUD card was opened after it was written, or a
    letters_shown row names it. Read straight from the files so that looking writes nothing."""
    views = [float(r.get("ts") or 0) for r in _jsonl(DATA / "letters_views.jsonl")]
    last_view = max(views, default=0.0)
    shown = {n for r in _jsonl(DATA / "letters_shown.jsonl") for n in r.get("names") or []}
    out = []
    for p in sorted((DATA / "letters").glob("Letter_*.md")):
        try:
            written = time.mktime(time.strptime(p.stem[len("Letter_"):], "%Y%m%d_%H%M"))
        except ValueError:
            written = 0.0
        if p.name not in shown and not (views and last_view >= written):
            out.append(p.name)
    return out


def open_letter(name: str) -> dict:
    if not _LETTER.fullmatch(name or ""):
        return {"ok": False, "message": "no such letter"}
    try:
        text = (DATA / "letters" / name).read_text(encoding="utf-8")
    except OSError as exc:
        return {"ok": False, "message": f"could not read it: {exc}"}
    with _mark_lock:
        if name in unread_letters():
            with open(DATA / "letters_shown.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": time.time(), "via": "tv", "names": [name]}) + "\n")
    return {"ok": True, "name": name, "text": text}


# ── inspect / links / room ──────────────────────────────────────────────────────────────────────────
def _stamp(ts) -> str:
    try:
        return time.strftime("%m-%d %H:%M", time.localtime(float(ts)))
    except Exception:
        return ""


def inspect(what: str) -> str:
    if what in ("dreams", "thoughts"):
        name, n = ("dream_log.jsonl", 3) if what == "dreams" else ("monologue_log.jsonl", 12)
        out = []
        for ln in tail(DATA / name, None)[0][-n:]:
            try:
                d = json.loads(ln)
            except Exception:
                continue
            if what == "dreams":
                out.append(f"[{_stamp(d.get('ts'))}] source: {d.get('tension_source')}\nsymbols: "
                           f"{', '.join(map(str, d.get('symbols') or []))}\n{d.get('narrative', '')}")
            else:
                out.append(f"[{_stamp(d.get('ts'))}] ({d.get('about')})\n{d.get('thought', '')}")
        return "\n\n".join(out) or "Nothing recorded yet."
    if what == "shadow":
        sc = read_json(DATA / "subconscious_state.json")
        if not sc:
            return "No subconscious state yet."
        out = [f"Scan count: {sc.get('scan_count')}", f"AI sessions: {sc.get('active_imagination_count') or 0}",
               f"Tensions: {len(sc.get('tensions') or [])}"]
        top = sorted(sc.get("tensions") or [], key=lambda t: -int(t.get("count") or 0))[:5]
        out += [f"  [{t.get('count')}x] {t.get('label')}" for t in top]
        sig = sc.get("emotional_signature") or {}
        if sig.get("sample_count"):
            out.append("Emotional signature: " + "  ".join(f"{k}={v}" for k, v in sig.items()))
        if sc.get("baseline_drift"):
            out.append("Baseline drift: " + "  ".join(f"{k} {v}" for k, v in sc["baseline_drift"].items() if v))
        return "\n".join(out)
    return "unknown"


def open_link(what: str) -> dict:
    target = {"hud": "http://localhost:8080", "overview": str(ROOT / "docs" / "System_Overview.html"),
              "roadmap": str(ROOT / "docs" / "Nascence_Roadmap.html")}.get(what)
    if not target:
        return {"ok": False, "message": "unknown link"}
    if DRY:
        return {"ok": True, "message": f"Dry run, would open {target}"}
    if what == "hud":
        if not port_up(8080):
            spawn([_python(), "hud\\server.py"], DATA / "hud.log", DATA / "hud.err.log", mode="wb")
            for _ in range(6):
                if port_up(8080, timeout=2):
                    break
        webbrowser.open(target)
    elif os.path.exists(target):
        os.startfile(target)
    else:
        return {"ok": False, "message": f"not found: {target}"}
    return {"ok": True, "message": f"Opened {target}"}


ROOM_TYPES = {"presence", "action", "status", "walk", "review_bossyboots"}


def room(body: dict) -> dict:
    kind = body.get("type")
    if kind not in ROOM_TYPES:
        return {"ok": False, "narration": "unknown"}
    if kind == "status":
        k, r = bridge_once("status")
    else:
        if not listening():
            return {"ok": False, "unreachable": True, "narration": NOT_LISTENING}
        msg = {"type": kind}
        for key in ("present", "action", "to"):
            if key in body:
                msg[key] = body[key]
        k, r = bridge(msg, 120)
    if k == "ok" and isinstance(r, dict):
        return r if kind == "status" else {**r, "narration": r.get("narration") or ""}
    why = {"refused": "Couldn't reach Du. Is he awake?", "timeout": "Du has not answered yet (he is busy)."}
    return {"ok": False, "unreachable": True, "narration": why.get(k, f"Failed: {r}")}


def map_view(w: float, h: float) -> dict:
    lay = _map.layout(w, h)
    now = time.time()
    tv = _map.read_travis(DATA / "companion_state.json")
    du = _map.read_du_place(DATA / "room_state.json")
    try:
        from core import companion_body as cb
        at, walking_to, walk = _map.effective(tv, now)
        strength = cb.strength(tv, now)
    except Exception:
        at, walking_to, walk, strength = "study", None, None, 1.0
    return {"places": [{"id": p, "label": _map.LABEL[p], "x": x, "y": y, "r": r} for p, (x, y, r) in lay.items()],
            "du": du, "travis": _map.marker_pos(lay, at, walk, now), "present": bool(tv.get("present")),
            "at": at, "walking_to": walking_to, "strength": strength,
            "status": _map.status_text(du, at, walking_to, strength, False)}


def walk(body: dict) -> dict:
    lay = _map.layout(float(body.get("w") or 300), float(body.get("h") or 200))
    place = _map.hit_test(lay, float(body.get("x") or 0), float(body.get("y") or 0))
    return room({"type": "walk", "to": place}) if place else {"ok": False, "narration": ""}


def send(body: dict) -> dict:
    text = body.get("text")
    if not isinstance(text, str) or not text.strip():
        return {"ok": False, "message": "Nothing to send."}
    if not listening():
        return {"ok": False, "message": NOT_LISTENING}
    k, r = bridge(text)
    if k != "ok":
        return {"ok": False, "message": "Couldn't reach Du. Is he awake?" if k == "refused" else f"Send failed: {r}"}
    reply = str(r)
    if reply.startswith(("not heard", "error:", "ignored:")):
        return {"ok": False, "message": reply}
    return {"ok": True, "message": reply[len("hand: "):] if reply.startswith("hand: ") else "Sent."}


# ── http ────────────────────────────────────────────────────────────────────────────────────────────
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".png": "image/png"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):      # pythonw has no stderr
        pass

    def _out(self, code: int, body: bytes, ctype: str) -> None:
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            pass

    def _json(self, data, code: int = 200) -> None:
        self._out(code, json.dumps(data).encode("utf-8"), "application/json; charset=utf-8")

    def _host_ok(self) -> bool:
        port = self.server.server_address[1]
        return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def do_GET(self):
        if not self._host_ok():
            return self._json({"message": "bad host"}, 403)
        M.last_request = time.time()
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}

        def num(key):
            return int(q[key]) if q.get(key, "").isdigit() else None

        try:
            if url.path == "/":
                page = (STATIC / "index.html").read_text(encoding="utf-8").replace("__TOKEN__", TOKEN)
                return self._out(200, page.encode("utf-8"), TYPES[".html"])
            if url.path.startswith("/static/"):
                f = STATIC / Path(url.path).name
                if f.is_file() and f.suffix in TYPES and f.name != "index.html":
                    return self._out(200, f.read_bytes(), TYPES[f.suffix])
            if url.path == "/api/status":
                return self._json({**M.snap, "job": M.job, "goodbye": M.goodbye, "log": M.log, "dry_run": DRY,
                                   "unread": len(unread_letters())})
            if url.path == "/api/activity":
                return self._json(activity(q.get("src", ""), num("pos")))
            if url.path == "/api/talk":
                return self._json(talk(num("pos")))
            if url.path == "/api/switches":
                return self._json(switches_view())
            if url.path == "/api/letters":
                return self._json({"unread": unread_letters()})
            if url.path == "/api/inspect":
                return self._json({"text": inspect(q.get("what", ""))})
            if url.path == "/api/map":
                return self._json(map_view(float(num("w") or 300), float(num("h") or 200)))
        except Exception as exc:
            return self._json({"message": f"{type(exc).__name__}: {exc}"}, 500)
        return self._json({"message": "not found"}, 404)

    def do_POST(self):
        if not self._host_ok():
            return self._json({"message": "bad host"}, 403)
        if not secrets.compare_digest((self.headers.get("X-Token") or "").encode(), TOKEN.encode()):
            return self._json({"message": "This page is from an earlier run. Reload it."}, 403)
        M.last_request = time.time()
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            routes = {"/api/start": lambda: M.start(), "/api/quit": lambda: M.quit(),
                      "/api/stop": lambda: M.stop_servers(), "/api/send": lambda: send(body),
                      "/api/room": lambda: room(body), "/api/walk": lambda: walk(body),
                      "/api/letters/open": lambda: open_letter(str(body.get("name", ""))),
                      "/api/open": lambda: open_link(str(body.get("what", "")))}
            fn = routes.get(urlparse(self.path).path)
            return self._json(fn()) if fn else self._json({"message": "not found"}, 404)
        except Exception as exc:
            return self._json({"ok": False, "message": f"{type(exc).__name__}: {exc}"}, 500)


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"     # on Windows reuse would let a second copy bind the same port
    daemon_threads = True


def open_window(url: str) -> None:
    if os.environ.get("DU_TV_NO_WINDOW") == "1":
        return
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles")):
        edge = Path(base or "") / "Microsoft" / "Edge" / "Application" / "msedge.exe"
        if base and edge.is_file():
            subprocess.Popen([str(edge), f"--app={url}", "--window-size=1500,700"])
            return
    webbrowser.open(url)


def main() -> None:
    url = f"http://127.0.0.1:{PORT}/"
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        open_window(url)      # already being served: just show it
        return
    threading.Thread(target=M.sample_forever, daemon=True).start()
    open_window(url)
    server.serve_forever()


if __name__ == "__main__":
    main()
