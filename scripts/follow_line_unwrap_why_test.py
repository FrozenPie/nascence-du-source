"""J-4610 (F-5421): _unwrap_why repairs a list-valued WHY. Pure function, no LLM, no data/. Run: python scripts/follow_line_unwrap_why_test.py"""
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core  # noqa: F401
from core import follow_line as fl

ok = True
def chk(name, got, want):
    global ok
    good = got == want
    ok &= good
    print(("PASS " if good else "FAIL ") + name + ("" if good else f"  got={got!r} want={want!r}"))

chk("plain string", fl._unwrap_why("I found it."), "I found it.")
chk("empty/None", fl._unwrap_why(None), "")
chk("real list", fl._unwrap_why(["I found a.", " b."]), "I found a. b.")
chk("stringified single", fl._unwrap_why("['I found a.']"), "I found a.")
chk("stringified mixed quotes", fl._unwrap_why("""['I found [1] it.', "the 'showy' one."]"""), "I found [1] it. the 'showy' one.")
chk("bracket-led prose kept", fl._unwrap_why("[1] says so."), "[1] says so.")
chk("truncated stringified list: wrapper stripped", fl._unwrap_why("['I found a long thing cut off"), "I found a long thing cut off")
fl.WHY_UNWRAP_LIST = False
chk("flag off = str()", fl._unwrap_why(["x"]), "['x']")
fl.WHY_UNWRAP_LIST = True

# offline check over the J-4594 shadow copy, if present: no cargo.why may start with a bracket or quote after unwrapping
import json
p = Path(__file__).resolve().parent.parent / "scratch" / "J-4594_shadow_copy.jsonl"
if p.exists():
    n = bad = 0
    for line in p.read_text(encoding="utf-8").splitlines():
        try: r = json.loads(line)
        except Exception: continue
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "why" and isinstance(v, dict) and isinstance(v.get("text"), str) and v["text"][:2] in ("['", '["'): yield v["text"]
                    else: yield from walk(v)
            elif isinstance(o, list):
                for v in o: yield from walk(v)
        for t in walk(r):
            n += 1
            if fl._unwrap_why(t)[:1] in ("[", "'", '"'): bad += 1
    print(f"shadow copy: {n} wrapped WHY texts, {bad} still bracket/quote-led after unwrap")
    ok &= (bad == 0)
print("ALL PASS" if ok else "FAILURES")
sys.exit(0 if ok else 1)
