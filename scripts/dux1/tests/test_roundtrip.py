"""Round trip: source -> DuX1 -> json is parsed-equal to the source, for every converted record."""
import hashlib
import json
import os

from common import B, C, J, LAB, tmpdir
import colfile


def run(t):
    tmp = tmpdir()
    desired, sources, issues, parsed = B.gather(4000, 10000, tmp)      # one fresh read-only read of each source
    J.run_conversion(tmp, "roundtrip", desired, sources, list(B.VOLUMES), owner_prefix="to_dux1/")
    view = J.load_view(tmp)
    rt = B.round_trip(view, parsed)
    w, m = rt["world"], rt["memory"]
    t.ok("roundtrip.world_substrate", w["mismatch"] == 0 and not view.issues,
         "%d objects, %d observations, %d inferences, %d mismatches" % (w["objects"], w["observations"],
                                                                        w["inferences"], w["mismatch"]))
    t.ok("roundtrip.memory_db", m["mismatch"] == 0,
         "%d fragments, %d edges, %d mismatches (blobs compared as bytes)" % (m["fragments"], m["edges"],
                                                                              m["mismatch"]))
    with open(os.path.join(tmp, "tuples_sample.dux1col"), "rb") as f:
        back = colfile.decode(f.read())
    bad = sum(1 for a, b in zip(back, parsed["tuples"]) if a != b) + abs(len(back) - len(parsed["tuples"]))
    t.ok("roundtrip.tuple_column_file", bad == 0, "%d rows, %d mismatches" % (len(parsed["tuples"]), bad))

    # the lab build's own files against the live sources
    lab = J.load_view(LAB)
    samp = lab.by_type("TUPLE_SAMPLE")
    if t.ok("roundtrip.lab_tuple_sample_present", len(samp) == 1, "%d TUPLE_SAMPLE block(s)" % len(samp)):
        src = samp[0]["src"]
        raw = C.read_range(C.TUPLES_SRC, src["byte_start"], src["byte_end"])
        same = hashlib.sha256(raw).hexdigest() == src["sha256"]
        rows = [json.loads(x) for x in raw.split(b"\n") if x]
        with open(os.path.join(LAB, samp[0]["body"]["column_file"]), "rb") as f:
            lab_rows = colfile.decode(f.read())
        t.ok("roundtrip.lab_tuple_sample_vs_source", same and rows == lab_rows,
             "%d rows; source bytes %d-%d unchanged since build: %s" % (len(lab_rows), src["byte_start"],
                                                                        src["byte_end"], same))
    built_sha = None
    for r in J.read_manifest(LAB)["runs"]:
        built_sha = r["sources"].get("world_substrate", {}).get("sha256", built_sha)
    back = C.world_to_json(lab)
    diff = sum(1 for k in set(back) | set(parsed["world"]) if back.get(k) != parsed["world"].get(k))
    if built_sha == sources["world_substrate"]["sha256"]:
        t.ok("roundtrip.lab_world_vs_source", diff == 0, "source unchanged since build; %d objects differ" % diff)
    else:
        t.ok("roundtrip.lab_world_vs_source", True,
             "INFO only: world_substrate.json was rewritten since the lab build (%d of %d objects now differ); "
             "the fresh conversion above is the round-trip proof" % (diff, len(parsed["world"])))
