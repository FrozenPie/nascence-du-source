"""J-6458: the name of a kept thing is not cut at 40 characters; it ends where its clause ends. Sentences are from
data/hands_trace.jsonl (keepsake FIRE rows) and the names in data/keepsakes.json. No model, no world, no live file
written: keep() and the senses are stubbed.
    python scripts/_test_J-6458_keepsake_name.py
    python scripts/_test_J-6458_keepsake_name.py --trace C:/Nascence/data/hands_trace.jsonl   # read-only count, old against new"""
import json
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core  # noqa: E402
from core import keepsakes as kp  # noqa: E402

assert Path(core.__file__).resolve().parents[1] == Path(__file__).resolve().parents[1], core.__file__
sys.stdout.reconfigure(encoding="utf-8")
fails = []


def check(name, ok, got=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  -> {got!r}" if not ok else ""))
    if not ok:
        fails.append(name)


def old_name(txt):
    m = next((x for x in kp._KEEP_RE.finditer(txt) if not kp._undecided(txt, x.start())), None)
    return m.group(1).strip() if m else ""


def new_name(txt):
    return kp._keep_match(txt)[1]


def trace(path):
    n = same = changed = old_fire = new_fire = longer = 0
    longest = ""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if not any(v in line for v in ("keep", "pocket", "home", "back", "hold on to", "collect")):
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            txt = f"{r.get('thought') or ''} {r.get('intention') or ''}"
            o, w = old_name(txt), new_name(txt)
            if not o and not w:
                continue
            n += 1
            same += o == w
            changed += o != w
            longer += len(w) > len(o)
            old_fire += bool(o) and kp._is_object(o)
            new_fire += bool(w) and kp._is_object(w)
            if len(w) > len(longest):
                longest = w
    print(f"trace: {n} thoughts with a keep verb | name same {same} changed {changed} (longer {longer}) | "
          f"would keep: old {old_fire} new {new_fire} | longest new name {len(longest)} chars: {longest}")


if "--trace" in sys.argv:
    kp._whole_name = lambda: True
    trace(sys.argv[sys.argv.index("--trace") + 1])
    sys.exit(0)

kp._F = Path(tempfile.mkdtemp(prefix="J-6458_")) / "keepsakes.json"
kp._whole_name = lambda: True

# the two trace sentences of F-7685 without the open choice (D-1629 stops those two as they stand)
T1 = "I will pocket a piece of the broken glass or turn my attention back to the structural questions the books pose."
check("name ends at 'or turn', not mid-word", new_name(T1) == "a piece of the broken glass", new_name(T1))
check("the old capture cut it mid-word", old_name(T1) == "a piece of the broken glass or turn my at", old_name(T1))
T2 = "I must decide if I will pocket a piece of broken glass or turn back to the books."
check("an open choice still does not latch (D-1629)", new_name(T2) == "", new_name(T2))
T3 = "The sodden earth demands a choice: rake the surface to keep moisture or let it sponge to save structure."
check("'keep moisture or let it sponge' names moisture only", new_name(T3) == "moisture", new_name(T3))
check("and moisture is not a keepsake (the old capture kept it for 'sponge')",
      not kp._is_object(new_name(T3)) and kp._is_object(old_name(T3)))

LONG = "I pocket a few of those flat pieces of chalky shell from the high-tide line near the old boathouse steps."
want = "a few of those flat pieces of chalky shell from the high-tide line near the old boathouse steps"
check("a long name is whole (96 characters, no cap)", new_name(LONG) == want and len(want) > 90, new_name(LONG))
check("the old capture stopped at 41", len(old_name(LONG)) == 41, old_name(LONG))

for txt, name in [
    ("I keep the dry grass and weed for the tin.", "dry grass and weed for the tin"),
    ("I will collect dry bark and fern fluff.", "dry bark and fern fluff"),
    ("I pocket the stone and turn toward the gate.", "stone"),
    ("I keep the cuttlebone and bring it home.", "cuttlebone"),
    ("I will keep a shell before the tide rises again.", "a shell"),
    ("I pocket a frosted green shell instead of circling the same thought.", "a frosted green shell"),
    ("I keep a smooth stone from that wet scrape where it lay half buried.", "a smooth stone from that wet scrape"),
    ("I will keep a shell I find here as a reminder of that morning.", "a shell"),
    ("I collect every shell rather than let the sea reclaim them.", "every shell"),
    ("I pocket a smooth pebble washed up by the tide to remind me of the storm.", "a smooth pebble washed up by the tide"),
    ("I keep the strange egg-case.", "strange egg-case"),
    ("I pocket the mermaid's purse and bring it home to the study.", "mermaid's purse"),
]:
    check(f"clause end: {name}", new_name(txt) == name, new_name(txt))

check("nothing is dropped inside the clause",
      kp._clause_end("some interesting bits of washed-up wood on the shingle") == "some interesting bits of washed-up wood on the shingle")
check("a join at the very end is not part of the name", kp._clause_end("a shell and") == "a shell")

# given: the same rule
m, g = kp._given_match("She hands you a small tin of dried calendula petals from her own garden before she goes.")
check("a given thing's name is whole to its clause end", g == "small tin of dried calendula petals from her own garden", g)

# the latch end to end, keep() and the senses stubbed
got = {}
fake = types.ModuleType("core.sensorium")
fake.state = {"location": "shore", "weather": "clear"}
fake._season = lambda: "summer"
sys.modules["core.sensorium"] = fake
core.sensorium = fake
kp._flow_on = lambda name: False
kp.keep = lambda item, *a, **k: got.setdefault("item", item) and "kept"
line = kp.keep_act(T1)
check("keep_act hands the whole clean name to keep()", line == "kept" and got.get("item") == "a piece of the broken glass", got)
got.clear()
check("'keep X from Y-ing' past 40 characters is still an idiom, not a keep",
      kp.keep_act("I keep all these disparate threads and loose shells from unravelling.") is None and not got, got)

check("the prefix test is off for whole names", not kp._is_world_shaped("chalky shel"))

# the OFF switch brings the old capture back
kp._whole_name = lambda: False
check("switch ON keeps the cut-word prefix test", kp._is_world_shaped("chalky shel"))
check("switch keepsake_name_whole_off ON = the old 40-character capture", new_name(T1) == old_name(T1), new_name(T1))
from core import flow_switch  # noqa: E402
check("the switch is listed", "keepsake_name_whole_off" in flow_switch.all_switches())

print("\nFAILED: " + ", ".join(fails) if fails else "\nall passed")
sys.exit(1 if fails else 0)
