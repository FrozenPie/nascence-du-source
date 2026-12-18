"""Shared helpers for the N1 tests. Every volume lives in a temp directory, never under data/."""
import base64
import os
import struct
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from scripts.dux1n import model as M                      # noqa: E402
from scripts.dux1n.writer import Writer                    # noqa: E402

T0 = 1797000000.0


def tmpdir():
    return tempfile.TemporaryDirectory(prefix="dux1n_", ignore_cleanup_errors=True)


def env(by="du", vis="du", at=T0, **kw):
    who = {"du": "du", "world": "world_engine", "script": "test_script", "agent": "gemma3:12b@judge1",
           "instrument": "sensor", "founder": "travis"}[by]
    e = {"by": by, "who": who, "via": "test/1", "visibility": vis, "at": at}
    if by not in ("du", "founder"):
        e["src"] = "test:row"
    e.update(kw)
    return e


def registry():
    return M.TypeRegistry([
        M.link_type_block("SUPPORTS", verdicts=["strongly"], marks=["flagged", "kept"], tier_ceiling="influences",
                          weights={"space:co_recall": {"decay": "exp", "half_life_s": 100.0, "floor": 0.1},
                                   "space:lin": {"decay": "linear", "rate_per_s": 0.01, "floor": 0.2}}),
        M.link_type_block("TRIAD", roles=[{"role": "a", "min": 1, "max": 1, "ordered": False},
                                          {"role": "b", "min": 1, "max": 5, "ordered": True},
                                          {"role": "c", "min": 0, "max": 1, "ordered": False}]),
        M.link_type_block("SECRET", lab_only=True),
        M.link_type_block("MAYBE", state="candidate"),
    ])


def vec_b64(vals):
    return base64.b64encode(struct.pack("<%df" % len(vals), *vals)).decode("ascii")


def block(id, text="x", t="NOTE/1", **e):
    r = {"k": "block", "id": id, "t": t, "rev": 1, "body": {"text": text}}
    r.update(env())
    r.update(e)
    return r


def fill_basic(w):
    """A small mixed volume: Du's notes and links, lab readings, world objects, a script candidate, a bracket."""
    w.append(block("note:a", "alpha", **env()))
    w.append(block("note:b", "beta", **env()))
    w.append(block("note:c", "gamma", **env()))
    w.append(block("obj:w", "world truth", t="OBJECT/1", **env("world", "lab")))
    w.append(block("cand:s", "script guess", **env("script", "lab", status="candidate")))
    w.append(M.link("link:ab", "SUPPORTS/1", [{"id": "note:a", "role": "from"}, {"id": "note:b", "role": "to"}],
                    **env(conf=0.6)))
    w.append(M.link("link:bc", "SUPPORTS/1", [{"id": "note:b", "role": "from"}, {"id": "note:c", "role": "to", "pin": 1}],
                    lag_s=2.5, **env()))
    w.append(M.link("link:aw", "SUPPORTS/1", [{"id": "note:a", "role": "from"}, {"id": "obj:w", "role": "to"}],
                    **env("script", "lab")))
    w.append(M.link("link:as", "SUPPORTS/1", [{"id": "cand:s", "role": "from"}, {"id": "note:a", "role": "to"}],
                    **env("script", "lab", status="candidate")))
    w.append(M.reading("rd:du1", "link:ab", "du", "own_look/1", verdict="for", **env()))
    w.append(M.reading("rd:m1", "link:ab", "model:gemma3:12b@judge1", "pair_read/2", verdict="partly", num=0.41,
                       space="space:text_embed_v2", numkind="similarity", n=1, taken=T0 + 1, **env("agent", "lab", conf=0.6)))
    w.append(M.reading("rd:p1", "link:ab", "person:travis", "pair_read/2", verdict="against", **env("founder", "lab")))
    w.append({"k": "bracket", "id": "br:e1", "t": "EPISODE/1", "rev": 1, "body": {"open": T0}, **env()})
    w.append(M.member_link("note:a", "br:e1", ord=1, **env()))
    w.append(M.member_link("note:b", "br:e1", ord=0, **env()))
    w.append(M.member_link("obj:w", "br:e1", ord=2, **env("script", "lab")))


def new_writer(d, name="memory", **kw):
    kw.setdefault("registry", registry())
    return Writer(os.path.join(d, name + ".dux1n"), create=True, **kw)
