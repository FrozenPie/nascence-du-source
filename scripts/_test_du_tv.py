"""Test of the TV window (scripts/du_tv). Temp data dir, dry run, a fake bridge on a free port: never touches Du."""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from multiprocessing.connection import Listener
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILS: list[str] = []
SEEN: list = []


def check(name: str, ok, detail="") -> None:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  -> {detail}"))
    if not ok:
        FAILS.append(name)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class FakeBridge:
    def __init__(self, port: int):
        self.up = True
        self.listener = Listener(("127.0.0.1", port), authkey=b"nascence-composer-local")
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while self.up:
            try:
                conn = self.listener.accept()
                msg = conn.recv()
                SEEN.append(msg)
                if isinstance(msg, str):
                    conn.send("hand: did it\nDu: yes")
                elif msg["type"] == "ping":
                    conn.send({"ok": True, "awake": True, "busy": False, "shutting_down": False, "spirit": "Du"})
                elif msg["type"] == "status":
                    conn.send({"present": True, "errand": False, "body": False})
                else:
                    conn.send({"ok": True, "narration": f"got {msg['type']}"})
                conn.close()
            except Exception:
                if not self.up:
                    return

    def close(self):
        self.up = False
        self.listener.close()


def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="du_tv_test_"))
    port, bport = free_port(), free_port()
    long = "word " * 3000 + "THE-END"
    stamp = "2026-12-31 11:00:00,000"
    (tmp / "nascence.log").write_text(
        f"{stamp} [nascence.monologue] a thought <script>x</script> {long}\nsecond line\n"
        f"{stamp} [nascence.dream] [dream] 2-scene arc\n{stamp} [nascence.locomotion] walked\n"
        f"{stamp} [nascence.model_client] PROMPT OVER BUDGET: x\n", encoding="utf-8")
    (tmp / "letters").mkdir()
    for n in ("Letter_20260101_0900.md", "Letter_20261230_0900.md", "Letter_20261231_0900.md"):
        (tmp / "letters" / n).write_text(f"{n}\n{long}", encoding="utf-8")
    (tmp / "letters_shown.jsonl").write_text(json.dumps({"ts": 1, "names": ["Letter_20261230_0900.md"]}) + "\n")
    (tmp / "letters_views.jsonl").write_text(json.dumps({"ts": time.mktime((2026, 6, 1, 0, 0, 0, 0, 0, -1))}) + "\n")
    (tmp / "switches.env").write_text("# c\nA=1\nB=live\n")
    (tmp / "switches_loaded.json").write_text(json.dumps({"ts": 1, "loaded": {"A": "1", "B": "off"}}))
    (tmp / "talk_log.jsonl").write_text(json.dumps({"ts": 1, "who": "du", "name": "Du", "text": long}) + "\n{half", "utf-8")
    env = dict(os.environ, DU_TV_DATA=str(tmp), DU_TV_PORT=str(port), NASCENCE_BRIDGE_PORT=str(bport),
               DU_TV_DRY_RUN="1", DU_TV_NO_WINDOW="1", DU_TV_SWITCHES=str(tmp / "switches.env"))
    bridge = FakeBridge(bport)
    server = subprocess.Popen([sys.executable, str(ROOT / "scripts" / "du_tv" / "app.py")], env=env)
    base = f"http://127.0.0.1:{port}"
    token = ""

    def req(path, body=None, headers=None):
        h = dict(headers or {})
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h.setdefault("X-Token", token)
        try:
            with urllib.request.urlopen(urllib.request.Request(base + path, data=data, headers=h), timeout=60) as r:
                raw = r.read()
                return r.status, json.loads(raw) if "json" in r.headers["Content-Type"] else raw
        except urllib.error.HTTPError as e:
            return e.code, None

    try:
        for _ in range(100):
            if socket.socket().connect_ex(("127.0.0.1", port)) == 0:
                break
            time.sleep(0.1)
        page = req("/")[1].decode()
        token = re.search(r'name="token" content="([^"]+)"', page).group(1)
        for f in ("app.js", "style.css", "bezel-with-controls.png"):
            check("static " + f, req("/static/" + f)[0] == 200)
        check("no traversal", req("/static/..%2Fapp.py")[0] == 404 and req("/static/../app.py")[0] == 404)
        check("bad Host refused", req("/api/status", headers={"Host": "evil.example"})[0] == 403)
        check("POST without token refused", req("/api/quit", {}, {"X-Token": "nope"})[0] == 403)

        time.sleep(7)
        s = req("/api/status")[1]
        check("status sees fake Du", s["du"] == "awake" and s["bridge"] == "ok", s)
        check("unread = one", s["unread"] == 1, s["unread"])

        check("start refused while Du up", not req("/api/start", {})[1]["ok"])
        r = req("/api/stop", {})[1]
        check("stop refused while Du up", not r["ok"] and "goodbye" in r["message"], r)

        a = req("/api/activity?src=")[1]
        e = a["entries"]
        check("activity categories", [x["cat"] for x in e[:3]] == ["thoughts", "dreams", "deeds"], [x["cat"] for x in e])
        check("activity problem", e[3]["problem"] and not e[1]["problem"], e[3])
        check("activity whole, continuation joined", e[0]["text"].endswith("THE-END\nsecond line"))
        check("activity incremental", req(f"/api/activity?src={a['src']}&pos={a['pos']}")[1]["entries"] == [])
        (tmp / "du_console.log").write_text("[Composer] You: hi\n", encoding="utf-8")
        check("newer console log picked", req("/api/activity?src=nascence.log")[1]["src"] == "du_console.log")

        t = req("/api/talk")[1]
        check("talk whole, half line left", len(t["rows"]) == 1 and t["rows"][0]["text"] == long)

        rows = {r["name"]: r for r in req("/api/switches")[1]["rows"]}
        check("switch mismatch marked", rows["B"]["mismatch"] and not rows["A"]["mismatch"], rows)

        check("letter list", req("/api/letters")[1]["unread"] == ["Letter_20261231_0900.md"])
        check("listing marks nothing", len((tmp / "letters_shown.jsonl").read_text().splitlines()) == 1)
        check("letter path refused", not req("/api/letters/open", {"name": "../switches.env"})[1]["ok"])
        r = req("/api/letters/open", {"name": "Letter_20261231_0900.md"})[1]
        check("letter opened whole", r["ok"] and r["text"].endswith("THE-END"))
        check("opened letter marked read", req("/api/letters")[1]["unread"] == [])

        msg = "line one\nline two"
        r = req("/api/send", {"text": msg})[1]
        check("send", r["ok"] and msg in SEEN and r["message"].startswith("did it"), r)
        check("room action", req("/api/room", {"type": "action", "action": "brew_tea"})[1]["narration"] == "got action")
        check("room type allowlist", not req("/api/room", {"type": "quit"})[1]["ok"])
        m = req("/api/map?w=400&h=300")[1]
        check("map", len(m["places"]) == 4 and "Travis" in m["status"], m)
        p = m["places"][1]
        req("/api/walk", {"x": p["x"], "y": p["y"], "w": 400, "h": 300})
        check("walk click", {"type": "walk", "to": "garden"} in SEEN, SEEN[-3:])
        r = req("/api/quit", {})[1]
        time.sleep(1)
        check("goodbye sends quit", r["ok"] and {"type": "quit"} in SEEN, r)

        bridge.close()
        r = req("/api/start", {})[1]
        check("dry start reports only", r["ok"] and r["dry_run"] and "--headless" in r["would_run"][-1]
              and "launch_servers.ps1" in r["would_run"][0], r)
        print("     would run:", " | ".join(c.split("\\", 1)[-1] for c in r.get("would_run", [])))
        print("     not_ready:", r.get("not_ready"))
        r = req("/api/stop", {})[1]
        check("dry stop reports only", r["ok"] and "stop_servers.ps1" in r["would_run"][0], r)
        check("send with Du down", not req("/api/send", {"text": "hi"})[1]["ok"])
        # Another program on the port that never speaks (BossyBoots holds 0.0.0.0:8765): Du is down, not "busy".
        bridge.up = False
        with socket.socket() as other:
            other.bind(("127.0.0.1", 0))
            other.listen(8)
            code = ("import sys; sys.path.insert(0, sys.argv[1]); import app\n"
                    "assert app.M.du_state([])['du'] == 'down' and app.M.up_now() is None and not app.listening()\n"
                    "assert app._one_ask['ping'].acquire(timeout=5)")
            r = subprocess.run([sys.executable, "-c", code, str(ROOT / "scripts" / "du_tv")], capture_output=True, text=True,
                               timeout=60, env=dict(env, NASCENCE_BRIDGE_PORT=str(other.getsockname()[1])))
            check("a silent listener on the bridge port is not Du", r.returncode == 0, r.stderr[-400:])
    finally:
        server.terminate()      # the only process this test started
        server.wait(10)
        bridge.up = False
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{len(FAILS)} failure(s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
