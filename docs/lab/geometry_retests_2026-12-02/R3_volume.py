"""R3 (J-5399): write the labels and scores into a DuX1 lab volume. Every record has visibility `lab`, so reader
`du` sees none of it (checked at the end: projection du_visible must be 0). Run after `R3_run.py fit`.
Labels are `assess` records by a named reader (author `agent`) with a confidence word. Scores are `measure`
records by `script`: a fitted linear score, not a probability, nothing merged."""
from __future__ import annotations
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(REPO, "scripts", "dux1"))
import journal as J          # noqa: E402
import projection as PJ      # noqa: E402
import validate as V         # noqa: E402

VIA = "R3_run/1"
FOLDER = os.path.join(HERE, "R3_volume")
SCHEMA, TEXTS, LABELS, SCORES = "schema", "r3_texts", "r3_labels", "r3_scores"
SRC = {"store": "docs/lab/geometry_retests_2026-12-02/R3_run.py (live db read-only)"}
SOURCES = ("word", "euclid", "tuple")
METHOD = ("blind read of the whole thought and three whole memories in random order, grade 0-3 each and one best; "
          "prompt = PROMPT in R3_run.py; temperature 0")


def fid(x):
    return "frag:%s" % x


def main():
    qs = [json.loads(l) for l in open(os.path.join(HERE, "R3_pairs.jsonl"), encoding="utf-8")]
    result = json.load(open(os.path.join(HERE, "R3_result.json"), encoding="utf-8"))
    scores = json.load(open(os.path.join(HERE, "R3_scores.json"), encoding="utf-8"))
    readers = {}
    for name in ("gemma4", "phi4", "falcon3"):
        p = os.path.join(HERE, "R3_reader_%s.jsonl" % name)
        if os.path.exists(p):
            readers[name] = {r["qid"]: r for r in map(json.loads, open(p, encoding="utf-8"))}

    def blk(rid, t, body, by="script", status="established", origin="generated", **kw):
        return {"k": "block", "id": rid, "t": t + "/1", "by": by, "via": VIA, "visibility": "lab", "status": status,
                "origin": origin, "body": body, **kw}

    owners = {"PAYLOAD_TYPE": SCHEMA, "KIND_OWNER": SCHEMA, "THOUGHT": TEXTS, "FRAGMENT": TEXTS, "SERVES": LABELS,
              "RANKER_SCORE": SCORES, "RETEST_RESULT": SCORES}
    schema = [blk("type:" + n, "PAYLOAD_TYPE", {"name": n, "versions": [1]}) for n in sorted(owners) if n != "PAYLOAD_TYPE"]
    schema += [blk("owner:" + n, "KIND_OWNER", {"kind": n, "volume": v}) for n, v in sorted(owners.items())]

    texts, seen = [], set()

    def add_text(f, rid, ts, origin, text):
        if fid(f) in seen:
            return
        seen.add(fid(f))
        thought = origin == "inner_thought"
        texts.append(blk(fid(f), "THOUGHT" if thought else "FRAGMENT",
                         {"thought": text, "origin": origin} if thought else {"text": text, "origin": origin},
                         by="du" if thought else "instrument", status="candidate", origin="imported",
                         times={"experienced": ts},
                         src={"store": "data/memory/nascence.db", "table": "memory_fragments", "rowid": rid}))
    labels, measures = [], []
    for q in qs:
        add_text(q["fid"], q["rid"], q["ts"], "inner_thought", q["text"])
        for k, c in enumerate(q["cands"]):
            add_text(c["fid"], c["rid"], c["ts"], c["origin"], c["text"])
            for name, L in readers.items():
                r = L.get(q["qid"])
                if not r or not r.get("best"):
                    continue
                g = sorted(r["grades"].values(), reverse=True)
                conf = "medium" if g[0] - g[1] >= 2 else "low"
                labels.append({"k": "assess", "id": "serves:r3:%s:%s>%s" % (name, q["fid"], c["fid"]), "t": "SERVES/1",
                               "by": "agent", "via": VIA, "visibility": "lab", "status": "candidate",
                               "origin": "inferred",
                               "body": {"target": fid(c["fid"]), "target_vol": TEXTS, "for_thought": fid(q["fid"]),
                                        "respect": "serves the thought", "rater": "agent:%s" % r["model"],
                                        "family": r["family"], "method": METHOD, "outcome": "grade",
                                        "grade": r["grades"][c["source"]], "best_of_three": r["best"] == c["source"],
                                        "confidence": conf, "number_kind": "ordinal", "calibrated": False,
                                        "offered_by": c["source"], "qid": q["qid"], "split": q["split"]}})
            measures.append({"k": "measure", "id": "score:r3:%s>%s" % (q["fid"], c["fid"]), "t": "RANKER_SCORE/1",
                             "by": "script", "via": VIA, "visibility": "lab", "status": "candidate",
                             "origin": "generated",
                             "body": {"target": fid(c["fid"]), "for_thought": fid(q["fid"]), "qid": q["qid"],
                                      "split": q["split"], "offered_by": c["source"],
                                      "scores": {arm: scores[arm][q["qid"]][k] for arm in scores},
                                      "features": c["feat"], "number_kind": "linear score",
                                      "calibrated": False, "is_probability": False,
                                      "method": "conditional logit fitted on the first 70% of queries by time to the "
                                                "best picks of gemma4:12b and phi4 (R3_run.py fit)"}})
    v = result.get("verdict", {})
    measures.append({"k": "measure", "id": "result:r3:J-5399", "t": "RETEST_RESULT/1", "by": "script", "via": VIA,
                     "visibility": "lab", "status": "candidate", "origin": "generated",
                     "body": {"retest": "R3", "job": "J-5399", "ruling": "D-1243",
                              "heldout_agreement": {a: x["heldout"] for a, x in result["primary"]["arms"].items()},
                              "diffs": result["primary"]["diffs"], "result": v.get("result"),
                              "kappa_primary": v.get("kappa_primary"), "labels_weak": v.get("labels_weak"),
                              "number_kind": "share of held-out judgments", "calibrated": False,
                              "method": "R3_PREREGISTRATION.md"}})

    if os.path.abspath(FOLDER).replace("\\", "/").lower().startswith(
            os.path.join(REPO, "data").replace("\\", "/").lower() + "/"):
        raise ValueError("lab volumes are never written under data/")
    for n in ("THOUGHT", "FRAGMENT", "SERVES", "RANKER_SCORE", "RETEST_RESULT", "KIND_OWNER"):
        J.register_type(n, 1)
    os.makedirs(FOLDER, exist_ok=True)
    for name in os.listdir(FOLDER):
        if name.endswith((J.EXT, ".sqlite")) or name in (J.MANIFEST, J.INPROGRESS):
            os.remove(os.path.join(FOLDER, name))
    for vol, recs in ((SCHEMA, schema), (TEXTS, texts), (LABELS, labels), (SCORES, measures)):
        J.run_conversion(FOLDER, "r3-1-%s" % vol, {vol: recs}, {vol: SRC}, [vol])
    rep = V.validate_dir(FOLDER)
    proj = PJ.build(FOLDER) if rep.ok else None
    not_lab = sum(1 for recs in (schema, texts, labels, measures) for r in recs if r.get("visibility") != "lab")
    info = {"folder": "docs/lab/geometry_retests_2026-12-02/R3_volume", "validator_ok": rep.ok, "errors": rep.rules(),
            "unresolved": len(rep.unresolved), "texts": len(texts), "labels": len(labels), "measures": len(measures),
            "records_not_lab": not_lab, "projection": proj}
    json.dump(info, open(os.path.join(HERE, "R3_volume_info.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(info, indent=1)[:1500])


if __name__ == "__main__":
    main()
