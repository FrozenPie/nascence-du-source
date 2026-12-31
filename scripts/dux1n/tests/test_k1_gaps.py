"""J-6100: the six N1 format gaps K1 found (spec 4.9)."""
import unittest

from common import M, Writer, env, registry, tmpdir

from scripts.dux1n import open_volume


def reg(*more):
    r = registry()
    for b in (M.ext_scheme_block("memory", "du"), M.ext_scheme_block("gauge", "lab"),
              M.link_type_block("PROPOSED", state="candidate", verdicts=["proposed"], tier_ceiling="asserted")) + more:
        r.add_block(b)
    return r


def cand(**kw):
    return env("script", "lab", status="candidate", **kw)


def ends(a, b):
    return [{"role": "from", "id": a}, {"role": "to", "id": b}]


class Gaps(unittest.TestCase):
    def setUp(self):
        self.d = tmpdir()
        self.addCleanup(self.d.cleanup)

    def writer(self, name, **kw):
        w = Writer("%s/%s.dux1n" % (self.d.name, name), create=True, registry=reg(), **kw)
        self.addCleanup(w.close, False)
        return w

    def refused(self, rule, w, rec):
        with self.assertRaises(M.Refused) as c:
            w.append(rec)
        self.assertEqual(c.exception.rule, rule)

    def test_claim_and_join(self):
        w = self.writer("a")
        body = {"kind": "stand", "text": "t", "home": {"path": "p", "key": "id", "id": "1"}}
        w.append(dict({"k": "block", "id": "claim:s:1", "t": "CLAIM/1", "rev": 1, "body": body}, **env()))
        self.refused("V26", w, dict({"k": "block", "id": "claim:s:2", "t": "CLAIM/1", "rev": 1,
                                     "body": {"kind": "stand"}}, **env()))
        self.refused("V27", w, M.link("l:1", "PROPOSED/1", ends("claim:s:1", "ext:memory:1"), join="D", **cand()))
        w.append(M.link("l:2", "PROPOSED/1", ends("claim:s:1", "ext:memory:1"), join="B", **cand()))

    def test_candidate_type_roles_are_checked(self):
        w = self.writer("a")
        self.refused("V22", w, M.link("l:1", "PROPOSED/1", [{"role": "claim", "id": "ext:memory:1"},
                                                           {"role": "to", "id": "ext:memory:2"}], **cand()))
        self.refused("V09", w, M.link("l:2", "PROPOSED/1", ends("ext:memory:1", "ext:memory:2"), tier="causes",
                                      **cand()))
        w.append(M.link("l:3", "NOBODY/1", [{"role": "x", "id": "ext:memory:1"}, {"role": "y", "id": "ext:memory:2"}],
                        **cand()))

    def test_external_end_needs_no_record(self):
        w = self.writer("a")
        w.append(M.text_block("mine", **env()))
        t = M.text_id("mine")
        w.append(M.link("l:mem", "SUPPORTS/1", ends(t, "ext:memory:7"), **env()))
        for bad in ("ext:gauge:1", "ext:other:1"):
            self.refused("V11", w, M.link("l:" + bad[4:], "SUPPORTS/1", ends(t, bad), **env()))
        self.refused("V11", w, M.link("l:pin", "SUPPORTS/1",
                                      [{"role": "from", "id": t}, {"role": "to", "id": "ext:memory:8", "pin": 1}],
                                      **env()))

        def seen():
            v = open_volume(w.path, "du", registry=reg())
            try:
                return (len(v.links(t).seq), len(v.links("ext:memory:7").seq), len(v.fetch(["l:mem"])))
            finally:
                v.close()

        w.commit()
        self.assertEqual(seen(), (1, 1, 1))                   # tail
        w.seal()
        self.assertEqual(seen(), (1, 1, 1))                   # sealed
        w.append(M.external_block("memory", "7", **env("script", "lab")))
        w.commit()
        self.assertEqual(seen(), (0, 0, 0))                   # a record, once written, decides

    def test_far_end_checked_against_a_peer(self):
        a = self.writer("a")
        a.append(M.text_block("here", **env()))
        b = self.writer("b", peers={"a": a})

        def far(i, id):
            return M.link(i, "SUPPORTS/1", [{"role": "from", "id": "ext:memory:1"},
                                            {"role": "to", "id": id, "vol": "a"}], **env("du", "lab"))

        b.append(far("l:1", M.text_id("here")))
        self.refused("V28", b, far("l:2", "txt:missing"))

    def test_drop_nulls(self):
        out, gone = M.drop_nulls({"a": None, "b": {"c": None, "d": [1, None]}})
        self.assertEqual((out, gone), ({"b": {"d": [1, None]}}, ["/a", "/b/c"]))


if __name__ == "__main__":
    unittest.main()
