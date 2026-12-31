"""J-5198 crash test: hard-kill (TerminateProcess) a real VolumeWriter process mid-append, N trials, in a temp dir.
Checks: damage is confined to the last line, all earlier lines verify, and the writer refuses to append to a damaged
volume until it is repaired (truncate to the last good line), after which appending and scan are clean.
Record sizes mix 0.5 KB to 40 KB so some exceed the 8 KB file buffer (smaller records never tear on a process kill: the buffer flushes whole records). Cannot test an OS crash or power loss (no way to lose the OS page cache here). No data/ is touched."""
import json, os, random, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from dux1 import journal as J
CHILD = r'''
import sys, os
sys.path.insert(0, sys.argv[1]); from dux1 import journal as J
w = J.VolumeWriter(sys.argv[2], "cold_fragments"); i = 0
import random
rnd = random.Random(7)
while True:
    i += 1
    w.append({"k": "block", "id": "frag:%d" % i, "t": "EXPERIENCE/1", "by": "du", "via": "t", "visibility": "du", "origin": "imported", "body": {"content": "x" * rnd.choice([500, 3000, 12000, 40000]) + str(i)}})
    if i % 200 == 0: w.f.flush()
'''
res = []
random.seed(5198)
for trial in range(12):
    d = tempfile.mkdtemp(prefix="dux1crash_")
    p = subprocess.Popen([sys.executable, "-c", CHILD, os.path.join(HERE, ".."), d])
    time.sleep(random.uniform(0.4, 1.6)); p.kill(); p.wait()
    path = J.volume_path(d, "cold_fragments")
    lines = list(J.scan(path))
    good = [l for l in lines if not l["err"]]
    bad = [l for l in lines if l["err"]]
    seqs = [l["rec"]["seq"] for l in good if l["lineno"] > 1]
    r = {"trial": trial, "lines": len(lines), "good": len(good), "bad": [(l["lineno"], l["err"]) for l in bad],
         "bad_only_last": all(l["lineno"] == len(lines) for l in bad), "seq_contiguous": seqs == list(range(1, len(seqs) + 1))}
    # a hard kill never tore a record (see header); simulate the OS-crash tear by cutting 1..3000 bytes off the tail
    r["natural_tear"] = bool(bad)
    if not bad:
        with open(path, "r+b") as f: f.truncate(os.path.getsize(path) - random.randint(1, 3000))
        lines = list(J.scan(path)); bad = [l for l in lines if l["err"]]
        r["simulated_tear_lines_bad"] = [(l["lineno"], l["err"]) for l in bad]; r["bad_only_last"] = all(l["lineno"] == len(lines) for l in bad)
        r["seq_contiguous"] = [l["rec"]["seq"] for l in lines if not l["err"] and l["lineno"] > 1] == list(range(1, len([l for l in lines if not l["err"]])))
    # writer must refuse a damaged volume, then work after truncating to the last good line
    if bad:
        try:
            J.VolumeWriter(d, "cold_fragments"); r["refused_damaged"] = False
        except IOError:
            r["refused_damaged"] = True
        cut = bad[0]["off"]
        with open(path, "r+b") as f: f.truncate(cut)
    w = J.VolumeWriter(d, "cold_fragments"); w.append({"k": "block", "id": "frag:after", "t": "EXPERIENCE/1", "by": "du", "via": "t", "visibility": "du", "origin": "imported", "body": {}}); w.close()
    after = list(J.scan(path))
    r["clean_after_repair"] = not any(l["err"] for l in after); r["after_last_seq"] = after[-1]["rec"]["seq"]
    res.append(r)
print(json.dumps({"trials": len(res), "all_damage_confined_to_last_line": all(r["bad_only_last"] for r in res),
                  "all_seq_contiguous": all(r["seq_contiguous"] for r in res),
                  "natural_tears_after_hard_kill": sum(1 for r in res if r["natural_tear"]),
                  "all_refused_when_damaged": all(r.get("refused_damaged", True) for r in res),
                  "all_clean_after_repair": all(r["clean_after_repair"] for r in res),
                  "good_lines_min_max": [min(r["good"] for r in res), max(r["good"] for r in res)], "detail": res[:3]}, indent=1))
json.dump(res, open(os.path.join(HERE, "..", "..", "docs", "lab", "J-5197_data", "j5198_crash_trials.json"), "w"), indent=1)
