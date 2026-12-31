"""
Regression: core/commitment_trials.py's state file and event log sit behind the D-0179 write fence (J-5716 / F-6650).

All writes go to a temp dir; the real data/ files are hashed before and after.

  python scripts/_test_commitment_trials_fence.py        # exit 0 = ALL OK
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import core                                    # noqa: E402  (BEFORE anything that could hijack sys.path -- F-2423)
from core import profile as P                  # noqa: E402
from core import commitment_trials as CT       # noqa: E402

FAILS = 0


def check(cond, label):
    global FAILS
    print(("  ok   " if cond else "  FAIL ") + label)
    if not cond:
        FAILS += 1


def snap(p: Path):
    return None if not p.exists() else (p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest())


NAMES = ("commitment_trials_active.json", "commitment_trials.jsonl")
REAL = [r / n for r in (Path(r"C:\Nascence\data"), ROOT / "data") for n in NAMES]
before = {p: snap(p) for p in REAL}


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True).stdout.decode("utf-8")


# Control = the real pre-fix module: parent of the commit that introduced guard_path, or HEAD while uncommitted.
intro = git("log", "--format=%H", "-S", "guard_path", "--", "core/commitment_trials.py").split()
old_src = git("show", (intro[-1] + "~1" if intro else "HEAD") + ":core/commitment_trials.py")
REF = {"__name__": "ct_control", "__file__": str(ROOT / "core" / "commitment_trials.py")}
exec(compile(old_src, "ct_control", "exec"), REF)
check("guard_path" not in old_src, "control source is the pre-fix module")
NEW = CT.__dict__

TMP = Path(tempfile.mkdtemp(prefix="J-5716_ct_fence_"))
orig = (P._DATA, P._CANONICAL_DATA, P.LIVE, CT._DATA, CT._ACTIVE, CT._LOG, time.time)


def aim(ns, d: Path):
    ns["_DATA"], ns["_ACTIVE"], ns["_LOG"] = d, d / NAMES[0], d / NAMES[1]


def run(ns, d: Path):
    """The three public writers, as cat.react and the monologue call them. Fixed clock."""
    aim(ns, d)
    time.time = lambda: 1783400000.5
    try:
        ns["register_acceptance"]("R1", "Her name is X.", {"name": ""})
        line = ns["seed_line"]()
        ns["record_prediction"]("caf\u00e9: nothing, I think")
        return line
    finally:
        time.time = orig[6]


def files(d: Path):
    return {str(x.relative_to(d)): x.read_bytes() for x in d.rglob("*") if x.is_file()} if d.exists() else {}


try:
    fake = TMP / "root" / "data"
    P._DATA, P._CANONICAL_DATA, P.LIVE = fake, fake, False

    print("[1] non-live")
    run(REF, fake)
    check(set(files(fake)) == set(NAMES), "CONTROL: pre-fix writes both files in a non-live process")
    shutil.rmtree(fake)
    got = run(NEW, fake)
    check(got is None and not fake.exists(), "fenced: nothing raises, no file and no mkdir")
    fake.mkdir(parents=True)
    (fake / NAMES[0]).write_text('{"R1": {"status": "held", "prediction": null, "prediction_asked_ts": 0}}', encoding="utf-8")
    seeded = files(fake)
    got = run(NEW, fake)
    check(got is not None and got[1] == "prediction", "fenced: seed_line still returns its line from existing state")
    check(files(fake) == seeded, "fenced: existing state byte-identical, no log or tmp appears")

    print("[2] live")
    P.LIVE = True
    a, b = fake / "ref", fake / "new"
    ra, rb = run(REF, a), run(NEW, b)
    check(ra == rb and ra is not None, "live return values identical")
    check(files(a) == files(b) and set(files(b)) == set(NAMES), "live bytes identical to pre-fix")

    print("[3] redirects (non-live)")
    P.LIVE = False
    for d, label in ((fake / "_lab" / "20261208_000000", "data/_lab/<stamp>/"), (TMP / "elsewhere", "outside data/")):
        run(NEW, d)
        check(set(files(d)) == set(NAMES), f"{label} still writes both files")
    # lab_env also=[(commitment_trials, ["_ACTIVE", "_LOG"])] moves only these two; _DATA must not be touched.
    stay, moved = fake / "stay", TMP / "moved"
    CT._DATA, CT._ACTIVE, CT._LOG = stay, moved / NAMES[0], moved / NAMES[1]
    CT.register_acceptance("R2", "s")
    check(set(files(moved)) == set(NAMES) and not stay.exists(), "redirecting _ACTIVE/_LOG alone is enough")

    print("[4] named profile rebase")
    src = (ROOT / "core" / "profile.py").read_text(encoding="utf-8")
    check('"core.commitment_trials",' in src, "core.commitment_trials is in activate_profile's rebase list")
finally:
    P._DATA, P._CANONICAL_DATA, P.LIVE, CT._DATA, CT._ACTIVE, CT._LOG, time.time = orig
    shutil.rmtree(TMP, ignore_errors=True)

check({p: snap(p) for p in REAL} == before, "real commitment_trials files unchanged")
print("\nALL OK" if FAILS == 0 else f"\n{FAILS} FAILED")
sys.exit(0 if FAILS == 0 else 1)
