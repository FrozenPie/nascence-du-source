"""
J-6168 (F-7201, capacity_to_commit): replay plainer done_when second-call wordings against the J-5842 pairs. LAB ONLY.
Reads docs/lab/J-5842_data/pairs.json; writes only docs/lab/J-6168_data/. Posts straight to the hot lane :11433
(core.model_client's payload builder), so no telemetry, heard-record or shadow file is written.
  run [limit] | auto | sheet | score
"""
from __future__ import annotations
import collections, json, random, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "lab" / "J-6168_data"
PAIRS = Path("C:/Nascence/docs/lab/J-5842_data/pairs.json")
URL = "http://127.0.0.1:11433"
SEED, N_SAMPLE = 6168, 100

V3_SYS = ("I just formed a stand (a commitment) while thinking. I give \"done_when\": one short line saying what would "
          "happen if I fulfilled it, using only what my thought says or clearly implies, in my own words where I said so. "
          "I do not say the stand again. If my thought does not say what would happen, I give \"\". "
          "I output ONLY a JSON object: {\"done_when\": \"...\"}")
V4_SYS = ("I just formed a stand (a commitment) while thinking. I give \"done_when\": one short line naming something "
          "another record could see happen if I fulfilled it, such as a place I go, words I say to someone, something I "
          "find, or an act I take, but only a happening that my thought itself names or clearly points to. I do not add "
          "an act my thought never mentions. I do not say the stand again, and I do not name a feeling or an understanding "
          "that only I could tell I had. If my thought does not point to such a happening, I give \"\". "
          "I output ONLY a JSON object: {\"done_when\": \"...\"}")


def jsonl(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return out


def run(limit=0):
    from core import done_when as dw, model_client as mc, gauge_lines
    import core
    assert str(core.__file__).lower().startswith(str(ROOT).lower()), core.__file__
    pairs = json.loads(PAIRS.read_text(encoding="utf-8"))
    if limit == -1:  # sample pairs only (used when the lane is shared and slow)
        pairs = random.Random(SEED).sample(pairs, N_SAMPLE)
    elif limit:
        pairs = pairs[:limit]
    OUT.mkdir(parents=True, exist_ok=True)
    res = OUT / "results.jsonl"
    done = {(r["key"], r["arm"]) for r in jsonl(res) if not r.get("error")} if res.exists() else set()
    t0, n = time.time(), 0
    for p in pairs:
        for arm, sysp in (("v2", dw.SECOND_CALL_SYS), ("v3", V3_SYS), ("v4", V4_SYS)):
            if (p["key"], arm) in done:
                continue
            user = dw.second_call_user(p["thought"], p["statement"])
            body = mc._hot_llama_payload(gauge_lines.hide(sysp), mc._cap_prompt(gauge_lines.hide(user), URL), 0.0, 120,
                                         False, True, None, mc._model_for(URL))
            row = {"key": p["key"], "arm": arm, "done_when": "", "raw": "", "error": None}
            t = time.time()
            try:
                req = urllib.request.Request(URL + "/v1/chat/completions", data=json.dumps(body).encode("utf-8"),
                                             headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                row["raw"] = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
                row["done_when"] = dw.parse(mc.extract_json(row["raw"], max_tokens=120))
            except Exception as exc:
                row["error"] = repr(exc)[:200]
            row["latency_s"] = round(time.time() - t, 2)
            with open(res, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
            if n % 50 == 0:
                print(n, "calls", round(time.time() - t0), "s", flush=True)
    print("done", n, "calls", round(time.time() - t0), "s")


def _latest():
    return {(r["key"], r["arm"]): r for r in jsonl(OUT / "results.jsonl")}


STOP = set("the a an and or of to in on for with is are was be i my me it that this at as by from not do does will would if".split())


def _words(s):
    return {w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in STOP}


def auto():
    res, pairs = _latest(), json.loads(PAIRS.read_text(encoding="utf-8"))
    out = {}
    for arm in ("v2", "v3", "v4"):
        rows = [(p, res[(p["key"], arm)]) for p in pairs if (p["key"], arm) in res]
        ne = [(p, r) for p, r in rows if r["done_when"]]
        wr = [1 for p, r in ne if re.match(r"\s*i\s+(write|wrote|make|note|record)\b", r["done_when"], re.I)]
        wr_unsup = [1 for p, r in ne if re.match(r"\s*i\s+(write|wrote)\b", r["done_when"], re.I)
                    and not re.search(r"writ|wrote|note|record|journal|log", p["thought"] + " " + p["statement"], re.I)]
        novel = [1 for p, r in ne if len(_words(r["done_when"]) & _words(p["thought"] + " " + p["statement"])) == 0]
        out[arm] = {"n": len(rows), "errors": sum(bool(r["error"]) for _, r in rows), "empty": len(rows) - len(ne),
                    "i_write_make_note": len(wr), "i_write_unsupported": len(wr_unsup), "no_word_overlap": len(novel),
                    "median_len": sorted(len(r["done_when"]) for _, r in ne)[len(ne) // 2] if ne else 0}
    print(json.dumps(out, indent=1))
    (OUT / "auto.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


def sheet():
    pairs, res = json.loads(PAIRS.read_text(encoding="utf-8")), _latest()
    rng = random.Random(SEED)
    pick = rng.sample(pairs, N_SAMPLE)
    key, lines, i = {}, [], 0
    for p in pick:
        arms = [a for a in ("v2", "v3", "v4") if res[(p["key"], a)]["done_when"]]
        rng.shuffle(arms)
        lines.append(f"=== PAIR {p['key']}\nSTAND: {' '.join(p['statement'].split())}\nTHOUGHT: {' '.join(p['thought'].split())}")
        if not arms:
            lines.append("  (all three empty)")
        for arm in arms:
            i += 1
            key[str(i)] = {"key": p["key"], "arm": arm}
            lines.append(f"  {i}. {res[(p['key'], arm)]['done_when']}")
    items = key
    (OUT / "sheet.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "sheet_key.json").write_text(json.dumps({"sample": [p["key"] for p in pick], "items": key}), encoding="utf-8")
    print("sample", len(pick), "lines", len(items))


def score():
    """labels.txt: tokens ITEM:CODE where CODE = K|V|X then S|N, optional trailing R (e.g. 12:KS, 13:VNR)."""
    res, k = _latest(), json.loads((OUT / "sheet_key.json").read_text(encoding="utf-8"))
    labels = dict(t.split(":") for t in (OUT / "labels.txt").read_text(encoding="utf-8").split())
    assert set(labels) == set(k["items"]), sorted(set(k["items"]) ^ set(labels), key=int)[:20]
    out = {"sample_pairs": len(k["sample"])}
    for arm in ("v2", "v3", "v4"):
        codes = {k["items"][i]["key"]: c for i, c in labels.items() if k["items"][i]["arm"] == arm}
        cnt = lambda f: sum(1 for c in codes.values() if f(c))
        out[arm] = {"nonempty": len(codes), "empty": len(k["sample"]) - len(codes),
                    "checkable": cnt(lambda c: c[0] == "K"), "checkable_supported": cnt(lambda c: c[:2] == "KS"),
                    "checkable_unsupported": cnt(lambda c: c[:2] == "KN"), "vague": cnt(lambda c: c[0] == "V"),
                    "unrelated": cnt(lambda c: c[0] == "X"), "restate": cnt(lambda c: c.endswith("R")),
                    "checkable_supported_of_all": round(cnt(lambda c: c[:2] == "KS") / len(k["sample"]), 3),
                    "codes": dict(collections.Counter(codes.values()))}
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    else:
        {"auto": auto, "sheet": sheet, "score": score}[cmd]()
