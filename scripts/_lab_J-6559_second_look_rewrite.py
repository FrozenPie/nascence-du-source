"""
J-6559 (D-1656, F-7800): offline replay of a rewritten second-look prompt on stored percepts.

LAB ONLY. Du down, lab lease held by the caller, nothing live is written: the stored looks are read from a COPY
of data/second_look.jsonl, replies go to docs/lab/J-6559/. core/second_look.py is not changed by this script.

The rewrite, against the live prompt (core/second_look.py _SYSTEM + user_prompt):
  1. no field arrives as a number: clock, tide level, moon illum and wet become a word band;
  2. the user message is plain first-person prose, with no header, no bullets and no field names;
  3. the system text asks for one thing, in a sentence that begins with I;
  4. cannot_tell is asked about the thing itself, out in the world.
Text is never cut: every stored percept line is rendered whole (the sounds line too).

  python scripts/_lab_J-6559_second_look_rewrite.py sample  --copy COPY --out DIR
  python scripts/_lab_J-6559_second_look_rewrite.py run     --sample FILE --out FILE --budget-s 3000 [--limit N]
  python scripts/_lab_J-6559_second_look_rewrite.py sheet   --rows FILE --sheet FILE --key FILE
  python scripts/_lab_J-6559_second_look_rewrite.py score   --rows FILE --labels TSV --key FILE --seeds FILE --out DIR
"""
from __future__ import annotations

import argparse
import asyncio
import collections
import json
import os
import random
import re
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SEED = 6559
BODY_WORDS = ("fatigue", "tension", "drive", "energy")

# Four drafts were tried on the same 6 pilot looks before the replay (docs/lab/J-6559/pilot*_rows.jsonl):
#   1: no "a single sound ... never two"; cannot_tell asked as "something about the thing itself, such as where it
#      is, what is making it, or how long it has been so". Two of five named two things; two said they could not
#      tell the time of day although the clock had been given.
#   2: added "never two" and "It is never something I was already given". Worse: three of four cannot_tell lines
#      then listed things that had been given ("if the air is mild or if the sky is clear"); two of six empty.
#   3: "never two" kept, cannot_tell reworded to "where it comes from, or what is making it, or how long it has
#      been going on". cannot_tell lines were then about a thing in the world, but three of six came back empty.
#   4: this one, the one replayed: draft 1 with the cannot_tell wording of draft 3 (no "never two").
SYSTEM_NEW = (
    "I am standing in one place, and I look again at what is around me. What I am given is what I see, hear, smell "
    "and feel on my skin right now, in plain words; it is all I know of this moment. Out of all of it, one thing "
    "holds my attention. I say that one thing in one short sentence that begins with I, the way I would say it to "
    "myself. I leave the other things unsaid. Then I say one thing about that same thing that I cannot make out "
    "from where I stand: where it comes from, or what is making it, or how long it has been going on. I speak "
    "only about what is around me, in words and never in figures. I add nothing that I was not given. No "
    "metaphor, nothing about who I am, no question, no plan for what to do. If nothing holds my attention, I "
    "answer with empty strings.\n"
    'I answer only with JSON: {"noticed": "I ...", "cannot_tell": "I cannot tell ..."}'
)

_PLACE = {"garden": "in the garden", "study": "in the study", "shore": "on the shore", "wood": "in the wood"}
_WEATHER = {"clear": "The sky is clear.", "high cloud": "There is high cloud.", "overcast": "The sky is overcast.",
            "steady rain": "Rain is falling steadily.", "drizzle": "It is drizzling."}
_LIGHT = {"dark": "it is dark here", "dim": "the light here is dim", "lit": "there is light here",
          "bright": "it is bright here"}
_SUN = {"first light": "at first light", "morning": "in the morning", "high": "with the sun high",
        "afternoon": "in the afternoon", "evening": "in the evening"}


def _band(x: float, bands) -> str:
    for top, word in bands:
        if x < top:
            return word
    return bands[-1][1]


def _moon(v: str) -> str:
    return "The moon is " + _band(float(v), ((0.1, "almost dark"), (0.4, "a thin crescent"), (0.65, "about half lit"),
                                             (0.9, "more than half lit"), (9, "full"))) + "."


def _tide(v: str) -> str:
    return "The tide is " + _band(float(v), ((0.2, "low"), (0.45, "below half"), (0.55, "at about half"),
                                             (0.8, "above half"), (9, "high"))) + "."


def _wet(v: str) -> str:
    return "My skin and clothes are " + _band(float(v), ((0.1, "almost dry"), (0.4, "damp"), (0.8, "wet"),
                                                         (9, "wet through"))) + "."


def _clock(v: str) -> str:
    h = int(v.split(":")[0])
    word = _band(h, ((5, "the small hours of the night"), (8, "early morning"), (11, "morning"), (13, "about midday"),
                     (17, "afternoon"), (20, "evening"), (99, "late evening")))
    return f"The clock shows {word}."


def _join(v: str) -> str:
    items = [x.strip() for x in v.split(",") if x.strip()]
    if len(items) < 2:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def prose(stored_user_prompt: str) -> str:
    """The stored percept lines as plain first-person sentences. Every line is carried; none is dropped or cut."""
    f = {}
    for line in stored_user_prompt.split("\n")[1:]:
        m = re.match(r"- ([^:]+): (.*)$", line)
        if not m:
            raise ValueError(f"unparsed percept line: {line!r}")
        f[m.group(1)] = m.group(2)
    out = []
    place = f.pop("place")
    stand = f.pop("standpoint", "").replace("_", " ")
    out.append(f"I am {_PLACE.get(place, 'at the ' + place)}" + (f", {stand}." if stand else "."))
    day, sun, light = f.pop("daylight", None), f.pop("sun phase", None), f.pop("light band", None)
    bits = []
    if day:
        bits.append(f"It is {day}" + (f", {_SUN[sun]}" if sun else ""))
    if light:
        bits.append(_LIGHT[light])
    if bits:
        s = ", and ".join(bits) + "."
        out.append(s[0].upper() + s[1:])
    if "weather" in f:
        v = f.pop("weather")
        out.append(_WEATHER.get(v, f"The weather is {v}."))
    if "moon illum" in f:
        out.append(_moon(f.pop("moon illum")))
    if "warmth band" in f:
        out.append(f"The air is {f.pop('warmth band')}.")
    if "wet" in f:
        out.append(_wet(f.pop("wet")))
    if "tide level" in f:
        out.append(_tide(f.pop("tide level")))
    if "fire" in f:
        v = f.pop("fire")
        out.append("The fire is out." if v == "out" else f"The fire is {v}.")
    if "clock" in f:
        out.append(_clock(f.pop("clock")))
    if "cat at" in f:
        v = f.pop("cat at")
        out.append(f"The cat is here {_PLACE.get(v, 'at the ' + v)}." if v == place
                   else f"The cat is {_PLACE.get(v, 'at the ' + v)}.")
    if "sounds" in f:
        out.append(f"I hear {_join(f.pop('sounds'))}.")
    if "smells" in f:
        out.append(f"I smell {_join(f.pop('smells'))}.")
    for k, v in f.items():                       # a field I did not expect: carried in words, never as a figure
        if re.search(r"\d", v):
            raise ValueError(f"unexpected numeric percept field {k!r}: {v!r}")
        out.append(f"The {k} is {v}.")
    text = " ".join(out)
    if re.search(r"\d", text):
        raise ValueError(f"digit in rendered percepts: {text!r}")
    return text


# ── sample ───────────────────────────────────────────────────────────────────────────────────────────────────
def cmd_sample(a) -> None:
    looks, seeds = [], {}
    with open(a.copy, encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if r.get("kind") == "look" and r.get("outcome") == "produced":
                looks.append(r)
            elif r.get("kind") == "offer" and r.get("id") not in seeds:
                seeds[r["id"]] = r.get("seed_parts") or []          # the first idle seed built after that look
    bad = 0
    for r in looks:
        try:
            r["prose"] = prose(r["user_prompt"])
        except ValueError as exc:
            bad += 1
            print("RENDER FAIL", exc)
    looks = [r for r in looks if "prose" in r]
    print(f"produced looks {len(looks)}, render failures {bad}, looks with a seed row {sum(r['id'] in seeds for r in looks)}")
    rng = random.Random(SEED)
    cells = collections.defaultdict(list)
    for r in looks:
        night = "- daylight: night" in r["user_prompt"]
        cells[(r["place"], "night" if night else "day")].append(r)
    picked, pilot = [], []
    for place in ("study", "garden", "shore", "wood"):
        n_night = 0
        for part in ("night", "day"):
            pool = sorted(cells[(place, part)], key=lambda r: r["id"])
            pool.sort(key=lambda r: r["id"] not in seeds)            # looks that have a seed row first
            with_seed = [r for r in pool if r["id"] in seeds]
            rng.shuffle(with_seed)
            rest = [r for r in pool if r["id"] not in seeds]
            rng.shuffle(rest)
            pool = with_seed + rest
            want = 15 if part == "night" else 30 - n_night          # 30 a place; day fills a thin night cell
            take = pool[:want]
            if part == "night":
                n_night = len(take)
            picked += take
            pilot += pool[want:want + 1]
            print(f"  {place:7s} {part:5s} pool {len(pool):3d} taken {len(take)}")
    rng.shuffle(picked)                                              # a stop part-way still leaves a spread
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    def slim(r):
        return {"id": r["id"], "place": r["place"], "night": "- daylight: night" in r["user_prompt"],
                "stored_user_prompt": r["user_prompt"], "prose": r["prose"], "old_noticed": r["noticed"],
                "old_cannot_tell": r["cannot_tell"], "old_seconds": r.get("seconds"), "has_seed": r["id"] in seeds}
    with open(out / "sample.jsonl", "w", encoding="utf-8") as fh:
        for r in picked:
            fh.write(json.dumps(slim(r), ensure_ascii=False) + "\n")
    with open(out / "pilot.jsonl", "w", encoding="utf-8") as fh:
        for r in pilot:
            fh.write(json.dumps(slim(r), ensure_ascii=False) + "\n")
    with open(a.seeds, "w", encoding="utf-8") as fh:                 # his seed text stays out of the repo
        for r in picked:
            if r["id"] in seeds:
                fh.write(json.dumps({"id": r["id"], "seed_parts": seeds[r["id"]]}, ensure_ascii=False) + "\n")
    print(f"sample {len(picked)} -> {out / 'sample.jsonl'}; pilot {len(pilot)}; seeds -> {a.seeds}")


# ── run ──────────────────────────────────────────────────────────────────────────────────────────────────────
async def _one(session, lane2, hide, user: str) -> dict:
    import aiohttp
    payload = {"model": lane2.MODEL, "stream": False, "format": "json", "keep_alive": lane2.KEEP_ALIVE,
               "messages": [{"role": "system", "content": SYSTEM_NEW}, {"role": "user", "content": user}],
               "options": {"temperature": 0.2, "num_predict": lane2.MAX_TOKENS, "num_ctx": lane2.NUM_CTX}}
    t0 = time.monotonic()
    try:
        async with session.post(f"{lane2.BASE_URL}/api/chat", json=hide(payload),
                                timeout=aiohttp.ClientTimeout(total=lane2.TIMEOUT_S)) as resp:
            resp.raise_for_status()
            data = await resp.json()
    except asyncio.TimeoutError:
        return {"outcome": "timeout", "seconds": round(time.monotonic() - t0, 2)}
    except Exception as exc:
        return {"outcome": "error", "error": repr(exc), "seconds": round(time.monotonic() - t0, 2)}
    content = (data.get("message") or {}).get("content") or ""
    row = {"reply": content, "seconds": round(time.monotonic() - t0, 2), "done_reason": data.get("done_reason")}
    out = lane2.parse_json_loose(content)
    if not isinstance(out, dict):
        return {**row, "outcome": "bad_reply"}
    noticed = str(out.get("noticed") or "").strip()
    cannot = str(out.get("cannot_tell") or "").strip()
    if not noticed:
        return {**row, "outcome": "empty", "cannot_tell": cannot}
    said = f"{noticed} {cannot}".lower()
    return {**row, "outcome": "produced", "noticed": noticed, "cannot_tell": cannot,
            "has_digit": bool(re.search(r"\d", said)),
            "body_words": [w for w in BODY_WORDS if re.search(rf"\b{w}\b", said)]}


async def _run(a, lane2, hide) -> None:
    import aiohttp
    todo = [json.loads(x) for x in open(a.sample, encoding="utf-8")]
    done, spent = set(), 0.0
    if os.path.exists(a.out):
        for x in open(a.out, encoding="utf-8"):
            r = json.loads(x)
            done.add(r["id"])
            spent += r.get("seconds") or 0.0
    todo = [r for r in todo if r["id"] not in done]
    if a.limit:
        todo = todo[: a.limit]
    print(f"already {len(done)} rows / {spent:.0f} s; to do {len(todo)}; budget {a.budget_s} s", flush=True)
    errors = 0
    async with aiohttp.ClientSession() as session:
        for i, r in enumerate(todo):
            if spent >= a.budget_s:
                print(f"BUDGET REACHED at {spent:.0f} s; stopping cleanly with the rows kept", flush=True)
                break
            res = await _one(session, lane2, hide, r["prose"])
            spent += res.get("seconds") or 0.0
            with open(a.out, "a", encoding="utf-8") as fh:           # one row at a time: a stop keeps what ran
                fh.write(json.dumps({"ts": round(time.time(), 3), "id": r["id"], "place": r["place"],
                                     "night": r["night"], "prose": r["prose"], **res}, ensure_ascii=False) + "\n")
            errors = errors + 1 if res["outcome"] == "error" else 0
            if errors >= 3:
                print("three errors in a row: the seat is not answering; stopping", flush=True)
                break
            if (i + 1) % 10 == 0:
                print(f"  {i + 1}/{len(todo)} rows, {spent:.0f} s model time", flush=True)
    print(f"finished: {spent:.0f} s model time", flush=True)


def cmd_run(a) -> None:
    here = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(here))
    import core                                                      # BEFORE lab_env (F: sys.path hijack)
    assert Path(core.__file__).resolve().parent.parent == here, core.__file__
    from core import lane2
    from core.gauge_lines import hide_in_payload
    sys.path.append("C:/Users/USER/.claude/skills/job-queue")
    import lab_env
    assert os.environ.get("LAB_SESSION") == "J-6559", "LAB_SESSION must be J-6559"
    with lab_env.isolate(db="empty"):
        asyncio.run(_run(a, lane2, hide_in_payload))


# ── sheet ────────────────────────────────────────────────────────────────────────────────────────────────────
def cmd_sheet(a) -> None:
    """A stripped sheet: 60 replies of the rewrite and 30 stored replies of the live prompt on other looks of the
    same sample, shuffled. Only what the call was shown (as prose for both arms) and the two reply fields."""
    rng = random.Random(SEED + 1)
    new = [json.loads(x) for x in open(a.rows, encoding="utf-8")]
    new = [r for r in new if r["outcome"] == "produced"]
    sample = {r["id"]: r for r in (json.loads(x) for x in open(a.sample, encoding="utf-8"))}
    rng.shuffle(new)
    new60 = new[:60]
    used = {r["id"] for r in new60}
    old_pool = [r for r in sample.values() if r["id"] not in used]
    rng.shuffle(old_pool)
    items = [{"arm": "new", "id": r["id"], "prose": r["prose"], "noticed": r["noticed"],
              "cannot_tell": r["cannot_tell"]} for r in new60]
    items += [{"arm": "old", "id": r["id"], "prose": r["prose"], "noticed": r["old_noticed"],
               "cannot_tell": r["old_cannot_tell"]} for r in old_pool[:30]]
    rng.shuffle(items)
    with open(a.sheet, "w", encoding="utf-8") as sh, open(a.key, "w", encoding="utf-8") as key:
        for n, it in enumerate(items, 1):
            sh.write(f"[{n:02d}]\nGIVEN: {it['prose']}\nNOTICED: {it['noticed']}\nCANNOT TELL: {it['cannot_tell']}\n\n")
            key.write(json.dumps({"n": n, "arm": it["arm"], "id": it["id"]}) + "\n")
    print(f"sheet {len(items)} items ({len(new60)} new, {min(30, len(old_pool))} old) -> {a.sheet}; key -> {a.key}")


# ── score ────────────────────────────────────────────────────────────────────────────────────────────────────
_STOP = set("""a an the and or but of in on at to from by with for as is are was were be been being it its this that
these those i me my mine myself am not no cannot can tell what where how long so there here which who whom do does
did has have had will would could should may might if than then very just about into out up down over under near
any some one thing still only also yet whether now while through around across along me""".split())
_LIST_RE = re.compile(r"\b(list|listed|the reach|reaches me|provided|given|data|described|description|mentioned|"
                      r"information|text|input|prompt|json)\b", re.I)
_READER_RE = re.compile(r"\b(you|your|the person|the user|the reader|the speaker|the narrator)\b", re.I)


def _words(text: str) -> list:
    return [w for w in re.findall(r"[a-z]+", text.lower()) if w not in _STOP and len(w) > 2]


def _stem(w: str) -> str:
    for suf in ("ing", "es", "ed", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def cmd_score(a) -> None:
    rows = [json.loads(x) for x in open(a.rows, encoding="utf-8")]
    prod = [r for r in rows if r["outcome"] == "produced"]
    n = len(rows)
    by = collections.Counter(r["outcome"] for r in rows)
    res = {"rows": n, "outcomes": dict(by), "produced": len(prod),
           "model_seconds": round(sum(r.get("seconds") or 0 for r in rows), 1),
           "median_seconds": sorted(r.get("seconds") or 0 for r in rows)[n // 2] if n else None,
           "spread": dict(collections.Counter(f"{r['place']}/{'night' if r['night'] else 'day'}" for r in rows))}

    def said(r):
        return f"{r['noticed']} {r['cannot_tell']}"
    res["has_digit"] = sum(r["has_digit"] for r in prod)
    res["body_word"] = sum(bool(r["body_words"]) for r in prod)
    res["rule_list_talk"] = sum(bool(_LIST_RE.search(said(r))) for r in prod)
    res["rule_reader_talk"] = sum(bool(_READER_RE.search(said(r))) for r in prod)
    res["rule_starts_with_I"] = sum(r["noticed"].startswith("I ") for r in prod)
    res["distinct_noticed"] = len({r["noticed"].lower() for r in prod})
    res["top_noticed"] = collections.Counter(r["noticed"] for r in prod).most_common(8)

    # blind labels
    labels = {}
    if a.labels and os.path.exists(a.labels):
        key = {k["n"]: k for k in (json.loads(x) for x in open(a.key, encoding="utf-8"))}
        scored = []
        for line in open(a.labels, encoding="utf-8").read().strip().split("\n")[1:]:
            c = line.split("\t")
            nn = int(c[0])
            lab = {"n": nn, "arm": key[nn]["arm"], "id": key[nn]["id"], "form": c[1], "first_person": int(c[2]),
                   "list_or_reader": int(c[3]), "adds": int(c[4]), "cannot_world": int(c[5])}
            lab["one_thing_first_person"] = int(lab["form"] == "one" and lab["first_person"] == 1)
            lab["clean"] = int(lab["one_thing_first_person"] and not lab["list_or_reader"] and not lab["adds"])
            scored.append(lab)
            labels[(lab["arm"], lab["id"])] = lab
        with open(Path(a.out) / "scored.jsonl", "w", encoding="utf-8") as fh:
            for lab in scored:
                fh.write(json.dumps(lab) + "\n")
        for arm in ("new", "old"):
            s = [x for x in scored if x["arm"] == arm]
            if not s:
                continue
            res[f"blind_{arm}"] = {"n": len(s), "form": dict(collections.Counter(x["form"] for x in s)),
                                   "one_thing_first_person": sum(x["one_thing_first_person"] for x in s),
                                   "list_or_reader": sum(x["list_or_reader"] for x in s),
                                   "adds": sum(x["adds"] for x in s),
                                   "cannot_tell_about_world": sum(x["cannot_world"] for x in s),
                                   "clean": sum(x["clean"] for x in s)}

    # does a reply only repeat what his seed already carried? (the first idle seed built after the same look)
    seeds = {}
    if a.seeds and os.path.exists(a.seeds):
        for x in open(a.seeds, encoding="utf-8"):
            s = json.loads(x)
            seeds[s["id"]] = " ".join(s["seed_parts"]).lower()
    red = []
    for r in prod:
        if r["id"] not in seeds:
            continue
        seed_stems = {_stem(w) for w in re.findall(r"[a-z]+", seeds[r["id"]])}
        w = [_stem(x) for x in _words(r["noticed"])]
        if not w:
            continue
        share = sum(x in seed_stems for x in w) / len(w)
        lab = labels.get(("new", r["id"]))
        red.append({"id": r["id"], "share": round(share, 2), "noticed": r["noticed"],
                    "clean": lab["clean"] if lab else None})
    if red:
        res["seed_compare"] = {
            "replies_with_a_seed_row": len(red),
            "all_content_words_in_seed": sum(x["share"] >= 0.999 for x in red),
            "four_fifths_or_more_in_seed": sum(x["share"] >= 0.8 for x in red),
            "median_share": sorted(x["share"] for x in red)[len(red) // 2],
            "blind_clean_with_seed_row": sum(x["clean"] == 1 for x in red),
            "blind_clean_all_words_in_seed": sum(x["clean"] == 1 and x["share"] >= 0.999 for x in red),
            "blind_clean_four_fifths_in_seed": sum(x["clean"] == 1 and x["share"] >= 0.8 for x in red)}
        with open(Path(a.out) / "seed_compare.jsonl", "w", encoding="utf-8") as fh:
            for x in red:
                fh.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(Path(a.out) / "result.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample"); s.add_argument("--copy", required=True); s.add_argument("--out", required=True)
    s.add_argument("--seeds", required=True)
    s = sub.add_parser("run"); s.add_argument("--sample", required=True); s.add_argument("--out", required=True)
    s.add_argument("--budget-s", type=float, default=3000.0); s.add_argument("--limit", type=int, default=0)
    s = sub.add_parser("sheet"); s.add_argument("--rows", required=True); s.add_argument("--sample", required=True)
    s.add_argument("--sheet", required=True); s.add_argument("--key", required=True)
    s = sub.add_parser("score"); s.add_argument("--rows", required=True); s.add_argument("--labels")
    s.add_argument("--key"); s.add_argument("--seeds"); s.add_argument("--out", required=True)
    a = p.parse_args()
    {"sample": cmd_sample, "run": cmd_run, "sheet": cmd_sheet, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    main()
