"""J-5531 / D-1254: the roll-up sits beside the factory ranking and never changes it. In-memory edge table only."""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import door_streams as DS  # noqa: E402


class Fake(DS.StreamDoor):
    def __init__(self, edges):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE edge (src TEXT, dst TEXT, t TEXT, status TEXT)")
        self.db.executemany("INSERT INTO edge VALUES (?,?,?,?)", edges)

    def _gate(self, q, args):
        return None

    def _row(self, rid):
        return (rid,)

    def _body(self, rid):
        return {"name": rid}

    def canonical_of(self, rid):
        return rid

    def disputed_claims(self):
        return []

    def _answer(self, q, args, items, truncated=False, missing=None, contradictions=None, status=None, extra=None):
        return dict(extra or {}, items=items, truncated=truncated, missing=missing)


def _edges():
    out = []
    # "big" has 2 streams; "think" 1 of its own; its two parts add one new stream each; a rejected link adds none
    for i, (fac, stream) in enumerate([("big", "s1"), ("big", "s2"), ("think", "s1"), ("p1", "s3"), ("p2", "s4"),
                                       ("no", "s5")]):
        out += [("h%d" % i, fac, "RUNS_AT", None), ("h%d" % i, stream, "HOP_OF", None)]
    out += [("p1", "think", "PART_OF", None), ("p2", "think", "PART_OF", None), ("no", "think", "PART_OF", "rejected"),
            ("l1", "h3", "LOST_AT", None)]
    return out


def test_rollup_beside_ranking():
    d = Fake(_edges())
    before = d.factories_by_impact(1)["items"]
    a = d.rollup_beside_ranking("think", limit=1)
    assert a["items"] == before and a["items"][0]["factory"] == "big"
    r = a["rollup"]
    assert (r["streams"], r["hops"], r["hops_at_parts"], r["losses"], r["parts_linked"]) == (3, 3, 2, 1, 2)
    assert r["place_if_ranked"] == 1 and r["would_change_top"]


def test_no_parts():
    a = Fake(_edges()).rollup_beside_ranking("big")
    assert a["rollup"]["streams"] == 2 and a["missing"]


if __name__ == "__main__":
    test_rollup_beside_ranking()
    test_no_parts()
    print("OK")
