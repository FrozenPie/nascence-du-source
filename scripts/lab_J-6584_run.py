"""J-6584: test 2 runner. One question per case through Du's real human cycle, arms set by lab_J-6318_arms.

A lab tool, never imported by Du. It runs ONLY from a throwaway worktree whose data/ is the world copy made by
scripts/lab_J-6318_world.py: it refuses to start in the live tree, refuses every write under the live tree except
its own --out, and refuses every non-loopback connection. Du must be down and the lab lease held.

  git worktree add --detach <world> <branch>
  python scripts/lab_J-6318_world.py --dest <world> --copy            (from the live tree)
  python <world>/scripts/lab_J-6584_run.py --out C:/Nascence/data/_lab/<job>/dry --items ID,ID --arms in,out

Writes under --out: rows.jsonl and captures/ (paired_replay), posts.jsonl (every model post, with the node that
made it), acts.jsonl (world acts, recorded and not applied), answers.jsonl (the shape lab_J-6318_grade.py reads),
summary.json. All of it holds Travis's words: keep --out under data/_lab/. No text is cut anywhere.

The full test 2 is NOT to be run until stage 0 has been read (D-1585).
"""
from __future__ import annotations

import argparse
import asyncio
import contextvars
import importlib
import json
import os
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
LIVE = Path(r"C:\Nascence")
NODE = contextvars.ContextVar("lab_node", default=None)
CASE: dict = {"id": None, "arm": None}
POSTS: list = []
ACTS: list = []
EXTRA_ARMS = ("plain", "oracle")


def _norm(p) -> str:
    return os.path.normcase(os.path.abspath(os.fsdecode(p)))


def fence(allow: Path) -> None:
    """Audit hook: no write under the live tree outside `allow`, no live database, no non-loopback connection."""
    live, ok = _norm(LIVE) + os.sep, _norm(allow) + os.sep
    claim_store = _norm(LIVE / "docs" / "claims.json")     # the lease tool's own lock and store (lab_env reads it)

    def bad(p) -> bool:
        if not isinstance(p, (str, bytes, os.PathLike)):
            return False
        n = _norm(p) + os.sep
        return n.startswith(live) and not n.startswith(ok) and not n.startswith(claim_store)

    def hook(event, args):
        if event == "open":
            path, mode, flags = args
            writes = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
                     (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC))
            if writes and bad(path):
                raise PermissionError(f"J-6584 lab: write under the live tree refused: {path}")
        elif event == "sqlite3.connect" and str(args[0]) != ":memory:":
            target = str(args[0])
            if target.startswith("file:"):
                target = target[5:].split("?")[0]
            if bad(target):
                raise PermissionError("J-6584 lab: live database refused")
        elif event in ("os.remove", "os.rmdir", "os.truncate", "shutil.rmtree", "os.mkdir") and bad(args[0]):
            if not (event == "os.mkdir" and os.path.isdir(args[0])):
                raise PermissionError(f"J-6584 lab: {event} under the live tree refused: {args[0]}")
        elif event == "os.rename" and (bad(args[0]) or bad(args[1])):
            raise PermissionError("J-6584 lab: rename under the live tree refused")
        elif event == "socket.connect":
            addr = args[1]
            if isinstance(addr, tuple) and str(addr[0]) not in ("127.0.0.1", "::1", "localhost"):
                raise ConnectionRefusedError("J-6584 lab: non-local host refused")

    sys.addaudithook(hook)


def record_posts(aiohttp) -> None:
    orig = aiohttp.ClientSession.post

    class CM:
        def __init__(self, cm, row):
            self.cm, self.row, self.t0, self.data = cm, row, time.monotonic(), None

        async def __aenter__(self):
            resp = await self.cm.__aenter__()
            real = resp.json

            async def _json(*a, **k):
                self.data = await real(*a, **k)
                return self.data
            resp.json = _json
            return resp

        async def __aexit__(self, *a):
            r = await self.cm.__aexit__(*a)
            d = self.data if isinstance(self.data, dict) else {}
            self.row.update(wall=round(time.monotonic() - self.t0, 3), prompt_tokens=d.get("prompt_eval_count"),
                            reply=(d.get("message") or {}).get("content"), ok=a[0] is None)
            return r

    def post(self, url, *a, **k):
        u = str(url)
        if not ("127.0.0.1" in u or "localhost" in u):
            raise aiohttp.ClientConnectionError("J-6584 lab: non-local host refused")
        row = {"id": CASE["id"], "arm": CASE["arm"], "node": NODE.get(), "url": u, "payload": k.get("json")}
        POSTS.append(row)
        return CM(orig(self, url, *a, **k), row)

    aiohttp.ClientSession.post = post


class Tagged:
    """Outermost node wrapper: names the node on every model post made inside it."""

    def __init__(self, node, name):
        self._node, self._name = node, name

    def __getattr__(self, attr):
        return getattr(self._node, attr)

    async def _call(self, fn, state, a, k):
        token = NODE.set(self._name)
        try:
            return await fn(state, *a, **k)
        finally:
            NODE.reset(token)

    async def run(self, state, *a, **k):
        return await self._call(self._node.run, state, a, k)

    async def run_best_of(self, state, *a, **k):
        return await self._call(self._node.run_best_of, state, a, k)


def prompt_text(payload) -> str:
    p = payload or {}
    parts = [str(m.get("content") or "") for m in p.get("messages") or []]
    parts += [str(p.get(k) or "") for k in ("system", "prompt")]
    return "\n".join(x for x in parts if x)


def history_strings(snapshot: dict) -> list[str]:
    """Every string of 40+ characters held by any history channel of a capture."""
    found: set[str] = set()

    def walk(v, depth=0):
        if depth > 6:
            return
        if isinstance(v, str):
            if len(v.strip()) >= 40:
                found.add(v.strip())
        elif isinstance(v, dict):
            for x in v.values():
                walk(x, depth + 1)
        elif isinstance(v, (list, tuple, set)):
            for x in v:
                walk(x, depth + 1)
        elif hasattr(v, "__dict__"):
            walk(vars(v), depth + 1)

    walk(snapshot)
    return sorted(found)


def plain_passages(store, arms_mod, question: str, k: int) -> list:
    """Arm P: top-k cosine over memory_fragments with the store's own embedder. No trail, salience or rewrite."""
    qv = store._embed(question)
    if qv is None or k <= 0:
        return []
    conn = store._connect()
    try:
        scored = [(float(store._cosine(qv, store._blob_to_vec(r[1]))), r[0]) for r in conn.execute(
            "SELECT content, embedding FROM memory_fragments WHERE embedding IS NOT NULL")
            if r[1] and len(r[1]) == qv.nbytes]
    finally:
        conn.close()
    scored.sort(key=lambda x: x[0], reverse=True)
    return [arms_mod.one_memory(c) for _, c in scored[:k]]


def copy_db(src, dst) -> None:
    a, b = sqlite3.connect(src, timeout=60), sqlite3.connect(dst, timeout=60)
    try:
        a.backup(b)
    finally:
        a.close()
        b.close()


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--items", help="comma-separated ids; default: every item of the key")
    ap.add_argument("--arms", default="in,in2,out,swap,neutral,plain,oracle")
    ap.add_argument("--key", default=str(LIVE / "data" / "lab" / "J-6318" / "key_frozen.jsonl"))
    ap.add_argument("--deadline", required=True, help="local time YYYY-MM-DDTHH:MM; no new case starts after it")
    a = ap.parse_args()

    if _norm(ROOT) == _norm(LIVE):
        sys.exit("refused: run this from a throwaway worktree holding the world copy, not the live tree")
    if not (ROOT / "data" / "memory" / "nascence.db").exists():
        sys.exit("no world copy under data/: run scripts/lab_J-6318_world.py --dest first")
    limit_s = (datetime.fromisoformat(a.deadline) - datetime.now()).total_seconds()
    if limit_s <= 0:
        sys.exit("refused: the deadline has passed")
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    fence(out)
    # claims (the lease and the "is Du down" check) is imported first, so it reads the LIVE ledger and log
    sys.path.append(r"C:/Users/USER/.claude/skills/job-queue")
    import claims  # noqa: F401
    os.environ["NASCENCE_ROOT"] = str(ROOT)      # lab_env copies and writes inside the world, not the live tree
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    # the Recall arm E shadow posts one case's whole prompt during the next case (J-6736): it feeds no answer, but
    # it puts arm A's history into another arm's posts.jsonl and takes the hot lane
    os.environ["NASCENCE_RECALL_ARM_E_SHADOW"] = "0"

    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "scripts"))
    import core  # noqa: F401  (BEFORE lab_env)
    import aiohttp
    from lab_env import isolate
    from core import profile

    # The write fence of core.profile refuses any non-live write under data/. Here data/ IS the copy, so only the
    # live tree stays refused (by it, and by the audit hook above).
    def data_relative(path):
        try:
            return path.relative_to(profile._CANONICAL_DATA)
        except ValueError:
            return None
    profile._data_relative = data_relative

    key_path = Path(a.key)
    freeze = importlib.import_module("lab_J-6583_freeze")
    key = freeze.load_key(key_path)
    wanted = a.items.split(",") if a.items else [i["id"] for i in key]
    by_id = {i["id"]: i for i in key}
    items = [by_id[i] for i in wanted]
    arms = [x for x in a.arms.split(",") if x]

    import paired_replay
    arms_mod = importlib.import_module("lab_J-6318_arms")
    record_posts(aiohttp)

    with isolate(db="copy") as lab:
        from core import conversational_action, orchestrator, telemetry
        from core.memory import store
        from core.schema import CognitiveState
        from lab_isolation import neutralize_telemetry
        import run_nascence
        for mod in (store, orchestrator):
            assert _norm(mod.__file__).startswith(_norm(ROOT)), f"{mod.__name__} imported from outside the world"
        assert _norm(store.DB_PATH).startswith(_norm(ROOT))
        neutralize_telemetry(out / "telemetry", telemetry)

        def act_recorded(reply_text, cycle_id=""):
            ACTS.append({"id": CASE["id"], "arm": CASE["arm"], "act": "conversational_action", "text": reply_text})
        conversational_action.after_reply = act_recorded

        name, axiom = run_nascence.load_identity()
        orch = orchestrator.Orchestrator(state=CognitiveState(spirit_name=name, axiom=axiom),
                                         nodes=run_nascence.build_nodes())
        ctx: dict = {"mode": "in"}
        saved = arms_mod.install(orch, ctx)
        for node_name in list(orch.nodes):
            orch.nodes[node_name] = Tagged(orch.nodes[node_name], node_name)

        # The memory store (DB_PATH, the lab copy) is restored by sqlite's backup call, not by file copy: with a
        # connection open its -wal cannot be removed, and one case's turn stayed in the store for the next.
        pristine_db = ROOT / "pristine_memory.db"
        copy_db(store.DB_PATH, pristine_db)
        folder = paired_replay.DirRestore(
            ROOT / "data", ignore=lambda rel, size: ".db" in rel.rsplit("/", 1)[-1])
        print("snapshot files", folder.snapshot(), flush=True)

        def restore():
            done = folder.restore()
            copy_db(pristine_db, store.DB_PATH)
            arms_mod.reset_state(orch, CognitiveState(spirit_name=name, axiom=axiom))
            return done

        async def runner(item, arm, given):
            CASE.update(id=item["id"], arm=arm)
            fragments = []
            if arm == "oracle":
                fragments = [arms_mod.one_memory(item["gold_record"])]
            elif arm == "neutral":
                fragments = [arms_mod.one_memory(given["neutral"])]
            elif arm == "plain":
                k = len(arms_mod.uncapture(given["capture"]["channels"])["memory_fragments"] or [])
                fragments = plain_passages(store, arms_mod, item["question"], k)
            ctx.update(mode=arm, given=given, fragments=fragments, log=[], capture=None)
            answer = await orch.run_cycle(item["question"], input_type="human", founder_canon=False)
            await asyncio.sleep(2)   # let the turn's own background posts land before the next restore
            res = {"answer": answer, "hooked": [n for n, _ in ctx["log"]]}
            if arm == "in":
                res["capture"] = {"channels": ctx["capture"]} if ctx.get("capture") else None
            return res

        summary = await paired_replay.arun_paired(
            items, runner, out, arms=tuple(x for x in arms if x not in EXTRA_ARMS),
            extra_arms=tuple(x for x in arms if x in EXTRA_ARMS),
            stratum=lambda i: (i["class"], i["band"]), limit_s=limit_s, restore=restore)
        try:
            await orch.stop_background()
        except Exception:
            pass
        arms_mod.uninstall(orch, saved)
        summary["lab_dir"] = str(lab)
        summary["restore_failed"] = sorted(set(folder.failed))   # a file not put back carries one case into the next

    with open(out / "posts.jsonl", "a", encoding="utf-8") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False, default=str) + "\n" for r in POSTS)
    with open(out / "acts.jsonl", "a", encoding="utf-8") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in ACTS)
    rows = paired_replay.load_rows(out / "rows.jsonl")
    (out / "answers.jsonl").write_text("".join(
        json.dumps({"id": r["id"], "arm": arms_mod.ARM_OF[r["arm"]], "answer": r.get("answer") or ""},
                   ensure_ascii=False) + "\n"
        for r in rows if r["arm"] != "in2" and r.get("chance", True)), encoding="utf-8")

    # prompt check: how many of the `in` run's history strings reach each node's prompt, per arm (counts only)
    posts = paired_replay.load_rows(out / "posts.jsonl")
    checks = []
    for item in items:
        cap_file = out / "captures" / f"{item['id']}.json"
        if not cap_file.exists():
            continue
        strings = history_strings(arms_mod.uncapture(
            json.loads(cap_file.read_text(encoding="utf-8"))["channels"]))
        for arm in arms:
            mine = [p for p in posts if p["id"] == item["id"] and p["arm"] == arm]
            nodes: dict = {}
            for p in mine:
                nodes.setdefault(p["node"] or "(outside a node)", []).append(prompt_text(p["payload"]))
            checks.append({"id": item["id"], "arm": arm, "history_strings": len(strings), "nodes": {
                n: {"posts": len(t), "chars": sum(map(len, t)),
                    "history_strings_present": sum(any(s in x for x in t) for s in strings)}
                for n, t in sorted(nodes.items())}})
    summary["prompt_checks"] = checks
    (out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
