"""Drop rows from a jsonl log by a field prefix, atomically, keeping a backup.   (J-4957, 2026-11-23)

    python scripts/jsonl_drop_rows.py data/logs/done_when_second_call_shadow.jsonl --field cycle_id --prefix race [--apply]

Dry run by default: prints how many rows match and their line numbers. --apply copies the file to <name>.bak_<stamp>
(next to it), writes the kept rows to a temp file and os.replace()s it in. Refuses if a run_nascence.py process is alive
(Du appends to these logs). Rows that are not valid JSON are KEPT untouched."""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("path"); ap.add_argument("--field", required=True); ap.add_argument("--prefix", required=True)
ap.add_argument("--apply", action="store_true"); ap.add_argument("--allow-du-running", action="store_true")
a = ap.parse_args()
p = Path(a.path)
if a.apply and not a.allow_du_running:
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'python' -and $_.CommandLine -match 'run_nascence' } | Measure-Object | % Count"],
        capture_output=True, text=True).stdout.strip()
    if out not in ("", "0"):
        sys.exit("refused: run_nascence.py appears to be running; stop Du first")
keep, drop = [], []
with open(p, encoding="utf-8") as f:
    for i, line in enumerate(f, 1):
        try:
            hit = str(json.loads(line).get(a.field, "")).startswith(a.prefix)
        except Exception:
            hit = False
        (drop if hit else keep).append((i, line))
print(f"{p}: {len(keep) + len(drop)} rows, {len(drop)} match {a.field}^={a.prefix!r} at lines {[i for i, _ in drop]}")
if a.apply and drop:
    bak = p.with_name(p.name + ".bak_" + time.strftime("%Y%m%d_%H%M%S"))
    shutil.copy2(p, bak)
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.writelines(l for _, l in keep)
    os.replace(tmp, p)
    print(f"applied: kept {len(keep)}, backup {bak.name}")
