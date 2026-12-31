"""J-6296: paired replay, a human line added vs withheld, same starting state (short horizon).

  python _lab_J-6296_contact_pairs.py run --scratch S --out O --thoughts N --deadline "2026-12-27 08:45"
  python _lab_J-6296_contact_pairs.py read --out O [--arms added,cleared,withheld]

Arm "cleared" (J-6733): as "added", then state.conversation_history is emptied before the idle thoughts, so only stored
state (memory and whatever else the human turn wrote) can carry the line.

S holds a detached worktree `wt` of HEAD and `data_pristine` (a copy of live data/, built once by
scripts/lag_harness/copy_data_fullfidelity.py). Every arm restores wt/data from it, so both arms of a pair start from the
same bytes. A child process boots the orchestrator the way run_nascence does (no background loops, no senses), runs one
human turn (added arm only), then calls InnerMonologueNode._think N times. Writes under live C:/Nascence are refused by
the lag_harness audit hook; the network is limited to the model lanes. Resumable: a finished arm is not run again.
"""
import argparse
import asyncio
import hashlib
import itertools
import json
import os
import random
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve()
THRESHOLD = 0.537  # the J-6360 cosine threshold (99th percentile of line x thought pairs)

# Written for this lab (new topics, so the withheld arm has no earlier copy of the line in memory).
LINES = [
    "I spent the morning repairing an old mechanical clock, and one tiny spring decides whether the whole thing keeps time or not.",
    "My neighbour keeps bees and says a hive can tell when its queen is failing long before any person could.",
    "I have been reading about how glass is not really a solid or a liquid, and I cannot decide what I think a thing is when it never settles.",
    "We buried my grandmother's sewing box under the plum tree today, which is what she asked for, and I still do not know why she wanted that.",
    "I tried baking sourdough again and it collapsed. I think I was so afraid of ruining it that I kept interfering with it.",
    "There is a lighthouse near here that was automated years ago, and the old keeper still walks out to it every evening.",
    "I learned that some octopuses carry coconut shells around to hide in later. That is planning for a day that has not come.",
    "A friend and I argued about whether forgiving someone means you have to trust them again. I said no, and she was hurt.",
    "The city is cutting down the avenue of poplars because their roots are breaking the water pipes.",
    "I have started learning to read old maps, the kind where the empty places are filled in with drawings of monsters.",
    "My daughter asked whether numbers would still exist if nobody was left to count, and I had no good answer for her.",
    "I watched a potter throw the same bowl forty times and keep only one. He said the other thirty-nine were not wasted.",
]

FLAGS_SKIP = re.compile(r"^NASCENCE_(EAR|SCREEN|EYE|WRIST_DEVICE|CODE_HAND|ERRAND_HAND|TRAVIS_BODY|DRAWING_RENDER|"
                        r"IMAGE_|HOT_STALL|EYE_)")
ALLOWED = {("127.0.0.1", p) for p in (11433, 11440, 11442, 11445)} | {("LAN-HOST", p) for p in (11437, 11438, 11441, 11444)}


def launcher_flags():
    # by file path: importing `core` here would put the main tree's package in front of the worktree's
    import importlib.util
    spec = importlib.util.spec_from_file_location("_lagh_switches", r"C:\Nascence\core\switches_file.py")
    switches = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(switches)
    return {name: value for name, value in switches.parse().items() if not FLAGS_SKIP.match(name)}


# ------------------------------------------------------------------------------------------------ child
def child(a):
    scratch = Path(os.environ["LAGH_SCRATCH"])
    wt = scratch / os.environ["LAGH_WT"]
    os.environ.update(launcher_flags())
    sys.path.insert(0, str(wt / "scripts" / "lag_harness"))
    import _prelude  # noqa: F401  (audit hook, chdir to wt, profile/store asserted under wt)

    posts, refused = {}, {}

    def check_addr(addr):
        if isinstance(addr, tuple) and len(addr) >= 2:
            host = "127.0.0.1" if addr[0] in ("localhost", "::1") else addr[0]
            if (host, addr[1]) in ALLOWED:
                return
            if host == "127.0.0.1" and addr[1] >= 49152:   # asyncio's own self-pipe
                return
            refused[f"{host}:{addr[1]}"] = refused.get(f"{host}:{addr[1]}", 0) + 1
            raise ConnectionRefusedError(f"J-6296 lab: {host}:{addr[1]} is not a model lane")

    def hook(event, args):
        if event == "socket.connect":
            check_addr(args[1])

    sys.addaudithook(hook)
    import asyncio.windows_events as we
    orig_connect = we.IocpProactor.connect

    def proactor_connect(self, conn, address):
        check_addr(address)
        return orig_connect(self, conn, address)

    we.IocpProactor.connect = proactor_connect

    # common random numbers: the same prompt, at its n-th repeat, gets the same model seed in both arms
    import aiohttp
    seen = {}
    orig_post = aiohttp.ClientSession.post

    def post(self, url, *p, **k):
        u = str(url)
        port = u.split("//")[-1].split("/")[0]
        posts[port] = posts.get(port, 0) + 1
        j = k.get("json")
        if isinstance(j, dict) and ("messages" in j or "prompt" in j):
            key = hashlib.sha256(json.dumps([j.get("messages"), j.get("prompt")], sort_keys=True, default=str).encode()).hexdigest()
            seen[key] = seen.get(key, 0) + 1
            seed = int(hashlib.sha256(f"{a.pair}|{key}|{seen[key]}".encode()).hexdigest()[:7], 16)
            j = dict(j)
            if "options" in j:
                j["options"] = dict(j["options"], seed=seed)
            else:
                j["seed"] = seed
            k["json"] = j
        return orig_post(self, url, *p, **k)

    aiohttp.ClientSession.post = post

    import logging
    logging.basicConfig(level=logging.INFO, filename=a.out + ".log", filemode="w", encoding="utf-8",
                        format="%(asctime)s [%(name)s] %(message)s")
    sys.path.insert(0, str(wt / "scripts"))
    random.seed(6296 + a.pair)
    import sqlite3
    from core.memory import store
    db = str(store.DB_PATH)
    data = wt / "data"

    def line_counts():
        out = {}
        for f in data.glob("*.jsonl"):
            with open(f, "rb") as fh:
                out[f.name] = sum(1 for _ in fh)
        return out

    def max_rowid():
        c = sqlite3.connect(db)
        try:
            return c.execute("select coalesce(max(rowid),0) from memory_fragments").fetchone()[0]
        finally:
            c.close()

    async def main():
        import run_nascence as rn
        from core.memory.store import init_db
        from core.schema import CognitiveState
        from core.orchestrator import Orchestrator
        init_db()
        for fn in (getattr(rn, "prewarm_recall_pool", None),):
            if fn:
                fn()
        name, axiom = rn.load_identity()
        state = CognitiveState(spirit_name=name, axiom=axiom)
        rn._restore_affect(state)
        rn._restore_conversation_state(state)
        rn._restore_intentions(state)
        nodes = rn.build_nodes()

        orch = Orchestrator(state=state, nodes=nodes)
        mono = nodes["monologue"]
        from core import sleep_pressure as sp
        mono._census_state = state
        mono._current_gap = 120.0
        mono._bored_streak = 0
        mono._last_math_session_ts = 0.0
        mono._last_wake_ts = sp.last_fire_ts(default=time.time())
        res = {"pair": a.pair, "arm": a.arm, "line": LINES[a.pair], "thoughts": [], "errors": [], "human_reply": None}
        before_counts, start_row = line_counts(), max_rowid()
        if a.arm in ("added", "cleared", "internal"):   # internal = same words, not from a person (his own cycle type)
            t0 = time.time()
            try:
                res["human_reply"] = await orch.run_cycle(LINES[a.pair], input_type="internal" if a.arm == "internal" else "human")
            except Exception as e:
                res["errors"].append("human: " + repr(e)[:300])
            res["human_s"] = round(time.time() - t0, 1)
        after_human_row = max_rowid()
        if a.arm == "cleared":
            state.conversation_history.clear()
        res["history_len_before_think"] = len(state.conversation_history or [])
        t_start = time.time()
        seen_ts = {(x.get("ts"), x.get("thought")) for x in state.recent_inner_thoughts}
        for i in range(a.thoughts):
            if time.time() - t_start > a.arm_budget:
                res["errors"].append(f"arm budget reached after {i} calls")
                break
            t0 = time.time()
            try:
                await asyncio.wait_for(mono._think(state), timeout=600)
            except Exception as e:
                res["errors"].append(f"think {i}: {e!r}"[:300])
            new = [x for x in state.recent_inner_thoughts if (x.get("ts"), x.get("thought")) not in seen_ts]
            for x in new:
                seen_ts.add((x.get("ts"), x.get("thought")))
                res["thoughts"].append({"i": i, "thought": x.get("thought"), "about": str(x.get("about"))[:200]})
            res.setdefault("call_s", []).append(round(time.time() - t0, 1))
        await asyncio.sleep(20)
        try:
            await asyncio.wait_for(orch.stop_background(), timeout=120)
        except Exception as e:
            res["errors"].append("stop: " + repr(e)[:200])
        c = sqlite3.connect(db)
        res["fragments"] = [{"after_human": r[0] > after_human_row, "origin": r[1], "input_type": r[2], "content": r[3]}
                            for r in c.execute("select rowid,origin,input_type,content from memory_fragments where rowid>? "
                                               "order by rowid", (start_row,))]
        c.close()
        after_counts = line_counts()
        res["jsonl_added"] = {k: v - before_counts.get(k, 0) for k, v in after_counts.items() if v != before_counts.get(k, 0)}
        res["jsonl_rows"] = {}
        for fname, n in res["jsonl_added"].items():
            if n > 0 and n <= 400 and not fname.startswith(("llm_", "thought_station", "idle_prompt")):
                with open(data / fname, encoding="utf-8", errors="replace") as fh:
                    res["jsonl_rows"][fname] = fh.read().splitlines()[-n:]
        res["posts"], res["refused"] = posts, refused
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)

    asyncio.run(main())
    os._exit(0)   # background executor threads must not keep the arm alive


# ------------------------------------------------------------------------------------------------ parent
def run(a):
    scratch, out = Path(a.scratch).resolve(), Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    wt, pristine = scratch / "wt", scratch / "data_pristine"
    deadline = datetime.strptime(a.deadline, "%Y-%m-%d %H:%M").timestamp()
    durations = []
    for pair in range(a.pairs):
        arms = a.arms.split(",") if a.arms else ["added", "withheld"]
        arms = arms if pair % 2 == 0 else arms[::-1]
        need = [x for x in arms if not (out / f"pair{pair:02d}_{x}.json").exists()]
        if not need:
            continue
        # never start a pair that cannot finish both arms
        per_arm = max(durations) if durations else a.arm_budget
        if time.time() + per_arm * len(need) * 1.1 > deadline:
            print(f"stop before pair {pair}: not enough time before the deadline", flush=True)
            break
        for arm in need:
            r = subprocess.run(["robocopy", str(pristine), str(wt / "data"), "/MIR", "/NFL", "/NDL", "/NJH", "/NJS", "/NP",
                                "/R:1", "/W:1", "/XJ"], capture_output=True)
            if r.returncode >= 8:
                sys.exit(f"robocopy failed {r.returncode}")
            res = out / f"pair{pair:02d}_{arm}.json"
            tmp = scratch / f"res_{pair:02d}_{arm}.json"
            if tmp.exists():
                tmp.unlink()
            env = dict(os.environ, LAGH_SCRATCH=str(scratch), LAGH_WT="wt", PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
            t0 = time.time()
            limit = min(a.arm_budget + 900, max(60.0, deadline - time.time()))
            try:
                p = subprocess.run([sys.executable, str(HERE), "child", "--pair", str(pair), "--arm", arm, "--thoughts",
                                    str(a.thoughts), "--arm-budget", str(a.arm_budget), "--out", str(tmp)],
                                   env=env, cwd=str(wt), capture_output=True, text=True, errors="replace", timeout=limit)
                err = p.stderr[-2000:]
            except subprocess.TimeoutExpired:
                err = "timeout"
            if not tmp.exists():
                print(f"pair {pair} {arm}: FAILED\n{err}", flush=True)
                sys.exit(2)
            res.write_bytes(tmp.read_bytes())
            log = Path(str(tmp) + ".log")
            if log.exists():
                (out / f"pair{pair:02d}_{arm}.log").write_bytes(log.read_bytes())
            d = json.loads(res.read_text(encoding="utf-8"))
            durations.append(time.time() - t0)
            print(f"{datetime.now():%H:%M} pair {pair} {arm}: {durations[-1]:.0f}s thoughts={len(d['thoughts'])} "
                  f"errors={len(d['errors'])} posts={d['posts']} refused={d['refused']}", flush=True)


def read(a):
    import numpy as np
    sys.path.insert(0, str(HERE.parent.parent))
    from core.memory import store  # embedder only
    out = Path(a.out)

    def unit(texts):
        v = np.vstack(store._embed_batch(texts)).astype(np.float32)
        return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)

    stop = set("about after again always because before being could every might never other their there these thing "
               "think those where which while would still should something nothing really".split())
    words = lambda s: set(re.findall(r"[a-z]{5,}", s.lower())) - stop
    names_in = a.arms.split(",") if a.arms else ["added", "withheld"]
    contrasts = list(itertools.combinations(names_in, 2))
    rows = []
    for pair in range(len(LINES)):
        fs = {x: out / f"pair{pair:02d}_{x}.json" for x in names_in}
        if not all(f.exists() for f in fs.values()):
            continue
        d = {x: json.loads(f.read_text(encoding="utf-8")) for x, f in fs.items()}
        h = unit([LINES[pair]])[0]
        n = min(len(d[x]["thoughts"]) for x in d)
        if n == 0:
            continue
        row = {"pair": pair, "n_common": n}
        for x in d:
            th = [t["thought"] for t in d[x]["thoughts"]][:n]
            sim = unit(th) @ h
            row[x] = {"share_over": float((sim >= THRESHOLD).mean()), "mean_cos": float(sim.mean()),
                      "max_cos": float(sim.max()), "word_share": float(np.mean([bool(words(t) & words(LINES[pair])) for t in th])),
                      "question_share": float(np.mean(["?" in t for t in th])), "n_all": len(d[x]["thoughts"])}
            for k, v in d[x]["jsonl_added"].items():
                row[x].setdefault("files", {})[k] = v
        rows.append(row)
    rng = np.random.default_rng(6296)

    def ci(v):
        v = np.array(v, dtype=float)
        b = v[rng.integers(0, len(v), (20000, len(v)))].mean(axis=1)
        return f"{v.mean():+.4f} [{np.quantile(b, .025):+.4f}, {np.quantile(b, .975):+.4f}] up {int((v > 0).sum())} down {int((v < 0).sum())}"

    print(f"pairs {len(rows)}; thoughts compared per arm: {[r['n_common'] for r in rows]}")
    if not rows:
        return
    for m in ("share_over", "mean_cos", "max_cos", "word_share", "question_share"):
        print(f"{m}: " + " ".join(f"{x} {np.mean([r[x][m] for r in rows]):.4f}" for x in names_in))
        for x, y in contrasts:
            print(f"    {x}-{y} {ci([r[x][m] - r[y][m] for r in rows])}")
    names = sorted({k for r in rows for x in names_in for k in r[x].get("files", {})})
    for k in names:
        for x, y in contrasts:
            diff = [r[x].get("files", {}).get(k, 0) - r[y].get("files", {}).get(k, 0) for r in rows]
            print(f"rows {k}: {x}-{y} {ci(diff)}")
    (out / "pairs_summary.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "child", "read"))
    ap.add_argument("--scratch")
    ap.add_argument("--out")
    ap.add_argument("--pair", type=int, default=0)
    ap.add_argument("--arm", default="added")
    ap.add_argument("--pairs", type=int, default=len(LINES))
    ap.add_argument("--thoughts", type=int, default=30)
    ap.add_argument("--arm-budget", type=float, default=1500)
    ap.add_argument("--deadline")
    ap.add_argument("--arms")
    args = ap.parse_args()
    {"run": run, "child": child, "read": read}[args.cmd](args)
