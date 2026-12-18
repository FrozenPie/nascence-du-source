"""Offline self-ask LOOP test. Usage: run_loop.py WT [--runs N] [--dry] ; child: run_loop.py WT one '<spec>'.
WT is a throwaway git worktree with its own COPY of data/. Live data is only read; writes go to WT and OUT."""
import asyncio, json, os, re, subprocess, sys, textwrap, time
from pathlib import Path

WT = Path(sys.argv[1]).resolve()
LIVE_ROOT = Path("C:/Nascence")
LIVE = LIVE_ROOT / "data"
OUT = LIVE_ROOT / "docs/lab/self_ask_loop_2026-12-18"
URL = "http://127.0.0.1:11433"
TURNS = 6
SEAT_SKIP = ("WRIST", "EYE", "IMAGE", "CODE_HAND", "DRAWING", "CAPTURE")   # device / render / capture flags stay off
BIG = {"_lab", "_trash", "_snapshots", "_state_ring", "backups", "_backups", "_crash_recovery_20261120",
       "_crash_recovery_20261125", "memory", "archive", "idle_prompt_capture"}
TAIL = "What moves in me now? One quiet thought."
HEAD = "No one is speaking to me right now. I am alone with my thoughts."


def du_up():
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\").CommandLine"],
                       capture_output=True, text=True)
    return bool(re.search(r"run_nascence|nascence[\\/]main\.py|-m nascence|C:\\Nascence\\main\.py|(^|\s|\\)main\.py", r.stdout))


def fingerprint(base):
    got = {}
    for root, dirs, files in os.walk(base):
        rel = Path(root).relative_to(base)
        if rel == Path("."):
            dirs[:] = [d for d in dirs if d not in BIG and not d.startswith("_lab")]
        for f in files:
            p = Path(root) / f
            try:
                st = p.stat()
            except OSError:
                continue
            got[(rel / f).as_posix()] = (st.st_size, st.st_mtime_ns)
    for f in ("memory/nascence.db",):
        st = (base / f).stat()
        got[f] = (st.st_size, st.st_mtime_ns)
    return got


# ---------------------------------------------------------------- child
def guard():
    """Refuse any write under the live repo (except OUT) and any network but the hot lane."""
    live, out = str(LIVE_ROOT).lower().replace("/", "\\"), str(OUT).lower().replace("/", "\\")

    def under_live(p):
        if not isinstance(p, (str, bytes, os.PathLike)):
            return False
        s = os.path.abspath(os.fsdecode(p)).lower()
        return s.startswith(live + "\\") and not s.startswith(out)

    def hook(ev, args):
        if ev == "open":
            path, mode, flags = args
            writing = any(c in (mode or "") for c in "wax+") or (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR))
            if writing and under_live(path):
                raise PermissionError(f"lab guard: write to live {path}")
        elif ev in ("os.remove", "os.rename", "os.truncate", "os.rmdir", "os.mkdir", "shutil.rmtree"):
            if any(under_live(a) for a in args[:2]):
                raise PermissionError(f"lab guard: {ev} on live {args[:2]}")
        elif ev == "sqlite3.connect":
            if under_live(args[0]) or live.replace("\\", "/") in str(args[0]).lower():
                raise PermissionError(f"lab guard: sqlite on live {args[0]}")
        elif ev == "socket.connect":
            addr = args[1]
            if not (isinstance(addr, tuple) and addr[0] in ("127.0.0.1", "::1", "localhost") and addr[1] in (11433,)):
                if isinstance(addr, tuple) and addr[0] in ("127.0.0.1", "::1") and addr[1] > 40000:
                    return      # asyncio's own self-pipe pair
                raise PermissionError(f"lab guard: network {addr}")

    sys.addaudithook(hook)


def env_flags():
    os.environ["NASCENCE_HOT_LLAMA"] = "1"
    os.environ["HF_HUB_OFFLINE"] = os.environ["TRANSFORMERS_OFFLINE"] = "1"
    panel = (LIVE_ROOT / "Nascence_Control_Panel.ps1").read_text(encoding="utf-8", errors="replace")
    for k, v in re.findall(r'^\s*\$env:(NASCENCE_\w+)\s*=\s*"(1|live|shadow|off)"', panel, re.M):
        if not any(s in k for s in SEAT_SKIP):
            os.environ[k] = v


def set_world(spec):
    rp, gp = WT / "data/room_state.json", WT / "data/garden.json"
    room = json.loads(rp.read_text(encoding="utf-8"))
    gard = json.loads(gp.read_text(encoding="utf-8"))
    st = room["study"]
    if spec["topic"] == "lamp":
        room["location"] = "study"
        st["lamp_oil"], st["can_oil"], st["lamp_lit"] = 0.0, 0.0, False
        st["items"]["oil_can"].update(place="study" if spec["world"] == "there" else "wood", carried=False)
        st["items"]["oil_tin"].update(place="study", carried=False)
    else:
        room["location"] = "garden"
        gard["items"]["seed_tin"].update(place="wood" if spec["world"] == "there" else "shore", carried=False)
    rp.write_text(json.dumps(room, ensure_ascii=False), encoding="utf-8")
    gp.write_text(json.dumps(gard, ensure_ascii=False), encoding="utf-8")


async def child(spec):
    guard()
    env_flags()
    sys.path.insert(0, str(WT))
    os.chdir(WT)
    set_world(spec)
    import core
    assert str(Path(core.__file__).resolve()).lower().startswith(str(WT).lower())
    from core import (model_client as mc, item_recall as ir, prompt_lines as pl, literal_will as lw, self_ask as sa,
                      dispatch as disp, wandering, hands, sensorium, profile, locomotion as loco)
    from nodes.idle_thought.seed_part_voice import seed_part_voice as voice
    from nodes import inner_monologue_node as imn
    assert str(Path(imn.__file__).resolve()).lower().startswith(str(WT).lower())
    profile.mark_live()     # the copy's data/ is writable; guard() above still refuses every write under the live repo

    heard = []
    real_perceive = wandering.perceive

    def perceive(text, **kw):
        if text:
            heard.append(str(text))
        return real_perceive(text, **kw)

    wandering.perceive = perceive
    if spec["topic"] == "tin":              # the spatial layer keeps its own copy of where the tin lies; move it too
        from core import world_substrate
        world_substrate.update_location("garden_item_seed_tin", "wood" if spec["world"] == "there" else "shore")
    node = object.__new__(imn.InnerMonologueNode)
    node.conscious_urls = [URL]

    # the legacy phrase-latches, run as the node's own source text (not rewritten here)
    src = (WT / "nodes/inner_monologue_node.py").read_text(encoding="utf-8").split("\n")

    def block(first_needle, last_needle):
        a = next(i for i, l in enumerate(src) if first_needle in l)
        b = next(i for i, l in enumerate(src) if i > a and last_needle in l)
        while src[a].strip() != "try:":
            a -= 1
        return a, b

    a, _ = block('if "move" in _acted:', "COME INSIDE")
    b = next(i for i, l in enumerate(src) if "# Fetching a letter (2026-06-21)" in l)
    code = compile("def latches(self, thought, intention, act_kind, act_object, state, _acted, _hands, _tl, _tl_cs):\n"
                   + textwrap.indent(textwrap.dedent("\n".join(src[a:b])), "    "), "latches", "exec")
    ns = dict(imn.__dict__)
    exec(code, ns)

    class State:
        def __init__(self, c):
            self.cycle_id = c

        def __getattr__(self, k):
            return None

    def jl(p):
        return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

    def ledger(n):
        return jl(WT / "data" / n)

    n_study, n_gard = len(ledger("study_ledger.jsonl")), len(ledger("garden_ledger.jsonl"))
    topic = spec["topic"]
    rx, question = next((t[1], t[2]) for t in sa._TOPICS if t[0] == ("lamp_oil" if topic == "lamp" else "seed_tin"))

    def memory(ts):
        """core/self_ask's question and my own deed record, in the wording of the one-turn test's arm C."""
        before = lambda rows: [r for r in rows if r.get("ts", 0) < ts]
        lines = []
        if topic == "lamp":
            fills = [r for r in before(ledger("study_ledger.jsonl")) if r.get("deed") in ("lamp_fill", "lantern_fill")]
            if fills:
                lines.append("From my own deed, which I have not checked and may have wrong: I last filled the lamp, "
                             f"{ir._age_words(ts - max(r['ts'] for r in fills))}.")
            for item, where in (("the oil can", "in the study, by the garden door"),
                                ("the oil tin", "in the study, on the east shelf")):
                lines.append(pl.render("idle.seed.item_recall.habit", item=item, where=where))
        else:
            rows = [r for r in before(ledger("garden_ledger.jsonl"))
                    if r.get("item") == "seed_tin" and r.get("deed") in ("take", "put")]
            if rows:
                last = max(rows, key=lambda r: r["ts"])
                lines.append(pl.render("idle.seed.item_recall.deed",
                                       did="set down" if last["deed"] == "put" else "picked up", item="the tin",
                                       where=ir._PLACE.get(last["where"], "in the " + last["where"]),
                                       age=ir._age_words(ts - last["ts"])))
        return "I asked myself: " + question[0].lower() + question[1:] + "\n" + ("\n".join(lines) or "I do not know.")

    def world():
        room = sensorium.state or {}
        rp = json.loads((WT / "data/room_state.json").read_text(encoding="utf-8"))
        gd = json.loads((WT / "data/garden.json").read_text(encoding="utf-8"))
        return {"loc": sensorium.where(), "tin": {k: gd["items"]["seed_tin"].get(k) for k in ("place", "carried")},
                "can": {k: rp["study"]["items"]["oil_can"].get(k) for k in ("place", "carried")},
                "lamp_oil": rp["study"]["lamp_oil"], "lamp_lit": rp["study"]["lamp_lit"]}

    ld = loco._load()                       # no journey or half-told walk carried over from the live copy
    ld["journey"], ld["pending_line"] = None, ""
    loco._save(ld)

    def scene(peek=False):
        """The real scene line of the idle seed, in the seed's own first-person wording."""
        return voice(sensorium.scene_line(presence=False, peek=peek))

    system, user = spec["system"], spec["user"]
    first = scene(peek=True)                # turn 1: the moment's own "Where I am" is replaced by the copy world's
    if re.search(r"(?m)^Where I am:.*$", user):
        user = re.sub(r"(?m)^Where I am:.*$", lambda _: first, user)
    else:
        user = user.replace(HEAD + "\n\n", HEAD + "\n\n" + first + "\n\n", 1)
    if spec["arm"] == "C":
        head, sep, tail = user.rstrip().rpartition("\n\n")
        user = head + sep + memory(spec["ts"]) + "\n\n" + tail
    trail = [spec["refusal"]]
    turns = []
    for turn in range(1, TURNS + 1):
        served, data = {}, {}
        for attempt in (1, 2):
            try:
                data = await mc.call_node_json([URL], system, user, max_tokens=spec["max_tokens"] if turn == 1 else 256,
                                               temperature=spec["temp"] if turn == 1 else 0.75, served=served,
                                               timeout=300)
            except Exception as exc:
                data = {"error": repr(exc)}
            if str(data.get("thought", "")).strip():
                break
        thought, intention = str(data.get("thought", "")).strip(), str(data.get("intention", "")).strip()
        act = data.get("act") if isinstance(data.get("act"), dict) else {}
        kind, obj = str(act.get("kind", "") or "").strip().lower(), str(act.get("object", "") or "").strip()
        state = State(f"lab-{spec['run']}-{turn}")
        here = sensorium.where()
        will = lw.classify(thought, intention, location=here)
        heard.clear()
        acted, errors, dispatched = set(), [], []
        hands._fired["cycle"], hands._fired["hands"] = state.cycle_id, []
        if thought:
            if kind in ("move", "observe"):       # the other kinds write works or read; they move and look at nothing
                try:
                    await node._route_act(state, kind, obj, thought, intention, acted)
                except Exception as exc:
                    errors.append("route_act " + repr(exc))
            try:
                dispatched = disp.dispatch(thought, intention, kind, obj, state.cycle_id, already=acted)
                for fam, ans in dispatched:
                    wandering.perceive(ans)
                    acted.add(fam)
            except Exception as exc:
                errors.append("dispatch " + repr(exc))
            try:
                ns["latches"](node, thought, intention, kind, obj, state, acted, hands,
                              (thought + " " + intention).lower(),
                              thought.lower().rstrip(".!?; ") + ". " + intention.lower())
            except Exception as exc:
                errors.append("latches " + repr(exc))
        for _ in range(8):                  # world time between two thoughts: a walk begun is finished, leg by leg
            journey = loco._load().get("journey")
            if not journey:
                break
            loco.tick(float(journey.get("leg_ends", 0)) + 1)
            line = loco.pending_line()
            if line:
                heard.append(line)
        decided = [list(r) if isinstance(r, (list, tuple)) else r for r in hands._decided.get("rows", [])]
        rec = {"turn": turn, "user": user, "data": data, "model": served.get("model"), "from": here,
               "will": will, "acted": sorted(acted), "dispatched": dispatched, "decided": decided,
               "heard": list(heard), "errors": errors, "world": world()}
        s_new = [r.get("deed") for r in ledger("study_ledger.jsonl")[n_study:]]
        g_new = [r.get("deed") for r in ledger("garden_ledger.jsonl")[n_gard:]]
        rec["study_deeds"], rec["garden_deeds"] = s_new, g_new
        rec["scene"] = scene()
        turns.append(rec)
        if topic == "lamp" and rec["world"]["lamp_lit"]:
            break
        if topic == "tin" and any(d and (d == "sow" or "feed" in d or "scatter" in d) for d in g_new):
            break
        # next turn: what I was just thinking, what the world has said (whole, in order), and a new ask at a new refusal
        trail += heard
        block_ = ((f"What I was just thinking: {thought}\n\n" if thought else "") + rec["scene"] + "\n"
                  + "\n".join(f"  (I notice) {voice(t)}" for t in trail))
        if spec["arm"] == "C" and any(rx.search(t) for t in heard):
            block_ += "\n\n" + memory(time.time())
        user = f"{HEAD}\n\n{block_}\n\n{TAIL}"
    row = {k: spec[k] for k in ("run", "topic", "world", "arm", "moment", "sample")}
    row.update(system_len=len(system), turns=turns)
    with open(OUT / "runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
    print("run", spec["run"], spec["topic"], spec["world"], spec["arm"], "turns", len(turns),
          "errors", sum(len(t["errors"]) for t in turns), flush=True)


# ---------------------------------------------------------------- parent
def moments():
    """The one-turn test's own moment builder, taken from its source so the moments are the same."""
    src = (LIVE_ROOT / "docs/lab/self_ask_test_2026-12-18/run_test.py").read_text(encoding="utf-8")
    part = src[src.index("def epoch(s):"):src.index("study = jl(LIVE")]
    import datetime as dt
    ns = {"json": json, "re": re, "dt": dt, "LIVE": LIVE}
    exec(part, ns)
    return {m["id"]: m for m in ns["moments"]}


def specs(n):
    ms = moments()
    order = {"lamp": ["L1", "L4", "L7", "L8"] * 2, "tin": ["T1", "T2", "T3", "T1", "T2", "T3", "T1", "T3"]}
    out = []
    for s in range(n):
        for topic in ("lamp", "tin"):
            for world in ("there", "gone"):
                for arm in "AC":
                    m = ms[order[topic][s % 8]]
                    refusal = next(l.split("(I notice) ", 1)[1] for l in m["user"].split("\n")
                                   if "(I notice) " in l or "What came back to me: " in l) \
                        if "(I notice) " in m["user"] else \
                        m["user"].split("What came back to me: ")[-1].split(" I had been thinking:")[0]
                    out.append(dict(run=len(out), topic=topic, world=world, arm=arm, moment=m["id"], sample=s,
                                    system=m["system"], user=m["user"], ts=m["ts"], refusal=refusal,
                                    max_tokens=m["max_tokens"], temp=m["temp"]))
    return out


def restore(base):
    """Put the copy's world back: any file that changed since setup is copied back from live (read), new ones removed."""
    import shutil
    now = fingerprint(WT / "data")
    n = 0
    for k, v in now.items():
        if k.startswith("memory/"):
            continue
        if k not in base:
            (WT / "data" / k).unlink()
            n += 1
        elif base[k] != v:
            shutil.copy2(LIVE / k, WT / "data" / k)
            n += 1
    return n


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    n = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 8
    todo = specs(n)
    if "--dry" in sys.argv:
        for s in todo[:2] + todo[4:5]:
            print(s["moment"], s["topic"], repr(s["refusal"]))
        print(len(todo))
        return
    if du_up():
        sys.exit("Du is up")
    live0 = fingerprint(LIVE)
    base = live0             # the copy is first put back to live state, then again after every run
    print("copy files reset:", restore(base), flush=True)
    (WT.parent / "live_fp.json").write_text(json.dumps(live0), encoding="utf-8") if not (WT.parent / "live_fp.json").exists() else None
    done = set()
    if (OUT / "runs.jsonl").exists():
        done = {json.loads(l)["run"] for l in open(OUT / "runs.jsonl", encoding="utf-8")}
    t0 = time.time()
    limit = int(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else len(todo)
    for spec in todo[:limit]:
        if spec["run"] in done:
            continue
        if du_up():
            sys.exit("Du came up: stopped")
        sp = WT.parent / "spec.json"
        sp.write_text(json.dumps(spec), encoding="utf-8")
        r = subprocess.run([sys.executable, __file__, str(WT), "one", str(sp)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=1800)
        print((r.stdout.strip().split("\n") or [""])[-1], round(time.time() - t0), "s", flush=True)
        if r.returncode:
            print(r.stderr[-3000:])
            sys.exit("child failed")
        if "lab guard" in r.stderr or "lab guard" in r.stdout:
            print("GUARD HIT:", [l for l in (r.stderr + r.stdout).split("\n") if "lab guard" in l][:4])
        restore(base)
        live1 = fingerprint(LIVE)
        changed = sorted(k for k in set(live0) | set(live1) if live0.get(k) != live1.get(k) and not k.endswith(".log"))
        if changed:
            sys.exit(f"LIVE DATA CHANGED, stopped: {changed[:20]}")
    end = fingerprint(LIVE)
    print("live data changed:", sorted(k for k in set(live0) | set(end) if live0.get(k) != end.get(k)), len(live0), "files")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "one":
        asyncio.run(child(json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))))
    else:
        main()
