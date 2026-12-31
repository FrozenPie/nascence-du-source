"""J-5177: text-based join of data/moments.jsonl to memory fragments + dry-run fold into a .dux1 volume (lab only).
Args: WORKDB_FOLDER (copy of nascence.db(+wal,shm)) OUTDIR (docs/lab/J-5177_data) PINNED_BYTES (range of moments.jsonl to read)
Live moments.jsonl is opened read-only. Nothing live is written.
NORMALISATION (exact): unicodedata NFC; CRLF and CR -> LF; every run of Unicode whitespace (str.split()) -> one ASCII space;
strip ends. Case, punctuation and digits are NOT changed. Empty normalised text never matches.
JOIN: group moments and fragments (any origin) by normalised text. 1 moment + 1 fragment -> matched (text_unique).
Otherwise a moment is matched only if exactly ONE text-equal fragment lies within 300 s AND that fragment is within 300 s of
exactly ONE text-equal moment (mutual unique, time used only as tie-break). Anything else = ambiguous -> kept standalone."""
import base64, bisect, difflib, hashlib, json, os, sqlite3, sys, time, unicodedata
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/..")
from dux1 import journal as J

W, OUT, PIN = sys.argv[1], sys.argv[2], int(sys.argv[3])
SRC = "data/moments.jsonl"
os.makedirs(OUT, exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFC", s or "").replace("\r\n", "\n").replace("\r", "\n")
    return " ".join(s.split())


def lsha(b):
    return hashlib.sha256(b).hexdigest()


t0 = time.time()
res = {}

# ---- pass 1 over moments (pinned range): offset, length, ts, normalised text, line sha
M = []   # (off, len, ts, ntext, sha)
with open(SRC, "rb") as f:
    off = 0
    for raw in f:
        if off + len(raw) > PIN:
            break
        d = json.loads(raw)
        M.append((off, len(raw), d["ts"], norm(d.get("thought", "")), lsha(raw)))
        off += len(raw)
assert off == PIN, (off, PIN)
res["moments_total"] = len(M)
res["pinned_bytes"] = PIN
res["moments_empty_thought"] = sum(1 for m in M if not m[3])

c = sqlite3.connect(os.path.join(W, "nascence.db"))
c.row_factory = sqlite3.Row
F = {}   # fid -> (ts, ntext, origin, own_moment_ts)
for fid, ts, content, origin, own in c.execute(
        "select f.fragment_id,f.timestamp,f.content,f.origin,fc.own_moment_ts from memory_fragments f left join fragment_context fc using(fragment_id)"):
    F[fid] = (ts, norm(content), origin, own)
res["fragments_total"] = len(F)

# ---- join
fby = {}
mby = {}
for fid, v in F.items():
    if v[1]:
        fby.setdefault(v[1], []).append(fid)
for i, m in enumerate(M):
    if m[3]:
        mby.setdefault(m[3], []).append(i)
match = {}   # moment idx -> (fid, how)
cls = {}
for i, m in enumerate(M):
    if not m[3]:
        cls[i] = "empty"
        continue
    fs = fby.get(m[3])
    if not fs:
        cls[i] = "no_text_candidate"
        continue
    ms = mby[m[3]]
    if len(fs) == 1 and len(ms) == 1:
        match[i] = (fs[0], "text_unique")
        cls[i] = "text_unique"
        continue
    near = [fid for fid in fs if abs(F[fid][0] - m[2]) <= 300]
    if len(near) == 1:
        back = [j for j in ms if abs(M[j][2] - F[near[0]][0]) <= 300]
        if back == [i]:
            match[i] = (near[0], "time_tiebreak")
            cls[i] = "time_tiebreak"
            continue
    cls[i] = "ambiguous"
claimed = {}
for i, (fid, how) in match.items():
    claimed.setdefault(fid, []).append(i)
assert all(len(v) == 1 for v in claimed.values())     # strictly one-to-one
cnt = {}
for v in cls.values():
    cnt[v] = cnt.get(v, 0) + 1
res["moment_classes"] = cnt
res["matched_total"] = len(match)
res["matched_fragment_origin"] = {}
for fid in claimed:
    o = F[fid][2]
    res["matched_fragment_origin"][o] = res["matched_fragment_origin"].get(o, 0) + 1
it = [fid for fid, v in F.items() if v[2] == "inner_thought"]
res["inner_thought_fragments"] = len(it)
res["inner_thought_fragments_unmatched"] = sum(1 for fid in it if fid not in claimed)
res["inner_thought_unmatched_empty_text"] = sum(1 for fid in it if fid not in claimed and not F[fid][1])
res["inner_thought_unmatched_but_text_has_moment_candidates"] = sum(1 for fid in it if fid not in claimed and F[fid][1] in mby)
res["fragments_unmatched_all_origins"] = len(F) - len(claimed)
dt = sorted(abs(F[fid][0] - M[i][2]) for i, (fid, h) in match.items())
if dt:
    res["matched_time_gap_s"] = {"median": dt[len(dt) // 2], "p95": dt[int(len(dt) * .95)], "p99": dt[int(len(dt) * .99)],
                                 "max": dt[-1], "over_300": sum(1 for x in dt if x > 300)}

# ---- comparison with own_moment_ts and 300 s nearest heuristic
mts = {}
for i, m in enumerate(M):
    mts.setdefault(round(m[2], 3), []).append(i)
cmp_own = {"pairs": 0, "no_moment_at_ts": 0, "same_text_pairs": 0, "agree_text_join": 0,
           "disagree_text_join_other_fragment": 0, "moment_not_text_matched": 0}
for fid, v in F.items():
    if v[3] is None:
        continue
    cmp_own["pairs"] += 1
    idx = mts.get(round(v[3], 3))
    if not idx:
        cmp_own["no_moment_at_ts"] += 1
        continue
    j = idx[0]
    if M[j][3] and M[j][3] == v[1]:
        cmp_own["same_text_pairs"] += 1
    if j in match:
        cmp_own["agree_text_join" if match[j][0] == fid else "disagree_text_join_other_fragment"] += 1
    else:
        cmp_own["moment_not_text_matched"] += 1
res["cmp_own_moment_ts"] = cmp_own
cand = sorted((v[0], fid) for fid, v in F.items() if v[2] == "inner_thought")
cts = [x[0] for x in cand]


def nearest(ts):
    j = bisect.bisect_left(cts, ts)
    best = None
    for k in (j - 1, j):
        if 0 <= k < len(cand) and abs(cand[k][0] - ts) <= 300 and (best is None or abs(cand[k][0] - ts) < abs(cand[best][0] - ts)):
            best = k
    return best


cmp_h = {"moments": len(M), "no_inner_thought_within_300s": 0, "nearest_exists": 0, "text_matched_moments": len(match),
         "text_matched_nearest_agrees": 0, "text_matched_nearest_differs": 0,
         "text_matched_no_inner_thought_within_300s": 0, "nearest_exists_but_not_text_matched": 0}
nearest_of = {}
for i, m in enumerate(M):
    b = nearest(m[2])
    nearest_of[i] = b
    if b is None:
        cmp_h["no_inner_thought_within_300s"] += 1
    else:
        cmp_h["nearest_exists"] += 1
    if i in match:
        if b is None:
            cmp_h["text_matched_no_inner_thought_within_300s"] += 1
        elif cand[b][1] == match[i][0]:
            cmp_h["text_matched_nearest_agrees"] += 1
        else:
            cmp_h["text_matched_nearest_differs"] += 1
    elif b is not None:
        cmp_h["nearest_exists_but_not_text_matched"] += 1
res["cmp_300s_nearest_heuristic"] = cmp_h
noit = [i for i in range(len(M)) if nearest_of[i] is None]
res["no_inner_thought_moments"] = {"n": len(noit), "text_matched_anyway": sum(1 for i in noit if i in match), "classes": {}}
for i in noit:
    k = cls[i]
    res["no_inner_thought_moments"]["classes"][k] = res["no_inner_thought_moments"]["classes"].get(k, 0) + 1

# ---- samples (full text stored here; the report truncates)
samples = []


def pick(kind, n):
    ids = [i for i in range(len(M)) if cls[i] == kind]
    step = max(1, len(ids) // max(n, 1))
    return ids[::step][:n]


with open(SRC, "rb") as f:
    for kind, n in (("no_text_candidate", 8), ("ambiguous", 10), ("empty", 2)):
        for i in pick(kind, n):
            f.seek(M[i][0])
            d = json.loads(f.read(M[i][1]))
            b = nearest_of[i]
            s = {"kind": kind, "moment_idx": i, "ts": M[i][2], "source": d.get("source"), "thought": d.get("thought")}
            if b is not None:
                ft = c.execute("select content from memory_fragments where fragment_id=?", (cand[b][1],)).fetchone()[0]
                s["nearest_fragment_dt"] = round(cand[b][0] - M[i][2], 2)
                s["nearest_fragment_text"] = ft
                s["similarity"] = round(difflib.SequenceMatcher(None, M[i][3], norm(ft), autojunk=False).ratio(), 3)
            if kind == "ambiguous":
                s["text_equal_fragments"] = [(fid, F[fid][0], F[fid][2]) for fid in fby[M[i][3]]][:6]
                s["text_equal_moments"] = len(mby[M[i][3]])
            samples.append(s)
why = {"no_fragment_within_300s": 0, "near_same_text_ge_0.9": 0, "similar_0.5_to_0.9": 0, "different_lt_0.5": 0}
for i in range(len(M)):
    if cls[i] != "no_text_candidate":
        continue
    b = nearest_of[i]
    if b is None:
        why["no_fragment_within_300s"] += 1
        continue
    ft = F[cand[b][1]][1]
    a = M[i][3]
    if abs(len(a) - len(ft)) > 0.5 * max(len(a), len(ft), 1):
        r = 0.0
    else:
        r = difflib.SequenceMatcher(None, a, ft, autojunk=False).quick_ratio()
    why["near_same_text_ge_0.9" if r >= .9 else "similar_0.5_to_0.9" if r >= .5 else "different_lt_0.5"] += 1
res["why_no_text_candidate_(similarity_upper_bound_vs_nearest_inner_thought)"] = why
json.dump(samples, open(os.path.join(OUT, "samples.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
res["secs_join"] = round(time.time() - t0, 1)
json.dump(res, open(os.path.join(OUT, "join_results.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
sys.stdout.flush()

# ---- fold dry run
DIM = 384
EMBF = "arr_moment_emb__moments_emb384.f32"
for fn in os.listdir(OUT):
    if fn.endswith((".dux1", ".f32")):
        os.remove(os.path.join(OUT, fn))
arr = np.zeros((len(M), DIM), dtype=np.float32)
vw = J.VolumeWriter(OUT, "moments_fold")
stat = {"blocks_matched": 0, "standalone": 0, "emb_array": 0, "emb_inline": 0, "emb_none": 0, "raw_fallback": 0,
        "matched_emb_bit_identical_to_fragment": 0, "matched_emb_differs": 0}
with open(SRC, "rb") as f:
    for i, m in enumerate(M):
        raw = f.read(m[1])
        assert lsha(raw) == m[4]
        d = json.loads(raw)
        body = {k: v for k, v in d.items() if k != "emb"}
        eol = "\r\n" if raw.endswith(b"\r\n") else "\n"
        mom = {"fields": body, "emb_at": list(d).index("emb") if "emb" in d else None, "eol": eol, "line_sha": m[4], "line_bytes": m[1]}
        e = d.get("emb")
        ref = None
        if e is None:
            stat["emb_none"] += 1
        else:
            a = None
            if len(e) == DIM:
                a = np.asarray(e, dtype=np.float32)
                if a.tolist() != e:
                    a = None
            if a is not None:
                arr[i] = a
                stat["emb_array"] += 1
                ref = {"file": EMBF, "row": i, "sha": hashlib.sha256(a.tobytes()).hexdigest()[:16]}
            else:
                stat["emb_inline"] += 1
                ref = {"inline": e}
        try:
            if json.dumps(d).encode("utf-8") + eol.encode() == raw:
                mom["ascii"] = True
            elif json.dumps(d, ensure_ascii=False).encode("utf-8") + eol.encode() == raw:
                mom["ascii"] = False
                stat["ensure_ascii_false"] = stat.get("ensure_ascii_false", 0) + 1
            else:
                raise ValueError("reserialisation differs")
            J.encode_line({"x": mom})
        except Exception:
            stat["raw_fallback"] += 1
            mom["raw_b64"] = base64.b64encode(raw).decode("ascii")
        if i in match:
            fid = match[i][0]
            fr = c.execute("select fragment_id,timestamp,origin,content,embedding from memory_fragments where fragment_id=?", (fid,)).fetchone()
            if e is not None and fr["embedding"] is not None and len(fr["embedding"]) == DIM * 4 and np.asarray(e, dtype=np.float32).tobytes() == fr["embedding"]:
                stat["matched_emb_bit_identical_to_fragment"] += 1
            else:
                stat["matched_emb_differs"] += 1
            rec = {"k": "block", "id": "frag:" + fid, "t": "EXPERIENCE/1", "by": "du", "via": "fold_dryrun/j5177", "visibility": "du",
                   "origin": "imported", "times": {"experienced": fr["timestamp"], "moment_ts": d["ts"]},
                   "src": {"store": "nascence.db", "table": "memory_fragments", "pk": fid},
                   "body": {"fragment": {"fragment_id": fid, "timestamp": fr["timestamp"], "origin": fr["origin"], "content": fr["content"]},
                            "moment": mom, "join": match[i][1], "moment_idx": i}, "emb": {"moment": ref}}
            stat["blocks_matched"] += 1
        else:
            rec = {"k": "block", "id": "moment:%d" % i, "t": "MOMENT/1", "by": "du", "via": "fold_dryrun/j5177", "visibility": "du",
                   "origin": "imported", "times": {"experienced": d["ts"]}, "src": {"store": "moments.jsonl", "pk": i, "off": m[0]},
                   "body": {"moment": mom, "join": cls[i], "moment_idx": i}, "emb": {"moment": ref}}
            stat["standalone"] += 1
        vw.append(rec)
vw.close()
arr.tofile(os.path.join(OUT, EMBF))
vol = J.volume_path(OUT, "moments_fold")
stat["volume_bytes"] = os.path.getsize(vol)
stat["array_bytes"] = os.path.getsize(os.path.join(OUT, EMBF))
stat["secs_fold"] = round(time.time() - t0, 1)
res["fold"] = stat
print(json.dumps(stat, indent=1))
sys.stdout.flush()

# ---- verify: rebuild every original line from the volume + array file, compare with the live file's bytes
mm = np.memmap(os.path.join(OUT, EMBF), dtype=np.float32, mode="r", shape=(len(M), DIM))
ok = bad = badline = 0
seen = set()
ex = []
with open(SRC, "rb") as f:
    for ln in J.scan(vol):
        if ln["err"]:
            badline += 1
            continue
        if ln["lineno"] == 1:
            continue
        r = ln["rec"]
        b = r["body"]
        i = b["moment_idx"]
        mom = b["moment"]
        if "raw_b64" in mom:
            out = base64.b64decode(mom["raw_b64"])
        else:
            d = dict(mom["fields"])
            ref = r["emb"]["moment"]
            if ref is not None:
                if "inline" in ref:
                    v = ref["inline"]
                else:
                    assert hashlib.sha256(mm[ref["row"]].tobytes()).hexdigest()[:16] == ref["sha"]
                    v = mm[ref["row"]].tolist()
                items = list(d.items())
                items.insert(mom["emb_at"], ("emb", v))
                d = dict(items)
            out = json.dumps(d, ensure_ascii=mom["ascii"]).encode("utf-8") + mom["eol"].encode()
        f.seek(M[i][0])
        orig = f.read(M[i][1])
        if out == orig and lsha(out) == M[i][4]:
            ok += 1
            seen.add(i)
        else:
            bad += 1
            ex.append(i)
res["verify"] = {"moments_ok": ok, "moments_mismatch": bad, "bad_checksum_lines": badline, "moments_seen": len(seen),
                 "missing": len(M) - len(seen), "mismatch_examples": ex[:5], "secs_total": round(time.time() - t0, 1)}
json.dump(res, open(os.path.join(OUT, "join_results.json"), "w"), indent=1)
print(json.dumps(res["verify"], indent=1))
