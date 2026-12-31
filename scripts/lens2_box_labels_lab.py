"""J-5499 / I-0126: OFFLINE box-label lab. Labels only, NO causal links. Never touches live stores.

Reads a COPY of data/geometry_tuples.jsonl (same box rule as scripts/lens2_place_session_box.py:
consecutive tuples at one place, no in_transit between). Writes only to --out (a lab file).
Does not import core, does not write data/, memory or memory_edges, and nothing here reaches Du.

Per sampled box (>=2 members):
  1. LABELER (:11440 falcon3:7b, small CPU tier standing in for the Ramses 1650 seat, which is down)
     writes a tag-set label from the box's coordinate summary.
  2. JUDGE (:11442 gemma-4-26b-a4b, a different family) is shown the label only, plus two box
     summaries (the true one and a decoy), and picks which box the label describes (A/B).
     Decoys: one same-place decoy and one different-place decoy, each as its own trial, order randomised.
  3. AGREEMENT: the judge also labels each box independently; tag-set Jaccard (normalised words)
     between labeler and judge labels is reported with a shuffled-pair null.
Provenance on every label row: box_id, run_id, labeler, judge. The causal-links table is NOT built.
Usage: python scripts/lens2_box_labels_lab.py --out OUT.json [--n 30] [--seed 5499]
"""
import argparse, json, os, random, re, shutil, sys, tempfile, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(ROOT, "data", "geometry_tuples.jsonl")
LABELER = ("http://127.0.0.1:11440/api/chat", "falcon3:7b", "ollama")
JUDGE = ("http://127.0.0.1:11442/v1/chat/completions", "gemma-4-26b-a4b", "openai")
CAT = ["weather", "fire", "tide", "sun", "moon", "light_band", "cat_at", "warmth"]
NUM = {"fire_fuel": 0.05, "tide_level": 0.1, "sun_az": 15.0, "moon_illum": 0.1, "level": 0.1}


def call(lane, prompt, max_tokens=1500):
    url, model, kind = lane
    if kind == "ollama":
        body = {"model": model, "stream": False, "messages": [{"role": "user", "content": prompt}]}
    else:
        body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens}
    r = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    d = json.loads(urllib.request.urlopen(r, timeout=300).read().decode())
    return (d["message"]["content"] if kind == "ollama" else d["choices"][0]["message"]["content"]) or ""


def build_boxes(path):
    rows = []
    for l in open(path, encoding="utf-8", errors="replace"):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if isinstance(r.get("ts"), (int, float)):
            rows.append(r)
    rows.sort(key=lambda r: r["ts"])
    boxes, cur = [], None
    for r in rows:
        if r.get("in_transit"):
            cur = None
            continue
        if cur is None or cur["place"] != r["place"]:
            cur = {"place": r["place"], "m": []}
            boxes.append(cur)
        cur["m"].append(r)
    for i, b in enumerate(boxes):
        b["box_id"] = "b%06d" % i
    return boxes


def summary(b):
    solid, branch = [], []
    for c in CAT + list(NUM):
        v = [m.get(c) for m in b["m"]]
        if all(x is None for x in v):
            continue
        if c in NUM:
            nv = [x for x in v if isinstance(x, (int, float))]
            if len(nv) == len(v) and max(nv) - min(nv) <= NUM[c]:
                solid.append("%s=%.2f" % (c, sum(nv) / len(nv)))
            else:
                branch.append(c)
        else:
            if len({json.dumps(x) for x in v}) == 1:
                solid.append("%s=%s" % (c, v[0]))
            else:
                branch.append("%s(%s)" % (c, "/".join(sorted({str(x) for x in v})[:4])))
    mins = (b["m"][-1]["ts"] - b["m"][0]["ts"]) / 60.0
    return "place=%s; members=%d; span=%.0f min; steady: %s; varying: %s" % (
        b["place"], len(b["m"]), mins, ", ".join(solid) or "none", ", ".join(branch) or "none")


def parse_tags(txt):
    m = re.search(r"\{.*\}|\[.*\]", txt, re.S)
    try:
        j = json.loads(m.group(0)) if m else None
        if isinstance(j, dict):
            j = j.get("tags")
        if isinstance(j, list):
            return [str(x).strip().lower() for x in j if str(x).strip()][:8]
    except Exception:
        pass
    return []


def words(tags):
    return {w for t in tags for w in re.findall(r"[a-z]+", t.lower()) if len(w) > 2}


def jacc(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


LABEL_P = ("Below is a summary of a short stretch of a simulated world (a 'box' of moments). Write a label for it: "
           "3 to 6 short lowercase tags that would let someone recall this stretch. Reply with JSON only: "
           '{"tags": ["...", "..."]}\n\nBox: ')
PICK_P = ("A label was written for one of two box summaries. Which box does the label describe? "
          "Reply with JSON only: {\"answer\": \"A\"} or {\"answer\": \"B\"}.\n\nLabel tags: %s\n\nBox A: %s\n\nBox B: %s")


def pick(tags, true_s, decoy_s, rng):
    flip = rng.random() < 0.5
    a, b = (decoy_s, true_s) if flip else (true_s, decoy_s)
    out = call(JUDGE, PICK_P % (", ".join(tags), a, b))
    m = re.search(r'"answer"\s*:\s*"?([AB])', out)
    if not m:
        return None
    return (m.group(1) == "B") == flip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=5499)
    a = ap.parse_args()
    if not os.path.isfile(GEO):
        sys.exit("FAIL: missing " + GEO)
    cp = os.path.join(tempfile.gettempdir(), "J-5499_geo_copy.jsonl")
    shutil.copyfile(GEO, cp)
    boxes = [b for b in build_boxes(cp) if len(b["m"]) >= 2]
    rng = random.Random(a.seed)
    by_place = {}
    for b in boxes:
        by_place.setdefault(b["place"], []).append(b)
    sample = rng.sample(boxes, min(a.n, len(boxes)))
    run_id = "J5499-%d" % int(time.time())
    rows, same_ok, diff_ok, same_n, diff_n, jac, errs = [], 0, 0, 0, 0, [], 0
    for b in sample:
        s = summary(b)
        try:
            lt = parse_tags(call(LABELER, LABEL_P + s))
            jt = parse_tags(call(JUDGE, LABEL_P + s))
        except Exception as e:
            errs += 1
            print("call error", e)
            continue
        if not lt:
            errs += 1
            continue
        same = by_place.get(b["place"], [])
        diff = [x for pl, xs in by_place.items() if pl != b["place"] for x in xs[:2000]]
        r = {"box_id": b["box_id"], "run_id": run_id, "labeler": LABELER[1], "judge": JUDGE[1], "place": b["place"],
             "summary": s, "label": lt, "judge_label": jt}
        for kind, pool in (("same_place", same), ("diff_place", diff)):
            if not pool:
                continue
            d = rng.choice(pool)
            if d is b:
                continue
            ok = pick(lt, s, summary(d), rng)
            r["pick_" + kind] = ok
            if ok is not None:
                if kind == "same_place":
                    same_n += 1; same_ok += int(ok)
                else:
                    diff_n += 1; diff_ok += int(ok)
        if jt:
            r["jaccard"] = round(jacc(words(lt), words(jt)), 3)
            jac.append(r["jaccard"])
        rows.append(r)
        print(r["box_id"], r["place"], lt, r.get("pick_same_place"), r.get("pick_diff_place"), r.get("jaccard"), flush=True)
    null = []
    pairs = [(r["label"], r["judge_label"]) for r in rows if r["judge_label"]]
    for _ in range(200):
        if len(pairs) < 2:
            break
        i, j = rng.sample(range(len(pairs)), 2)
        null.append(jacc(words(pairs[i][0]), words(pairs[j][1])))
    out = {"run_id": run_id, "labeler": LABELER[1], "judge": JUDGE[1], "boxes_available": len(boxes),
           "sampled": len(sample), "labelled": len(rows), "errors": errs,
           "pick_same_place": {"n": same_n, "correct": same_ok, "share": round(same_ok / max(1, same_n), 3)},
           "pick_diff_place": {"n": diff_n, "correct": diff_ok, "share": round(diff_ok / max(1, diff_n), 3)},
           "jaccard_mean": round(sum(jac) / max(1, len(jac)), 3),
           "jaccard_shuffled_null_mean": round(sum(null) / max(1, len(null)), 3), "rows": rows}
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
