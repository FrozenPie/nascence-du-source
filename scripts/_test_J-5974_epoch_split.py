"""J-5974: epoch split. Offline, stub calls only."""
import asyncio, os, sys, types
from pathlib import Path
TREE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TREE))
import core  # noqa: E402
import core.epoch_split as es  # noqa: E402
assert str(TREE).replace("\\", "/") in core.__file__.replace("\\", "/")
fails = []
def check(n, c):
    print(("PASS " if c else "FAIL ") + n)
    if not c: fails.append(n)
frags = [{"origin": "x", "content": "c" * 100 + str(i)} for i in range(10)]
ch = es.chunk_fragments(frags, 350)
check("1 whole, ordered, none dropped", [r for c in ch for r in c] == frags and len(ch) > 1)
check("2 no chunk over budget", all(sum(es._frag_len(r) for r in c) <= 350 for c in ch))
big = [{"origin": "x", "content": "z" * 5000}]
check("3 oversize fragment kept whole", es.chunk_fragments(big, 100) == [big])
seen = []
async def one(f):
    seen.append(f); return ("m%d" % len(seen), "i%d" % len(seen))
async def mrg(state, parts): return ("M", "|".join(i for _, i in parts))
r = asyncio.run(es.synthesise_split(None, frags, one, mrg, budget=350))
check("4 merge sees all partials", r[0] == "M" and r[1].count("|") == len(seen) - 1 and len(seen) > 1)
seen.clear()
r = asyncio.run(es.synthesise_split(None, frags, one, mrg, budget=10**6))
check("5 fits -> single call", len(seen) == 1 and r == ("m1", "i1"))
async def bad(f): return ("", "")
async def mbad(s, p): return ("", "")
n = []
async def one2(f):
    n.append(1); return ("a", "b") if len(n) == 1 else ("", "")
r = asyncio.run(es.synthesise_split(None, frags, one2, mbad, budget=350))
check("6 one partial survives", r == ("a", "b"))
n.clear()
async def one3(f):
    n.append(1); return ("m%d" % len(n), "i%d" % len(n))
r = asyncio.run(es.synthesise_split(None, frags, one3, mbad, budget=350))
check("7 merge fail -> latest partial", r == ("m%d" % len(n), "i%d" % len(n)))
check("8 all fail", asyncio.run(es.synthesise_split(None, frags, bad, mbad, budget=350)) == ("", ""))
os.environ.pop("NASCENCE_EPOCH_SPLIT", None)
check("9 default off", not es.split_enabled())
os.environ["NASCENCE_EPOCH_SPLIT"] = "1"
check("10 on", es.split_enabled())
print("FAILS:", fails); sys.exit(1 if fails else 0)
