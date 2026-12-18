"""Native writer #1: cat sightings as claims with plural, never-averaged assessments. Synthetic rows only."""
from common import J, tmpdir
import native_sightings as N
import projection as P
import door as D
import validate as V


def run(t):
    N.register()
    try:
        _run(t)
    finally:
        N.unregister()


def _run(t):
    ref = [(1, {"ts": 100.0, "source": "look", "which": "tom", "text": "the cat on the wall"}),       # label tom, inside a visit
           (2, {"ts": 500.0, "source": "look", "which": "tom", "text": "the black cat"}),             # label tom, outside every visit
           (3, {"ts": 110.0, "source": "look", "which": None, "text": "something grey"}),             # unlabelled, inside a visit
           (4, {"ts": 900.0, "source": "look", "which": "grey", "text": "her by the fire"}),          # label grey
           (5, {"ts": 950.0, "source": "look", "which": None, "text": "the sea"}),                    # nothing at all
           (6, {"ts": 120.0, "source": "census", "which": "tom", "text": "not a sighting"})]          # another source: not a sighting
    tom = [(1, {"ts": 90.0, "kind": "visit_begin"}), (2, {"ts": 200.0, "kind": "visit_end"}), (3, {"ts": 1000.0, "kind": "visit_begin"})]
    wins = N.tom_windows(tom)
    t.ok("native.windows", wins == [(90.0, 200.0), (1000.0, None)], str(wins))
    blocks, rels, info = N.build(ref, tom)
    t.ok("native.counts", info["sightings"] == 5 and info["claims"] == 5 and info["assess"] == 10 and len(blocks) == 2 + 5 + 5 + 10,
         "5 look rows (the census row is not a sighting), 5 claims, 2 methods each")
    ag = N.agreement(info["per_claim"])
    t.ok("native.agreement_not_averaged",
         ag["corroborated (both support)"] == 1 and ag["single method supports (the other silent)"] == 2
         and ag["against only"] == 1 and ag["no method has evidence"] == 1 and ag["contradicted (one supports, one against)"] == 0, str(ag))
    outs = info["outcomes"]
    t.ok("native.silence_is_not_against", outs[("visit_window_v1", "no_evidence")] == 3 and ("visit_window_v1", "against") not in outs,
         "a look outside every window is no_evidence, never against")
    folder = tmpdir()
    srcs = {"cat_referent_ledger": {"store": "FIXTURE"}}
    J.run_conversion(folder, "native-1", {"native": blocks + rels}, srcs, ["native"], owner_prefix="to_dux1/")
    rep = V.validate_dir(folder)
    t.ok("native.validator_clean", rep.ok, "%d error(s) %s" % (len(rep.errors), [(e["rule"], e["id"]) for e in rep.errors][:3]))
    view = J.load_view(folder)
    t.ok("native.round_trip", N.to_view_rows(view) == info["per_claim"], "every claim's assessments read back")
    P.build(folder)
    d = D.Door(folder, "lab")
    ev = d.evidence_for("claim:sight:1:tom", 1, 50)
    kinds = sorted((it["link"]["t"], it["link"]["status"]) for it in ev["items"])
    meths = sorted(it["record"]["body"]["method"] for it in ev["items"] if it["link"]["t"] == "ASSESSES")
    d.close()
    t.ok("native.door_evidence_for", kinds == [("ABOUT", "candidate"), ("ASSESSES", "candidate"), ("ASSESSES", "candidate"), ("SUPPORTS", "candidate")]
         and meths == ["text_cue_v1", "visit_window_v1"], "the existing door shows both assessments, the entity and the sighting, all candidates: %s" % kinds)
