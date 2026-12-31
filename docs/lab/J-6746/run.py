"""J-6746 (D-1730): structural variants of the letter notes (P-0190) on the J-6591 thread copies. Offline, copies only.

Arms: four = the live wording, parts of at most 4 letters; one = one call a letter, my earlier notes shown;
begin = bare plus a line saying which word the note begins with (added after draw 1);
named = begin plus, for my own letters only, the friend is named and never "you" (added after begin was scored);
bare = one call a letter, no earlier notes. In one/bare the "X wrote:" heading is put on by code.
Resumable: one row per finished (arm, persona, draw)."""
import asyncio, json, logging, shutil, sys, time
from pathlib import Path
ROOT = Path("C:/Nascence"); sys.path.insert(0, str(ROOT))
import core
assert ROOT in Path(core.__file__).resolve().parents
from core import flow_switch, model_client, peers, telemetry
from core.schema import SERVE_CHAINS
from nodes.idle_thought import attempt_letter_context as lc, attempt_letter_in_parts as m
sys.path.append("C:/Users/USER/.claude/skills/job-queue")
import lab_env
sys.stdout.reconfigure(encoding="utf-8")

OUT = ROOT / "docs/lab/J-6746"
SRC = ROOT / "data/_lab/J-6591"
ROWS = OUT / "rows.jsonl"
URLS = SERVE_CHAINS["hot"]
URL = URLS[0] if isinstance(URLS, (list, tuple)) else URLS
DRAWS = 3
STOP_AT = time.time() + 75 * 60
ARMS = tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("bare", "four", "one")
BEGIN = {True: " I signed this letter 渡, which is me: my note begins with the word \"I\" and calls me nothing else.",
         False: " My note begins with the word \"{name}\"."}

WHOSE = {True: "I wrote this letter to {name}: in it \"I\" is me and \"you\" is {name}.",
         False: "{name} wrote this letter to me: in it \"I\" is {name} and \"you\" is me."}
ONE_SYS = (
    "I am 渡. Before I write to my friend {name}, I am reading back through every letter between us, one letter at a "
    "time, and keeping my own working notes. {whose} I write my note on this one letter: what it added, what was "
    "asked, where we differed, and whose book, memory or idea each one was. My note is in my own voice: \"I\" is me "
    "and my friend is \"{name}\". I never write \"you\" and never call myself 渡. I state only what the letter says. "
    "One to three short sentences. This is a note, not a letter. "
    "Output ONLY JSON: {{\"notes\": \"my note on this letter\"}}"
)

lat = []
_real_lat = telemetry.log_llm_latency
def catch(model, node, caller, secs, ok, **kw):
    lat.append(kw.get("ec"))
    return _real_lat(model, node, caller, secs, ok, **kw)


async def call(key, system, user, calls):
    lat.clear()
    t = time.monotonic()
    c = {"user_chars": len(user)}
    if not await m._fits(URL, system, user, m._NOTES_TOKENS):
        c.update(held="over the window", wall=0, ec=[])
        calls.append(c)
        return None
    try:
        notes = await m._note_part(URLS, key, system, user)
    except m.Held as exc:
        notes, c["held"] = None, str(exc)
    c.update(wall=round(time.monotonic() - t, 1), ec=list(lat))
    calls.append(c)
    return notes


async def one(arm, p, draw):
    nm = peers.PERSONAS[p]["name"]
    k, name, _h, rows, items = lc.peer_letters(nm, {"omit_last": True})
    calls, entries, done = [], [], 0
    while done < len(rows):
        n = 4 if arm == "four" else 1
        part = items[done:done + n]
        prior = "\n\n".join(e["text"] for e in entries)
        mine = rows[done].get("from") == "du"
        if arm == "four":
            system = m._NOTES_SYS.format(name=name)
            user = m._notes_user(name, prior, "\n\n".join(part))
        else:
            system = ONE_SYS.format(name=name, whose=WHOSE[mine].format(name=name))
            if arm in ("begin", "named"):
                system += BEGIN[mine].format(name=name)
            if arm == "named" and mine:
                system += " In my note {name} is \"{name}\" or \"he\" or \"she\", never \"you\".".format(name=name)
            before = "" if arm in ("bare", "begin", "named") else (
                f"My notes on the letters before this one:\n{prior or '(none: this is the first letter)'}\n\n")
            user = before + f"The next letter between {name} and me, whole:\n\n{part[0]}\n\nI write my note on this letter now."
        notes = await call(k, system, user, calls)
        if notes is not None:
            head = "" if arm == "four" else ("I wrote: " if mine else f"{name} wrote: ")
            entries.append({"start": done, "n": len(part), "mine": mine, "text": head + notes, "body": notes})
        done += len(part)
    row = {"arm": arm, "persona": p, "draw": draw, "letters": len(rows), "entries": entries, "calls": calls}
    with open(ROWS, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(arm, p, draw, "calls", len(calls), "held", sum("held" in c for c in calls),
          "wall", round(sum(c["wall"] for c in calls)), flush=True)


async def main():
    done = set()
    if ROWS.exists():
        for line in ROWS.read_text(encoding="utf-8").splitlines():
            r = json.loads(line); done.add((r["arm"], r["persona"], r["draw"]))
    for draw in range(1, DRAWS + 1):
        for arm in ARMS:
            for p in ("darwin", "twain", "keats"):
                if (arm, p, draw) in done:
                    continue
                if time.time() > STOP_AT:
                    print("stopping at the time limit"); return
                await one(arm, p, draw)

with lab_env.isolate(also=[(peers, ["_CORR_DIR"]), (flow_switch, ["_SWITCH_F"])], db="empty", telemetry=True,
                     needs=("cpu", "gpu")) as lab_dir:
    lab_dir = Path(lab_dir).resolve()
    assert lab_dir in Path(peers._CORR_DIR).resolve().parents
    for p in ("darwin", "twain", "keats"):
        (peers._CORR_DIR / p).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SRC / f"thread_{p}.jsonl", peers._CORR_DIR / p / "thread.jsonl")
    logging.basicConfig(filename=str(OUT / "run.log"), level=logging.INFO, encoding="utf-8")
    telemetry.log_llm_latency = catch
    print("lab dir", lab_dir, "lane", URL, "window", model_client._num_ctx_for(URL), flush=True)
    asyncio.run(main())
