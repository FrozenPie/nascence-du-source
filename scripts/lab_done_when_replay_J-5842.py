"""
J-5842 (D-1392, capacity_to_commit): offline replay of the reworded done_when second-call prompt. LAB ONLY.

Read-only on every live store (shadow log, scan-raw log, nascence.db opened mode=ro). Writes only under
docs/lab/J-5842_data/. The request body is built by core.model_client's own hot-lane payload builder and posted
straight to :11433, so no telemetry, heard-record or shadow file is written.

  prep    join each shadow row to its scan-raw row (cycle_id + statement) and recover the WHOLE thought by sha1
  run     both prompts (v1 = the pre-D-1392 text, v2 = core/done_when.SECOND_CALL_SYS) on every pair, T=0; resumable
  sheet   seeded sample of pairs -> blind labelling sheet (arm hidden) + key
  score   read labels.txt and print the shares
"""
from __future__ import annotations

import collections, hashlib, json, random, sqlite3, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "lab" / "J-5842_data"
SHADOW = ROOT / "data" / "logs" / "done_when_second_call_shadow.jsonl"
SCAN_RAW = ROOT / "data" / "commitment_scan_raw.jsonl"
DB = ROOT / "data" / "memory" / "nascence.db"
URL = "http://127.0.0.1:11433"
SEED, N_SAMPLE = 5842, 150

# core/done_when.SECOND_CALL_SYS as it stood before commit 3b56b40d (D-1392); kept here for the control arm only.
V1_SYS = ("A mind just formed a stand (a commitment) while thinking. Give \"done_when\": one short line, in the mind's "
          "OWN words where it said so, of what would count as this stand being fulfilled (\"\" if the thought gives "
          "no hint). Output ONLY a JSON object: {\"done_when\": \"...\"}")


def jsonl(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return out


def prep():
    rows = jsonl(SHADOW)
    raw = collections.defaultdict(list)
    for r in jsonl(SCAN_RAW):
        raw[r.get("cycle_id")].append(r)
    matched, dropped = [], collections.Counter()
    for r in rows:
        if str(r.get("cycle_id", "")).startswith("cyc"):
            dropped["test_fixture_cycle_id"] += 1
            continue
        hit = [x for x in raw.get(r["cycle_id"], []) if isinstance(x.get("raw"), dict)
               and str((x["raw"].get("new_commitment") or {}).get("statement", "")).strip()[:300] == r["statement"].strip()]
        if not hit:
            dropped["no_scan_raw_row"] += 1
            continue
        full = str(hit[-1]["raw"]["new_commitment"]["statement"])
        matched.append((r, hit[-1]["thought_sha1"], full))
    want = {sha for _, sha, _ in matched}
    found = {}
    con = sqlite3.connect("file:" + DB.as_posix() + "?mode=ro", uri=True)
    for (text,) in con.execute("select content from memory_fragments"):
        if not isinstance(text, str):
            continue
        for v in (text, text.strip()):
            sha = hashlib.sha1(v.encode("utf-8", "replace")).hexdigest()
            if sha in want:
                found.setdefault(sha, v)
    con.close()
    pairs = []
    for i, (r, sha, full) in enumerate(matched):
        if sha not in found:
            dropped["thought_not_found"] += 1
            continue
        pairs.append({"key": f"{r['stand_id']}@{r['ts']}", "ts": r["ts"], "cycle_id": r["cycle_id"],
                      "statement": full, "thought": found[sha], "thought_sha1": sha,
                      "logged_done_when": r.get("done_when", ""), "logged_prompt_version": r.get("prompt_version") or 1})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "pairs.json").write_text(json.dumps(pairs, ensure_ascii=False, indent=0), encoding="utf-8")
    print("shadow rows", len(rows), "pairs", len(pairs), "dropped", dict(dropped))


def run(limit=0):
    from core import done_when as dw, model_client as mc, gauge_lines
    import core
    assert str(core.__file__).lower().startswith(str(ROOT).lower())
    pairs = json.loads((OUT / "pairs.json").read_text(encoding="utf-8"))
    if limit:
        pairs = pairs[:limit]
    res = OUT / "results.jsonl"
    done = {(r["key"], r["arm"]) for r in jsonl(res) if not r.get("error")} if res.exists() else set()
    t0, n = time.time(), 0
    for p in pairs:
        for arm, sysp in (("v1", V1_SYS), ("v2", dw.SECOND_CALL_SYS)):
            if (p["key"], arm) in done:
                continue
            user = dw.second_call_user(p["thought"], p["statement"])
            body = mc._hot_llama_payload(gauge_lines.hide(sysp), mc._cap_prompt(gauge_lines.hide(user), URL), 0.0, 120,
                                         False, True, None, mc._model_for(URL))
            row = {"key": p["key"], "arm": arm, "done_when": "", "raw": "", "error": None, "user_chars": len(user)}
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
    out = {}
    for r in jsonl(OUT / "results.jsonl"):
        out[(r["key"], r["arm"])] = r
    return out


def sheet():
    pairs = json.loads((OUT / "pairs.json").read_text(encoding="utf-8"))
    res = _latest()
    rng = random.Random(SEED)
    pick = rng.sample(pairs, min(N_SAMPLE, len(pairs)))
    items = []
    for p in pick:
        for arm in ("v1", "v2"):
            r = res[(p["key"], arm)]
            if r["done_when"]:
                items.append((p, arm, r["done_when"]))
    rng.shuffle(items)
    key, lines = {}, []
    for i, (p, arm, line) in enumerate(items, 1):
        key[str(i)] = {"key": p["key"], "arm": arm}
        lines.append(f"{i}. STAND: {' '.join(p['statement'].split())}\n   LINE:  {line}")
    (OUT / "sheet.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "sheet_key.json").write_text(json.dumps({"sample": [p["key"] for p in pick], "items": key}), encoding="utf-8")
    print("sample pairs", len(pick), "non-empty lines to label", len(items))


def score():
    """labels.txt: whitespace-separated tokens ITEM:CODE, CODE = class K|V|X, plus a trailing R if it restates."""
    res = _latest()
    k = json.loads((OUT / "sheet_key.json").read_text(encoding="utf-8"))
    labels = dict(t.split(":") for t in (OUT / "labels.txt").read_text(encoding="utf-8").split())
    assert set(labels) == set(k["items"]), sorted(set(k["items"]) ^ set(labels), key=str)[:20]
    pairs = json.loads((OUT / "pairs.json").read_text(encoding="utf-8"))
    out = {"pairs": len(pairs), "sample_pairs": len(k["sample"])}
    checkable = {}
    for arm in ("v1", "v2"):
        rows = [res[(p["key"], arm)] for p in pairs]
        codes = {k["items"][i]["key"]: c for i, c in labels.items() if k["items"][i]["arm"] == arm}
        ne = len(codes)
        cnt = lambda f: sum(1 for c in codes.values() if f(c))
        kk, rr = cnt(lambda c: c[0] == "K"), cnt(lambda c: c.endswith("R"))
        checkable[arm] = {s: codes.get(s, " ")[0] == "K" for s in k["sample"]}
        out[arm] = {"all_pairs_empty": sum(not r["done_when"] for r in rows), "all_pairs_error": sum(bool(r["error"]) for r in rows),
                    "median_latency_s": sorted(r["latency_s"] for r in rows)[len(rows) // 2],
                    "sample_nonempty": ne, "sample_empty": len(k["sample"]) - ne,
                    "checkable": kk, "checkable_of_nonempty": round(kk / ne, 3), "checkable_of_all": round(kk / len(k["sample"]), 3),
                    "restate": rr, "restate_of_nonempty": round(rr / ne, 3),
                    "vague": cnt(lambda c: c[0] == "V"), "unrelated": cnt(lambda c: c[0] == "X"),
                    "new_checkable_not_restate": cnt(lambda c: c == "K"), "codes": dict(collections.Counter(codes.values()))}
    a, b = checkable["v1"], checkable["v2"]
    out["paired_checkable"] = {"v2_only": sum(b[s] and not a[s] for s in a), "v1_only": sum(a[s] and not b[s] for s in a)}
    live = {p["key"]: p["logged_done_when"] for p in pairs if p["logged_prompt_version"] == 2}
    out["v2_replay_equals_live_v2"] = [sum(res[(s, "v2")]["done_when"] == v for s, v in live.items()), len(live)]
    old = [p for p in pairs if p["logged_prompt_version"] == 1]
    out["v1_replay_equals_logged_v1"] = [sum(res[(p["key"], "v1")]["done_when"] == p["logged_done_when"] for p in old), len(old)]
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    else:
        {"prep": prep, "sheet": sheet, "score": score}[cmd]()
