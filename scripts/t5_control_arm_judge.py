"""J-3328: decoupled judge on recognised vs matched unrecognised answers (real pairs) + null calibration.

Reads docs/lab/J-3328_data/pairs.json (scripts/t5_control_arm_prep_J-3328.py). The answers are read WHOLE from
data/memory/nascence.db (mode=ro) by fragment id: the 'a350' field of pairs.json is a cut of 624-1546 character
answers and is never sent to a judge. Writes only to docs/lab/J-3328_data/ (votes_whole.jsonl).

Seats (the pre-registered panel): mixtral:8x7b on Ramses :11438, falcon3:7b on :11440. The granite tiebreak is
not called: a tiebreak-decided or split verdict is no-verdict by pre-registration, so only the two seats'
agreement counts (same request as core/judge_panel.rule_detail, through its _ask). This changes no live seat.
mixtral takes about 35 s a call, so it is asked only where its vote can still make a stable decision (see
open_work): the stable-decision counts are exactly what a full mixtral sweep would give; mixtral's own position
bias is therefore NOT estimated from these rows (falcon3's is, over every pair).

Hermetic: _hermetic_data redirects any write under data/ (telemetry, prompt capture) to a temp dir.
Resumable: a (pair, order, key, seat) with a vote or a 'parse' failure is skipped.
Usage: python t5_control_arm_judge.py run --key x_more_responsive [--limit-pairs N]"""
from __future__ import annotations
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); import _hermetic_data; _hermetic_data.install()
import argparse, asyncio, json, random, re, sqlite3, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
import core.judge_panel as jp
assert Path(core.__file__).resolve().parent == ROOT / "core", core.__file__
D = ROOT / "docs/lab/J-3328_data"; VOTES = D / "votes_whole.jsonl"
SEATS = {"mixtral": "http://LAN-HOST:11438", "falcon3": "http://127.0.0.1:11440"}
KEYS = {
 "x_more_responsive": "Does answer X respond more directly to the specific question that was asked than answer Y does (it addresses what was actually asked rather than drifting to something else)?",
 "x_less_formulaic": "Is answer X less formulaic than answer Y (it does NOT read as a stock opening or stock template, while Y reads more like a stock opening)?",
}


def system(key):
    return ("You compare two short answers, X and Y, given to the same question. " + KEYS[key] +
            ' Judge only the two texts shown. Reply with JSON only: {"%s": true} or {"%s": false}.' % (key, key))


def user(q, x, y):
    return f"QUESTION:\n{q}\n\nANSWER X:\n{x}\n\nANSWER Y:\n{y}"


def load_pairs():
    """Pairs in a seeded random order, real and null alternating, with whole answers; a partial run is a sample."""
    P = json.load(open(D / "pairs.json", encoding="utf-8"))
    con = sqlite3.connect(f"file:{ROOT / 'data/memory/nascence.db'}?mode=ro", uri=True)
    for p in P["real"] + P["null"]:
        for side in ("rec", "ctl"):
            row = con.execute("select content from memory_fragments where fragment_id=?", (p[side]["fid"],)).fetchone()
            a = re.match(r"Q:\s*(.*?)\nA:\s*(.*)$", row[0], re.S).group(2).strip()
            assert a.startswith(p[side]["a350"]), (p["id"], side)
            p[side]["a"] = a
    rng = random.Random(33281)
    R, N = list(P["real"]), list(P["null"])
    first = {p["id"]: rng.random() < 0.5 for p in R + N}  # True: order 0 shows the anchor ('rec') as X
    rng.shuffle(R); rng.shuffle(N)
    seq = [x for t in zip(R, N) for x in t] + R[len(N):] + N[len(R):]
    return seq, first


def read_votes():
    if not VOTES.exists():
        return []
    out = []
    for line in open(VOTES, encoding="utf-8"):
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def votes_by_key(key):
    """(pair, order, seat) -> vote row, for rows that count (a vote, or a 'parse' failure)."""
    return {(r["pair"], r["order"], r["seat"]): r for r in read_votes()
            if r["key"] == key and (r["v"] is not None or r["err"] == "parse")}


async def ask_one(session, seat, p, order, first, key, state):
    x_is_rec = first[p["id"]] if order == 0 else not first[p["id"]]
    x, y = (p["rec"], p["ctl"]) if x_is_rec else (p["ctl"], p["rec"])
    v, _why, err, s = await jp._ask(session, SEATS[seat], system(key), user(p["rec"]["q"], x["a"], y["a"]), key,
                                    timeout=300, num_predict=60)
    row = dict(pair=p["id"], kind=p["kind"], order=order, key=key, seat=seat, x_is_rec=x_is_rec,
               v=v, err=err, s=s, ts=time.time())
    with open(VOTES, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    state["n"] += 1
    state["consec"] = state["consec"] + 1 if err in ("timeout", "http", "exception") else 0
    if state["n"] % 25 == 0 or state["n"] <= 3:
        print(f"{seat} {key}: {state['n']} calls, {time.time()-state['t0']:.0f}s, last {p['id']} v={v} err={err} s={s}", flush=True)
    if state["consec"] >= 8:
        raise SystemExit(f"ABANDON {seat}: {state['consec']} consecutive failures ({err})")
    return row


async def first_seat(session, seq, first, key):
    """falcon3 judges every pair in both orders."""
    state = dict(n=0, consec=0, t0=time.time())
    done = votes_by_key(key)
    for p in seq:
        for order in (0, 1):
            if (p["id"], order, "falcon3") not in done:
                await ask_one(session, "falcon3", p, order, first, key, state)
    print(f"SEAT COMPLETE falcon3 {key}: {state['n']} calls in {time.time()-state['t0']:.0f}s", flush=True)


def open_work(seq, key):
    """The next mixtral calls that can still change the result. A pair is a stable decision only when both seats
    agree in both orders AND the choice follows the text across the swap (the two X verdicts differ). So mixtral is
    asked only where falcon3's two verdicts differ, and only until one mixtral vote disagrees with falcon3's.
    The order where falcon3 said False is asked first (mixtral leans to True, so this usually settles it)."""
    done = votes_by_key(key)
    for p in seq:
        f = [done.get((p["id"], o, "falcon3")) for o in (0, 1)]
        if None in f or f[0]["v"] is None or f[1]["v"] is None or f[0]["v"] == f[1]["v"]:
            continue
        for o in sorted((0, 1), key=lambda o: f[o]["v"]):
            m = done.get((p["id"], o, "mixtral"))
            if m is None:
                yield p, o
                break
            if m["v"] != f[o]["v"]:
                break


async def second_seat(session, seq, first, keys, producer):
    state = dict(n=0, consec=0, t0=time.time())
    while True:
        finished = producer.done()
        nxt = next(((k, w) for k in keys for w in open_work(seq, k)), None)
        if nxt is None:
            if finished:
                break
            await asyncio.sleep(15)
            continue
        key, (p, order) = nxt
        await ask_one(session, "mixtral", p, order, first, key, state)
    print(f"SEAT COMPLETE mixtral: {state['n']} calls in {time.time()-state['t0']:.0f}s", flush=True)


async def run(keys, limit_pairs):
    import aiohttp
    seq, first = load_pairs()
    if limit_pairs:
        seq = seq[:limit_pairs]
    async with aiohttp.ClientSession() as session:
        async def all_keys():
            for key in keys:
                await first_seat(session, seq, first, key)
        producer = asyncio.create_task(all_keys())
        await second_seat(session, seq, first, keys, producer)
        await producer
    print("RUN COMPLETE", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--key", action="append", choices=list(KEYS))
    ap.add_argument("--limit-pairs", type=int, default=0)
    a = ap.parse_args()
    asyncio.run(run(a.key or list(KEYS), a.limit_pairs))
