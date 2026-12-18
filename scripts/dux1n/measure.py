"""Measurements for the open points of spec 4.8 (job J-5950). Writes docs/lab/J-5950_data/measurements.json.

  python -m scripts.dux1n.measure
"""
import json
import os
import sys
import tempfile
import time

import numpy as np
from compression import zstd

from . import fmt, model as M, open_volume
from .jcs import canon_jcs
from .lab import leak_test
from .writer import Writer

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs", "lab", "J-5950_data", "measurements.json")
P0 = os.path.join(ROOT, "docs", "lab", "dux1_phase0", "volumes")
E = {"by": "du", "who": "du", "via": "measure/1", "visibility": "du", "at": 1797000000.0}
EL = {"by": "script", "who": "measure", "via": "measure/1", "visibility": "lab", "at": 1797000000.0, "src": "gen"}


def fill(w, n, base=0):
    """n records: 40% blocks, 40% links between them, 20% readings by three raters."""
    nb = n * 2 // 5
    for i in range(nb):
        w.append({"k": "block", "id": "n:%d" % (base + i), "t": "NOTE/1", "rev": 1,
                  "body": {"text": "a note about thyme and the shore, number %d, with some ordinary words" % i}, **E})
    for i in range(nb):
        w.append(M.link("l:%d" % (base + i), "SUPPORTS/1", [{"id": "n:%d" % (base + i), "role": "from"},
                                                           {"id": "n:%d" % (base + (i * 7 + 1) % nb), "role": "to"}], **E))
    raters = ("du", "model:gemma3:12b@judge1", "script:co_recall")
    for i in range(n - 2 * nb):
        r = raters[i % 3]
        w.append(M.reading("r:%d" % (base + i), "l:%d" % (base + (i * 3) % nb), r, "pair_read/2", verdict="partly",
                           num=0.25 + (i % 7) / 10, space="space:s", numkind="similarity", taken=1797000000.0 + i,
                           **(E if r == "du" else EL)))


def timeit(fn, n):
    t0 = time.perf_counter()
    for i in range(n):
        fn(i)
    return (time.perf_counter() - t0) / n


def main():
    res = {"python": sys.version.split()[0], "numpy": np.__version__, "zstd": zstd.zstd_version, "date": time.strftime("%Y-%m-%d")}
    reg = M.TypeRegistry([M.link_type_block("SUPPORTS")])
    quiet = dict(registry=reg, leak_test=False, auto_seal=False, fsync_frames=10 ** 9, fsync_bytes=10 ** 12, fsync_s=3600)
    with tempfile.TemporaryDirectory(prefix="dux1n_m_", ignore_cleanup_errors=True) as d:
        # ---- open point 1: one-time tail decode for a fresh reader; append rate
        for n in (16384, 65536):
            p = os.path.join(d, "tail%d.dux1n" % n)
            w = Writer(p, name="m", create=True, **quiet)
            t0 = time.perf_counter()
            fill(w, n)
            w.commit()
            ap = (time.perf_counter() - t0) / n
            t0 = time.perf_counter()
            v = open_volume(p, "lab", registry=reg)
            dec = time.perf_counter() - t0
            q = timeit(lambda i: v.links("n:%d" % (i % 1000)), 300)
            v.close()
            res["tail_%d" % n] = {"append_us_per_record_no_fsync": round(ap * 1e6, 1), "fresh_reader_decode_s": round(dec, 3),
                                  "links_on_tail_us": round(q * 1e6, 1), "tail_file_mb": round(os.path.getsize(
                                      os.path.join(p, "tail", os.listdir(os.path.join(p, "tail"))[0])) / 1e6, 2)}
            if n == 65536:
                t0 = time.perf_counter()
                w.seal()
                res["seal_65536_s"] = round(time.perf_counter() - t0, 2)
                res["segment_65536_mb"] = round(os.path.getsize(os.path.join(p, "seg", "00000001.dxs")) / 1e6, 2)
            w.close(seal=False)
        # ---- sealed lookups and open point 3 (cur): 5 segments of 60,000 records
        p = os.path.join(d, "big.dux1n")
        w = Writer(p, name="m", create=True, **quiet)
        for s in range(5):
            fill(w, 60000, base=s * 100000)
            w.seal()
        w.close(seal=False)
        t0 = time.perf_counter()
        lab = open_volume(p, "lab", registry=reg)
        t_open = time.perf_counter() - t0
        du = open_volume(p, "du", registry=reg)
        e = lab._e
        t0 = time.perf_counter()
        ix = e._build_index(e.units, None, True)
        t_cur = time.perf_counter() - t0
        nrid = len(ix.cur)
        res["sealed_300k"] = {
            "records": 300000, "segments": 5, "rids": nrid, "open_s": round(t_open, 3), "cur_build_s": round(t_cur, 4),
            "cur_bytes": int(ix.cur.nbytes), "cur_build_s_per_5M_rids_extrapolated": round(t_cur * 5e6 / nrid, 2),
            "links_on_us_lab": round(timeit(lambda i: lab.links("n:%d" % (i * 37 % 24000)), 500) * 1e6, 1),
            "links_on_us_du": round(timeit(lambda i: du.links("n:%d" % (i * 37 % 24000)), 500) * 1e6, 1),
            "readings_us_lab": round(timeit(lambda i: lab.readings("l:%d" % (i * 3 % 24000)), 500) * 1e6, 1),
            "pair_read_hit_us": round(timeit(lambda i: lab.pair_read("n:%d" % (i * 3 % 24000), "n:%d" % ((i * 3 % 24000 * 7 + 1) % 24000), "du"), 300) * 1e6, 1),
            "pair_read_miss_us": round(timeit(lambda i: lab.pair_read("n:%d" % i, "n:%d" % (i + 100000), "du"), 300) * 1e6, 1),
            "fetch_100_ids_us": round(timeit(lambda i: lab.fetch(["n:%d" % (i * 100 + k) for k in range(100)]), 50) * 1e6, 1),
            "id_to_rid_us": round(timeit(lambda i: e.rids_of(["n:%d" % (i * 13 % 24000)]), 500) * 1e6, 1)}
        # real pair-filter false positives on this volume: pairs that were never read
        rids = e.rids_of(["n:%d" % i for i in range(20000)])
        miss = fmt.pair_keys(rids[:-1], rids[1:] + 5000000, "du")
        u = e.units[0]
        bits = u._cache.get("PAIR") if u.pair_maybe(miss[:1]) or True else None
        fp = float(fmt.bloom_test(u._cache["PAIR"], miss).mean())
        res["sealed_300k"]["pair_filter_bits"] = int(len(u._cache["PAIR"]) * 8)
        res["sealed_300k"]["pair_filter_fp_rate_on_unread_pairs"] = fp
        t0 = time.perf_counter()
        probs = leak_test(p, registry=reg, max_ids=2000)
        res["leak_test"] = {"ids": 2000, "seconds": round(time.perf_counter() - t0, 2), "problems": len(probs)}
        lab.close(), du.close()
    # ---- open point 7: filter false-positive rate at the two ends of the power-of-two rounding
    rng = np.random.default_rng(5950)
    for label, n in (("10.0_bits_per_key", 104857), ("19.1_bits_per_key", 55000), ("12.8_bits_per_key", 82000)):
        keys = rng.integers(0, 2 ** 63, n, dtype=np.uint64)
        probe = rng.integers(0, 2 ** 63, 1000000, dtype=np.uint64) | np.uint64(1 << 63)
        bits = fmt.bloom_build(keys)
        assert fmt.bloom_test(bits, keys).all()
        res.setdefault("pair_filter", {})[label] = {"keys": n, "m_bits": len(bits) * 8,
                                                    "fp_rate": float(fmt.bloom_test(bits, probe).mean())}
    # ---- open point 2: zstd byte determinism within one process
    blocks = [os.urandom(200) + (b"the quick brown fox %d " % i) * 2500 for i in range(40)]
    zd = zstd.train_dict([b[:4000] for b in blocks] * 30, 16384)
    same = all(zstd.compress(b, level=10) == zstd.compress(b, level=10) for b in blocks)
    same_d = all(zstd.compress(b, level=10, zstd_dict=zd) == zstd.compress(b, level=10, zstd_dict=zstd.ZstdDict(zd.dict_content))
                 for b in blocks)
    s1, _ = fmt.blocked_encode(blocks, zd)
    s2, _ = fmt.blocked_encode(blocks, zstd.ZstdDict(zd.dict_content))
    res["zstd_determinism"] = {"same_bytes_no_dict": same, "same_bytes_with_dict_reloaded": same_d,
                               "blocked_stream_identical": s1 == s2,
                               "train_dict_repeatable": zstd.train_dict([b[:4000] for b in blocks] * 30, 16384).dict_content == zd.dict_content}
    # ---- open point 6: does one dictionary serve all volumes (prototype lab text, if on disk)
    if os.path.exists(os.path.join(P0, "tuples.dux1")):
        def items(vol, limit=12000):
            out = []
            with open(os.path.join(P0, vol + ".dux1"), encoding="utf-8") as f:
                for i, line in enumerate(f):
                    if i and len(out) < limit:
                        r = json.loads(line)
                        out.append(json.dumps({k: v for k, v in r.items() if k in ("body", "src", "times", "evidence")},
                                              separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
            return out
        vols = {v: items(v) for v in ("tuples", "world", "links", "concepts")}
        d_tuples = zstd.train_dict(vols["tuples"][:10000], fmt.DICT_SIZE)
        mixed = [x for v in vols.values() for x in v[::3]]
        d_mixed = zstd.train_dict(mixed, fmt.DICT_SIZE)
        table = {}
        for v, it in vols.items():
            raw = sum(len(x) for x in it)
            row = {"items": len(it), "raw_mb": round(raw / 1e6, 2)}
            for label, zdx in (("none", None), ("dict_from_tuples", d_tuples), ("dict_from_mixed", d_mixed)):
                row["ratio_" + label] = round(raw / len(fmt.blocked_encode(it, zdx)[0]), 2)
            try:
                own = zstd.train_dict(it[:10000], fmt.DICT_SIZE)
                row["ratio_dict_from_itself"] = round(raw / len(fmt.blocked_encode(it, own)[0]), 2)
            except zstd.ZstdError:
                row["ratio_dict_from_itself"] = None
            table[v] = row
        res["dictionary"] = table
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
