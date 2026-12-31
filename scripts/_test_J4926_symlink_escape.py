"""J-4926 / code hand: the path gate against symlink and junction escape (D-1001, D-1002).
Builds a temp workshop plus an 'outside' folder, plants links that point out of data/Workshop/<project>/ (a directory
junction via mklink /J, a directory symlink and a file symlink where the OS allows), and checks that resolve() and
write_file() refuse them and nothing lands outside. Nothing touches the real data/ (hash of Workshop listing checked).
Run: python scripts/_test_J4926_symlink_escape.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("NASCENCE_CODE_HAND", "shadow")
import core  # noqa: E402,F401
assert Path(core.__file__).resolve().is_relative_to(ROOT), core.__file__
from core import code_hand as ch  # noqa: E402

REAL_WK = ROOT / "data" / "Workshop"
before = sorted(str(p) for p in REAL_WK.rglob("*")) if REAL_WK.exists() else None
fails = []


def check(name, ok, extra=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + extra if extra else ""))
    if not ok:
        fails.append(name)


def link_dir(link: Path, target: Path) -> str:
    """Return the kind of link made ('junction'/'symlink') or '' if the OS refused."""
    if os.name == "nt":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True)
        if r.returncode == 0 and link.exists():
            return "junction"
    try:
        os.symlink(target, link, target_is_directory=True)
        return "symlink"
    except (OSError, NotImplementedError):
        return ""


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    wk = td / "Workshop"
    outside = td / "outside"
    wk.mkdir()
    outside.mkdir()
    (outside / "secret.txt").write_text("secret", encoding="utf-8")

    # baseline: normal write works
    r = ch.write_file("proj", "ok.py", "print(1)\n", wk)
    check("baseline write ok", r.get("outcome") == "written", str(r))

    # 1. project dir is itself a link out of the workshop
    kind = link_dir(wk / "evil", outside)
    check("made dir link for project escape", bool(kind), kind or "no link permitted")
    if kind:
        check("resolve refuses project junction/symlink out", ch.resolve("evil", "a.py", wk) is None)
        r = ch.write_file("evil", "a.py", "print(2)\n", wk)
        check("write_file refuses project link out", r.get("outcome") == "refused_path", str(r))
        check("nothing landed outside (project link)", not (outside / "a.py").exists() and sorted(p.name for p in outside.iterdir()) == ["secret.txt"])

    # 2. a subfolder inside the project is a link out (file name cannot contain a separator, so only the project
    #    folder or the file itself can be a link)
    kind2 = link_dir(wk / "proj" / "sub.py", outside)
    if kind2:
        check("resolve refuses file-name that is a dir link out", ch.resolve("proj", "sub.py", wk) is None)
        r = ch.write_file("proj", "sub.py", "print(3)\n", wk)
        check("write_file refuses dir-link as file", r.get("outcome") == "refused_path", str(r))

    # 3. file symlink pointing outside
    tgt = outside / "target.py"
    tgt.write_text("original", encoding="utf-8")
    try:
        os.symlink(tgt, wk / "proj" / "fl.py")
        filelink = True
    except (OSError, NotImplementedError) as e:
        filelink = False
        print("SKIP file symlink (not permitted without privilege):", type(e).__name__)
    if filelink:
        check("resolve refuses file symlink out", ch.resolve("proj", "fl.py", wk) is None)
        r = ch.write_file("proj", "fl.py", "print(4)\n", wk)
        check("write_file refuses file symlink out", r.get("outcome") == "refused_path", str(r))
        check("outside target untouched", tgt.read_text(encoding="utf-8") == "original")
        # planted <name>.tmp link: the temp write must not follow it out
        os.symlink(tgt, wk / "proj" / "tmpl.py.tmp")
        r = ch.write_file("proj", "tmpl.py", "print(5)\n", wk)
        check("planted .tmp symlink does not write outside", tgt.read_text(encoding="utf-8") == "original", str(r))

    # 4. project that is a link to ANOTHER project inside the workshop (stays inside root)
    (wk / "other").mkdir()
    k4 = link_dir(wk / "alias", wk / "other")
    if k4:
        r = ch.write_file("alias", "b.py", "print(6)\n", wk)
        print("INFO alias->other project write outcome:", r.get("outcome"), "(lands in other/:", (wk / "other" / "b.py").exists(), ")")

    # 5. D-1002 documented behaviour: reading its own data/ is refused by the scan
    check("scan refuses 'data/tides.json' string (D-1002)", ch.scan_source("x.py", "open('data/tides.json')") == "path_outside_folder")

after = sorted(str(p) for p in REAL_WK.rglob("*")) if REAL_WK.exists() else None
check("real data/Workshop unchanged", before == after)
print("FAILED:" if fails else "ALL PASS", fails or "")
sys.exit(1 if fails else 0)
