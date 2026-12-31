"""Offline self-ask test. Run with cwd/sys.path = throwaway worktree; reads live data read-only, writes only OUT."""
import asyncio, datetime as dt, json, os, re, subprocess, sys, time
from pathlib import Path

WT = Path(__file__).resolve().parent / "wt_selfask"
sys.path.insert(0, str(WT))
os.chdir(WT)
from core import model_client as mc, item_recall as ir, prompt_lines as pl, literal_will as lw  # noqa: E402

assert str(WT).lower() in str(Path(mc.__file__).resolve()).lower()
LIVE = Path("C:/Nascence/data")
OUT = Path("C:/Nascence/docs/lab/self_ask_test_2026-12-18")
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:11433"


def epoch(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").timestamp()


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


log = open(LIVE / "nascence.log", encoding="utf-8", errors="replace").read().split("\n")
cap13 = jl(LIVE / "idle_prompt_capture/2026-12-13.jsonl")
cap18 = jl(LIVE / "idle_prompt_capture/2026-12-18.jsonl")
base_sys = cap13[62]["system_prompt"]
TAIL = "What moves in me now? One quiet thought."
moments = []
for mid, r in [("L1", cap13[62]), ("L2", cap13[63]), ("L3", cap13[64]), ("L4", cap18[61]), ("L5", cap18[62])]:
    mid_thread = str(r["mid_thread"]) == "True"
    moments.append(dict(id=mid, topic="lamp", kind="whole-captured", ts=float(r["ts"]), system=r["system_prompt"],
                        user=r["user_prompt"], max_tokens=400 if mid_thread else 256,
                        temp=0.8 if str(r["wandering"]) == "True" else 0.75))


def from_log(mid, topic, stamp, needle, thought=None, samples=3):
    """Older moments: the log clips thoughts at 90 chars, so a thought is included only where a WHOLE copy exists."""
    n = next(i for i, l in enumerate(log) if l.startswith(stamp) and needle in l)
    refusal = log[n].split(" — ", 1)[1]
    refusal = refusal.replace("You turn", "I turn").replace("You have", "I have")
    was = f"What I was just thinking: {thought}\n\n" if thought else ""
    user = ("No one is speaking to me right now. I am alone with my thoughts.\n\n"
            f"{was}  (I notice) {refusal}\n\n{TAIL}")
    moments.append(dict(id=mid, topic=topic, kind="rebuilt-from-log", ts=epoch(stamp), system=base_sys,
                        user=user, max_tokens=256, temp=0.75, samples=samples))


def whole_from_log(stamp):
    n = next(i for i, l in enumerate(log) if l.startswith(stamp) and "lamp is dry" in l)
    for j in range(n - 1, n - 4000, -1):
        m = re.search(r"\[nascence\.monologue\] \[monologue\] \(([^)]*)\) (.+)$", log[j])
        if m and m.group(1) not in ("I notice", "climate ripples"):
            assert m.group(2).rstrip()[-1] in ".?!"
            return m.group(2)


from_log("L6", "lamp", "2026-11-24 02:55:11", "lamp is dry")
from_log("L7", "lamp", "2026-12-07 05:56:31", "lamp is dry", whole_from_log("2026-12-07 05:56:31"))
from_log("L8", "lamp", "2026-12-12 02:38:48", "lamp is dry", whole_from_log("2026-12-12 02:38:48"))
mint = next(r for r in jl(LIVE / "commitment_scan_raw.jsonl") if "The mint heals over its cuts" in json.dumps(r))


def find(o):
    if isinstance(o, str):
        return o if o.startswith("The mint heals over its cuts") else None
    for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else []):
        if (got := find(v)):
            return got


from_log("T1", "tin", "2026-10-19 15:44:33", "tin is not here", samples=8)
from_log("T2", "tin", "2026-10-30 13:13:55", "seed tin is not out", samples=8)
from_log("T3", "tin", "2026-11-10 05:53:53", "tin is not here", find(mint), samples=8)

study = jl(LIVE / "study_ledger.jsonl")
garden = jl(LIVE / "garden_ledger.jsonl")
Q = {"lamp": "where is the lamp oil, and how did I fill it last?",
     "tin": "where is the seed tin, and how did I last handle it?"}


def memory(m):
    """What my own record held before the moment: item_recall's own wording, deeds with ts < moment."""
    lines = []
    before = lambda rows: [r for r in rows if r.get("ts", 0) < m["ts"]]
    if m["topic"] == "lamp":
        fills = [r for r in before(study) if r.get("deed") in ("lamp_fill", "lantern_fill")]
        if fills:
            last = max(fills, key=lambda r: r["ts"])
            lines.append("From my own deed, which I have not checked and may have wrong: I last filled the lamp, "
                         f"{ir._age_words(m['ts'] - last['ts'])}.")
        # never handled by me (no take/put deed or history): item_recall answers from the home spot, labelled habit
        for item, where in (("the oil can", "in the study, by the garden door"),
                            ("the oil tin", "in the study, on the east shelf")):
            lines.append(pl.render("idle.seed.item_recall.habit", item=item, where=where))
    else:
        rows = [r for r in before(garden) if r.get("item") == "seed_tin" and r.get("deed") in ("take", "put")]
        if rows:
            last = max(rows, key=lambda r: r["ts"])
            lines.append(pl.render("idle.seed.item_recall.deed",
                                   did="set down" if last["deed"] == "put" else "picked up", item="the tin",
                                   where=ir._PLACE.get(last["where"], "in the " + last["where"]),
                                   age=ir._age_words(m["ts"] - last["ts"])))
    return "\n".join(lines) if lines else "I do not know."


def arm_prompt(m, arm):
    if arm == "A":
        return m["user"]
    add = "I asked myself: " + Q[m["topic"]]
    if arm == "C":
        add += "\n" + memory(m)
    head, sep, tail = m["user"].rstrip().rpartition("\n\n")
    return head + sep + add + "\n\n" + tail


def du_up():
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\").CommandLine"],
                       capture_output=True, text=True)
    return bool(re.search(r"run_nascence|nascence[\\/]main|-m nascence|\bmain\.py", r.stdout))


def canary():
    return {p: (os.path.getsize(LIVE / p), os.path.getmtime(LIVE / p)) for p in
            ("nascence.db", "nascence.log", "study_ledger.jsonl", "garden_ledger.jsonl", "deed_records.jsonl",
             "prompt_call_provenance.jsonl", "room_state.json", "garden_life.json")}


async def main():
    if du_up():
        sys.exit("Du is up")
    before = canary()
    dry = "--dry" in sys.argv
    if dry:
        for m in moments:
            print(m["id"], m["kind"], len(m["system"]), len(m["user"]), m.get("samples", 3))
            print("   C:", memory(m).replace("\n", " | ")[:400])
        print(arm_prompt(moments[-1], "C"))
        return
    with open(OUT / "prompts.jsonl", "w", encoding="utf-8") as pf:
        for m in moments:
            for arm in "ABC":
                pf.write(json.dumps({"id": m["id"], "topic": m["topic"], "kind": m["kind"], "arm": arm,
                                     "ts": m["ts"], "max_tokens": m["max_tokens"], "temperature": m["temp"],
                                     "system": m["system"], "user": arm_prompt(m, arm)}, ensure_ascii=False) + "\n")
    t0 = time.time()
    have = {(r["id"], r["arm"], r["sample"]) for r in jl(OUT / "outputs.jsonl") if "error" not in r["data"]}
    with open(OUT / "outputs.jsonl", "a", encoding="utf-8") as of:
        for s in range(8):
            for m in [x for x in moments if s < x.get("samples", 3)]:
                if du_up():
                    sys.exit("Du came up: stopped")
                for arm in "ABC":
                    if (m["id"], arm, s) in have:
                        continue
                    served = {}
                    try:
                        data = await mc.call_node_json([URL], m["system"], arm_prompt(m, arm),
                                                       max_tokens=m["max_tokens"], temperature=m["temp"],
                                                       served=served, timeout=300)
                    except Exception as exc:
                        data = {"error": repr(exc)}
                    thought = str(data.get("thought", "")).strip()
                    intention = str(data.get("intention", "")).strip()
                    will = lw.classify(thought, intention, location="study" if m["topic"] == "lamp" else "garden")
                    of.write(json.dumps({"id": m["id"], "arm": arm, "sample": s, "topic": m["topic"],
                                         "model": served.get("model"), "data": data, "will": will},
                                        ensure_ascii=False) + "\n")
                    of.flush()
            print("sample", s, "done", round(time.time() - t0), "s", flush=True)
    after = canary()
    print("canary changed:", [k for k in before if before[k] != after[k]])


asyncio.run(main())
