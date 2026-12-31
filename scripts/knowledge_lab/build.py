"""Build the K1 volumes and the counts for the report.

    python -m scripts.knowledge_lab.build --data C:/Nascence/data --out <folder that does not hold volumes yet>
                                          [--stats stats.json] [--copy-to docs/lab/J-5955_data] [--max-mb 20]

Three sibling volumes are written under --out:
    schema.dux1n        the three link types, as LINK_TYPE/1 blocks (state candidate, lab_only)
    k1_claims.dux1n     one CLAIM/1 block per row of each claim-like store
    k1_evidence.dux1n   EXTERNAL/1 stubs for the memories and epochs named, the proposed links, and one reading
                        per (link, rule) whose rater is script:<rule> and whose method is <rule>/<version>
Output to the console and to --stats is ids and counts only; his text goes to the volumes and nowhere else.
"""
import argparse
import bisect
import hashlib
import json
import os
import shutil
import sys
import time

from scripts.dux1n import model as M
from scripts.dux1n import open_volume
from scripts.dux1n.writer import Writer

from . import VIA
from . import mirror, rules
from .stores import Stores

CLAIMS_VOL, EVIDENCE_VOL = "k1_claims", "k1_evidence"
ROLES = {rules.EVIDENCE: ("claim", "evidence"), rules.MIRROR: ("home", "copy"), rules.GROUP: ("claim", "group")}
CLASS_ORDER = "ABC"


def registry_blocks(now):
    out = []
    for t, basis in ((rules.EVIDENCE, "a memory proposed as evidence bearing on a claim; a proposal until read"),
                     (rules.MIRROR, "two claim records that mirror the same held claim in two stores"),
                     (rules.GROUP, "a stored group of memories (an epoch) a claim was formed over")):
        a, b = ROLES[t]
        out.append(M.link_type_block(
            t.split("/")[0], roles=[{"role": a, "min": 1, "max": 1, "ordered": False},
                                    {"role": b, "min": 1, "max": 1, "ordered": False}],
            verdicts=["proposed"], tier_ceiling="asserted", lab_only=True, state="candidate", basis=basis,
            at=now, who="knowledge_lab", via=VIA, src="scripts/knowledge_lab/build.py"))
    return out


def _env(now, origin, src=None):
    e = {"by": "script", "who": "knowledge_lab", "via": VIA, "visibility": "lab", "status": "candidate",
         "origin": origin, "at": now}
    if src:
        e["src"] = src
    return e


def _hash(*parts):
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:24]


def other_id(kind, value):
    return value if kind == "claim" else "ext:%s:%s" % (kind, mirror.safe_local(value))


def link_records(key, proposals, now):
    """One link for a (claim, other) pair and one reading per rule that proposed it."""
    link_type, cid, okind, ovalue = key
    role_claim, role_other = ROLES[link_type]
    oid = other_id(okind, ovalue)
    best = min((r["cls"] for r, _ in proposals), key=CLASS_ORDER.index)
    lid = "k1link:" + _hash(link_type, cid, oid)
    other_end = {"role": role_other, "id": oid}
    if okind == "claim":
        other_end["vol"] = CLAIMS_VOL
    body = {"proposal": True, "class": best, "strength": rules.STRENGTH[best],
            "rules": ["%s/%s" % (r["name"], r["version"]) for r, _ in proposals]}
    if best == "C":
        body["weak"] = True
    recs = [M.link(lid, link_type, [{"role": role_claim, "id": cid, "vol": CLAIMS_VOL}, other_end],
                   tier="asserted", body=body,
                   **_env(now, "inferred", "rule:" + ",".join(body["rules"])))]
    for r, flags in proposals:
        rb = {"proposal": True, "class": r["cls"], "strength": r["strength"], "why": r["why"]}
        if r["cls"] == "C":
            rb["weak"] = True
        rb.update(mirror.clean(flags))
        recs.append(M.reading("k1read:%s:%s" % (r["name"], lid.split(":", 1)[1]), lid, "script:" + r["name"],
                              "%s/%s" % (r["name"], r["version"]), verdict="proposed", body=rb,
                              **_env(now, "inferred", "rule:%s/%s" % (r["name"], r["version"]))))
    return recs


def write_volumes(out_dir, claims, proposals, frag_meta, now, seal_records=65536):
    """Write the three volumes. Returns record counts per volume and any record the writer refused."""
    os.makedirs(out_dir, exist_ok=True)
    reg = M.TypeRegistry(registry_blocks(now))
    counts, refused = {}, []

    def put(w, rec, vol):
        try:
            w.append(rec)
            k = "%s %s" % (rec["k"], rec.get("t", ""))
            counts.setdefault(vol, {}).setdefault(k, 0)
            counts[vol][k] += 1
            return True
        except M.Refused as e:
            refused.append({"volume": vol, "id": rec.get("id"), "rule": getattr(e, "rule", "?"),
                            "kind": rec.get("k"), "type": rec.get("t")})
            return False

    kw = dict(create=True, registry=reg, proving=False, seal_records=seal_records)
    with Writer(os.path.join(out_dir, "schema.dux1n"), name="schema", **kw) as w:
        for b in registry_blocks(now):
            put(w, b, "schema")
    w = Writer(os.path.join(out_dir, CLAIMS_VOL + ".dux1n"), name=CLAIMS_VOL, **kw)
    try:
        for c in claims:
            put(w, mirror.claim_record(c, _env(now, "imported")), CLAIMS_VOL)
    finally:
        w.close(seal=True)
    w = Writer(os.path.join(out_dir, EVIDENCE_VOL + ".dux1n"), name=EVIDENCE_VOL, **kw)
    try:
        minted = set()
        for key in sorted(proposals):
            okind, ovalue = key[2], key[3]
            if okind != "claim" and (okind, ovalue) not in minted:
                minted.add((okind, ovalue))
                body = {"scheme": okind, "value": ovalue}
                if okind == "memfrag" and ovalue in frag_meta:
                    t, o = frag_meta[ovalue]
                    body.update(mirror.clean({"home": "data/memory/nascence.db#memory_fragments", "origin": o,
                                              "timestamp": t}))
                rec = {"k": "block", "id": other_id(okind, ovalue), "t": "EXTERNAL/1", "rev": 1, "body": body}
                rec.update(_env(now, "imported", "data/memory/nascence.db"))
                put(w, rec, EVIDENCE_VOL)
            for rec in link_records(key, proposals[key], now):
                if not put(w, rec, EVIDENCE_VOL) and rec["k"] == "link":
                    break
    finally:
        w.close(seal=True)
    return counts, refused


# ---------------------------------------------------------------- counts for the report

def census_recount(cx):
    """The census method (census report section 2): a fragment id named anywhere in a claim-store row, or an edge
    from a fragment to a question or frontier node. Recomputed here so before and after share one fragment count."""
    fr = cx.frags
    named = set()
    for c in cx.claims:
        if c["store"] not in ("fragments", "themes"):
            named.update(s for _, s in rules.strings(c["_row"]) if s in fr)
    j = cx.st.json("frontier.json", {}) or {}
    for q in j.get("questions") or []:
        named.update(s for _, s in rules.strings(q) if s in fr)
    edged = set()
    if cx.st.has_table("memory_edges"):
        edged = {s for (s,) in cx.st.q("select distinct src_id from memory_edges where src_kind='fragment' and "
                                       "dst_kind in ('question','frontier')") if s in fr}
    return {"named_in_a_row": len(named), "edge_to_question": len(edged), "union": len(named | edged)}


def theme_window_cover(cx):
    """How many fragments fall inside the time span of an epoch a theme lists. Counted, never written as links."""
    themes = cx.by_store.get("themes", [])
    if not themes or not cx.st.has_table("memory_epochs"):
        return {"fragments": 0, "pairs": 0}
    ep = {e: (a, b) for e, a, b in cx.st.q("select epoch_id,timestamp_start,timestamp_end from memory_epochs")}
    ts, ids = cx.sorted_ts()
    cover, pairs = set(), 0
    for c in themes:
        for e in c["_row"].get("member_epoch_ids") or []:
            if e in ep and all(isinstance(x, (int, float)) for x in ep[e]):
                lo, hi = bisect.bisect_left(ts, ep[e][0]), bisect.bisect_right(ts, ep[e][1])
                pairs += hi - lo
                cover.update(ids[lo:hi])
    return {"fragments": len(cover), "pairs": pairs}


def compute_stats(cx, claims, proposals, rule_counts):
    n_frag = len(cx.frags)
    kinds, stores = {}, {}
    for c in claims:
        kinds[c["kind"]] = kinds.get(c["kind"], 0) + 1
        s = stores.setdefault(c["store"], {"claims": 0, "with_source": 0, "with_text": 0})
        s["claims"] += 1
        s["with_source"] += bool(c["source"])
        s["with_text"] += bool(c["text"])
    per_rule = {fn.rule["name"]: dict(fn.rule, links=rule_counts.get(fn.rule["name"], 0), fragments=set(), claims=set())
                for fn in rules.RULES}
    tied = {k: set() for k in CLASS_ORDER}
    gaps = {}
    ev_class, links_by_type, links_by_class = {}, {}, {k: 0 for k in CLASS_ORDER}
    for (lt, cid, okind, ovalue), props in proposals.items():
        links_by_type[lt] = links_by_type.get(lt, 0) + 1
        best = min((r["cls"] for r, _ in props), key=CLASS_ORDER.index)
        for r, fl in props:
            per_rule[r["name"]]["claims"].add(cid)
            if isinstance(fl.get("dt_s"), (int, float)):
                gaps.setdefault(r["name"], []).append(abs(fl["dt_s"]))
            if okind == "memfrag":
                per_rule[r["name"]]["fragments"].add(ovalue)
        if lt == rules.EVIDENCE:
            links_by_class[best] += 1
            tied[best].add(ovalue)
            prev = ev_class.get(cid)
            ev_class[cid] = best if prev is None or CLASS_ORDER.index(best) < CLASS_ORDER.index(prev) else prev
    cum, seen = {}, set()
    for k in CLASS_ORDER:
        seen |= tied[k]
        cum[k] = len(seen)
    own = set(cx.frag_claim)
    no_ev = {}
    for c in claims:
        s = no_ev.setdefault(c["store"] if c["store"] != "fragments" else "fragments:" + c["kind"],
                             {"claims": 0, "none": 0, "best_A": 0, "best_B": 0, "best_C": 0})
        s["claims"] += 1
        b = ev_class.get(c["id"])
        s["none" if b is None else "best_" + b] += 1
    mirrored_to = {key[3] for key in proposals if key[0] == rules.MIRROR}
    return {
        "fragments_total": n_frag,
        "claims_total": len(claims),
        "claims_by_store": stores,
        "claims_by_kind": kinds,
        "claims_that_are_fragments": len(own),
        "rules": [{k: (len(v) if isinstance(v, set) else v) for k, v in r.items()} for r in per_rule.values()],
        "links_by_type": links_by_type,
        "time_gap_abs_s": {n: {"n": len(g), "median": sorted(g)[len(g) // 2], "p90": sorted(g)[int(len(g) * 0.9)],
                               "max": max(g)} for n, g in gaps.items()},
        "evidence_links_by_best_class": links_by_class,
        "readings": sum(len(v) for v in proposals.values()),
        "tied_fragments_by_class": {k: len(v) for k, v in tied.items()},
        "tied_fragments_cumulative": cum,
        "tied_share_cumulative_pct": {k: round(100.0 * v / n_frag, 3) if n_frag else 0.0 for k, v in cum.items()},
        "tied_fragments_excluding_claim_fragments": len(seen - own),
        "census_method_recount": census_recount(cx),
        "claims_without_evidence": no_ev,
        "claims_without_evidence_total": sum(s["none"] for s in no_ev.values()),
        "claims_without_evidence_but_mirror_of_another": sum(1 for c in claims if c["id"] not in ev_class
                                                              and c["id"] in mirrored_to),
        "theme_epoch_window_cover_not_linked": theme_window_cover(cx),
    }


def manifest(out_dir):
    """Every file of every volume with its size and SHA-256, and what a fresh lab reader counts."""
    vols, total = {}, 0
    for name in sorted(os.listdir(out_dir)):
        vp = os.path.join(out_dir, name)
        if not name.endswith(".dux1n") or not os.path.isdir(vp):
            continue
        files = []
        for root, _, fs in os.walk(vp):
            for f in sorted(fs):
                p = os.path.join(root, f)
                if f == "writer.lock":
                    continue
                h = hashlib.sha256()
                with open(p, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                files.append({"path": os.path.relpath(p, vp).replace("\\", "/"), "bytes": os.path.getsize(p),
                              "sha256": h.hexdigest()})
                total += os.path.getsize(p)
        v = open_volume(vp, "lab")
        try:
            read = {k: int(v.count(kind=k)) for k in ("block", "link", "reading")}
            read["CLAIM/1"] = int(v.count(kind="block", type="CLAIM/1"))
            read["last_seq"] = int(v.last_seq)
        finally:
            v.close()
        vols[name] = {"bytes": sum(f["bytes"] for f in files), "files": files, "reader_counts": read}
    return {"volumes": vols, "total_bytes": total}


def build(data_dir, out_dir, now=None, seal_records=65536, only_rules=None):
    now = float(now if now is not None else time.time())
    st = Stores(data_dir)
    try:
        claims, dupes = mirror.all_claims(st)
        cx = rules.Ctx(st, claims)
        proposals, rule_counts = rules.run(cx, only=only_rules)
        stats = compute_stats(cx, claims, proposals, rule_counts)
        stats["duplicate_home_ids"] = dupes
        frag_meta = cx.frags
        counts, refused = write_volumes(out_dir, claims, proposals, frag_meta, now, seal_records)
        stats["missing_stores"] = sorted(set(st.missing))
    finally:
        st.close()
    stats["records_written"] = counts
    stats["refused_by_writer"] = {"count": len(refused), "by_rule": {}, "sample_ids": [r["id"] for r in refused[:10]]}
    for r in refused:
        k = "%s %s %s" % (r["rule"], r["kind"], r["type"])
        stats["refused_by_writer"]["by_rule"][k] = stats["refused_by_writer"]["by_rule"].get(k, 0) + 1
    stats["manifest"] = manifest(out_dir)
    stats["built_at"] = now
    return stats


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", required=True, help="the data folder to read (read-only)")
    ap.add_argument("--out", required=True, help="folder for the volumes; must not be under the data folder")
    ap.add_argument("--stats", help="write the counts as JSON here")
    ap.add_argument("--copy-to", help="copy the volumes here when their total is under --max-mb")
    ap.add_argument("--max-mb", type=float, default=20.0)
    a = ap.parse_args(argv)
    data, out = os.path.abspath(a.data), os.path.abspath(a.out)
    for p in (out, os.path.abspath(a.copy_to) if a.copy_to else None, os.path.abspath(a.stats) if a.stats else None):
        if p and os.path.commonpath([data, p]) == data:
            sys.exit("refused: %s is under the data folder; this tool never writes there" % p)
    t0 = time.time()
    stats = build(data, out)
    stats["seconds"] = round(time.time() - t0, 1)
    total = stats["manifest"]["total_bytes"]
    stats["volumes_copied_to"] = None
    if a.copy_to and total < a.max_mb * 1024 * 1024:
        for name in stats["manifest"]["volumes"]:
            dst = os.path.join(a.copy_to, name)
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(os.path.join(out, name), dst, ignore=shutil.ignore_patterns("writer.lock"))
        stats["volumes_copied_to"] = a.copy_to.replace("\\", "/")
    if a.stats:
        os.makedirs(os.path.dirname(os.path.abspath(a.stats)), exist_ok=True)
        with open(a.stats, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=1, sort_keys=True)
    print("claims %d | links %s | readings %d | fragments %d | tied cumulative %s (%s %%) | claims without evidence %d"
          % (stats["claims_total"], stats["links_by_type"], stats["readings"], stats["fragments_total"],
             stats["tied_fragments_cumulative"], stats["tied_share_cumulative_pct"],
             stats["claims_without_evidence_total"]))
    print("rules: " + "; ".join("%s[%s] %d" % (r["name"], r["cls"], r["links"]) for r in stats["rules"]))
    print("refused by writer %d %s | volumes %.2f MB | copied to %s | %.1f s"
          % (stats["refused_by_writer"]["count"], stats["refused_by_writer"]["by_rule"], total / 1048576.0,
             stats["volumes_copied_to"], stats["seconds"]))


if __name__ == "__main__":
    main()
