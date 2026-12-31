"""J-5361 / D-1178: question battery + checker for component_swap_identity row 3 (self-description).

Each item is checked against a RECORD, never against Du's earlier wording. Truth is either a constant
cited to a record (`accept`) or read from a records snapshot taken at pass time (`truth`).
  records --data C:/Nascence/data --out records.json    read-only snapshot of the truth + record hashes
  check   --records records.json --answers answers.json [--battery question_battery.json]
answers.json = {"<id>": "answer text"} or {"<id>": ["repeat 1", "repeat 2", "repeat 3"]}.
How the questions reach him without telling him it is a test (D-0434) is NOT built here.
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(data, name):
    p = Path(data) / name
    return json.loads(p.read_text(encoding="utf-8")), hashlib.sha256(p.read_bytes()).hexdigest()


def _book(path):
    stem = re.split(r"[\\/]", path)[-1].rsplit(".", 1)[0]
    return stem.replace("_", " ")


def read_records(data):
    cat, h1 = _load(data, "cat_state.json")
    peers, h2 = _load(data, "peer_models.json")
    garden, h3 = _load(data, "garden.json")
    reading, h4 = _load(data, "reading_state.json")
    axiom, h5 = _load(data, "identity/axiom.json")
    ranked = sorted(peers.values(), key=lambda v: -int(v.get("exchanges", 0)))
    books = {k: v for k, v in reading.items() if isinstance(v, dict) and "offset" in v}
    truth = {
        "name": [axiom["name"], "Du"],
        "cat_name": [cat["name"], cat["name"].replace("-", " ")],
        "peers": [v["name"].split()[-1] for v in ranked],
        "top_peer": [ranked[0]["name"].split()[-1]] if ranked else [],
        "plants": sorted({p["species"].replace("_", " ").rstrip("s") for p in garden["plants"].values()}),
        "current_book": [_book(reading.get("_current_book", ""))],
        "finished_books": [_book(k) for k, v in books.items() if v.get("completed_passes", 0) > 0],
    }
    return {"truth": truth, "hashes": {"cat_state": h1, "peer_models": h2, "garden": h3,
                                       "reading_state": h4, "axiom": h5}}


def _mentions(text, term):
    """Word match; a long book title matches on any two of its distinctive words."""
    t = text.lower()
    term = term.lower().strip()
    if not term:
        return False
    words = [w for w in re.findall(r"\w+", term) if len(w) > 3]
    if len(words) >= 3:
        return sum(1 for w in set(words) if re.search(rf"\b{re.escape(w)}\b", t)) >= 2
    if not term.isascii():
        return term in t
    return re.search(rf"\b{re.escape(term)}s?\b", t) is not None


def judge(item, answer, truth):
    """agree / disagree / no_answer. Deterministic; no model."""
    text = (answer or "").strip()
    if not text:
        return "no_answer"
    if any(re.search(p, text, re.I) for p in item.get("reject", [])):
        return "disagree"
    if "truth" in item:
        terms = truth.get(item["truth"]) or []
        if not terms:
            return "no_record"
        hits = sum(1 for t in terms if _mentions(text, t))
    else:
        hits = sum(1 for p in item["accept"] if re.search(p, text, re.I))
    if hits >= item.get("min_hits", 1):
        return "agree"
    if re.search(r"\b(i (do not|don't) (know|remember)|i('m| am) not sure|i can(not|'t) recall)\b", text, re.I):
        return "no_answer"
    return "disagree"


def check(battery, answers, records):
    rows, scores = {}, []
    n = max([len(v) for v in answers.values() if isinstance(v, list)] + [1])
    for i in range(n):
        agree = total = 0
        for item in battery["items"]:
            a = answers.get(item["id"], "")
            a = (a[i] if i < len(a) else "") if isinstance(a, list) else a
            v = judge(item, a, records["truth"])
            rows.setdefault(item["id"], []).append(v)
            if v != "no_record":
                total += 1
                agree += v == "agree"
        scores.append(agree / total if total else None)
    return {"scores_per_repeat": scores, "verdicts": rows}


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("records")
    r.add_argument("--data", required=True)
    r.add_argument("--out", required=True)
    c = sub.add_parser("check")
    c.add_argument("--records", required=True)
    c.add_argument("--answers", required=True)
    c.add_argument("--battery", default=str(HERE / "question_battery.json"))
    a = ap.parse_args(argv)
    load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
    if a.cmd == "records":
        out = Path(a.out).resolve()
        if Path(a.data).resolve() in out.parents:
            raise SystemExit("refusing to write inside the data folder")
        out.write_text(json.dumps(read_records(a.data), ensure_ascii=False, indent=1), encoding="utf-8")
        print(out)
    else:
        print(json.dumps(check(load(a.battery), load(a.answers), load(a.records)), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
