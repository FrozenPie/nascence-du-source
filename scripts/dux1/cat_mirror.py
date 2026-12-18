"""Build the cat's DuX1 volumes from the live data, read-only (J-5837, founder: "Cat copy plus safe writer").

  python scripts/dux1/cat_mirror.py            build or update the mirror, then back it up

Live files are only read (cat_sources: the database is opened mode=ro). The mirror is docs/lab/dux1_cat_mirror
(gitignored: it holds Du's text). Nothing in Du reads or writes it. A second run appends what changed; nothing is
deleted. No model calls. Ask it questions with cat_query.py.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cat_sources as CS      # noqa: E402
import cat_volumes as CV      # noqa: E402
import journal as J           # noqa: E402

MIRROR = os.path.join(CV.REPO, "docs", "lab", "dux1_cat_mirror")
BACKUPS = MIRROR + "_backup"


def main(out=MIRROR, backups=BACKUPS, src=None):
    for p in (out, backups):
        if os.path.abspath(p).lower().startswith(os.path.abspath(CS.LIVE).lower() + os.sep):
            raise ValueError("the mirror is kept outside Du's data folder")
    if src is None:
        src = CS.extract()
        src.update(CS.extract_tom())
    with J.folder_lock(out):
        info = CV.main(out=out, src=src, allow_damaged=True)
        info["backup"] = os.path.join(backups, time.strftime("%Y%m%d-%H%M%S"))
        J.backup(out, info["backup"])
    return info


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = main()
    print(json.dumps({k: r[k] for k in ("records", "changes", "generation", "validator_ok", "errors", "backup",
                                        "source_rows") if k in r}, indent=1, ensure_ascii=False, default=str))
    sys.exit(0 if r["validator_ok"] else 1)
