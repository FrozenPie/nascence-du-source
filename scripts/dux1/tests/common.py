"""Shared helpers for the Phase 0 tests. Tests write only to a temp folder; the lab volumes are read-only here."""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build_phase0 as B     # noqa: E402
import convert as C          # noqa: E402
import journal as J          # noqa: E402

LAB = os.path.join(B.OUT, "volumes")
FIXTURE_WORLD = os.path.join(HERE, "fixtures", "fixture_world.json")
_TMP = []


class T:
    def __init__(self):
        self.results = []

    def ok(self, name, cond, detail=""):
        self.results.append((name, bool(cond), detail))
        print("%s  %s%s" % ("PASS" if cond else "FAIL", name, (" | " + str(detail)) if detail else ""), flush=True)
        return bool(cond)


def tmpdir():
    d = tempfile.mkdtemp(prefix="dux1_phase0_")
    _TMP.append(d)
    return d


def cleanup():
    for d in _TMP:
        shutil.rmtree(d, ignore_errors=True)


def copy_lab(dst):
    for f in os.listdir(LAB):
        if f.endswith((J.EXT, J.OLD_EXT, ".dux1col", ".jducol")) or f == J.MANIFEST:
            shutil.copy2(os.path.join(LAB, f), os.path.join(dst, f))
    return dst


def restore(dst, name):
    shutil.copy2(os.path.join(LAB, name), os.path.join(dst, name))


def fixture_world():
    with open(FIXTURE_WORLD, encoding="utf-8") as f:
        return json.load(f)


def fixture_run(folder, world, run_id, extra=()):
    """Convert a FIXTURE world dict into a one-volume folder. Returns the change counts."""
    recs, _ = C.world_records(world)
    return J.run_conversion(folder, run_id, {"world": recs + list(extra)}, {"fixture": {"store": "FIXTURE"}},
                            ["world"], owner_prefix="to_dux1/")


def line_count(path):
    with open(path, "rb") as f:
        return sum(1 for _ in f)
