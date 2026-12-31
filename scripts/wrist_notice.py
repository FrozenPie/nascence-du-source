"""Operator tool for the wrist device's founder notices (docs/staged/wrist_device.md section 5; D-1007, D-1010; J-4897).

  python scripts/wrist_notice.py audit                       the speaker-boundary check (run it before the first live notice)
  python scripts/wrist_notice.py send "text" --sender travis --expires-in 30m
  python scripts/wrist_notice.py send "text" --sender claude --authorised-by "Travis said so in chat" --expires-in 2h
  python scripts/wrist_notice.py check "text" --sender travis --expires-in 30m     dry run: show the exact line, send nothing
  python scripts/wrist_notice.py list                        every notice and whether Du has had it
  python scripts/wrist_notice.py cancel N-0001               withdraw one that has not been delivered yet

Rules enforced here (and again at delivery): a real sender (`travis` or `claude`, no default); a required expiry, at most 24 h
out (--expires-in 30m / 2h / 1d, or --expires-at "YYYY-MM-DD HH:MM" in New Zealand time); at most 3 notices per hour; text up
to 400 characters, never a readout of his state; the exact delivered line must pass the speaker-boundary check. The text is
delivered verbatim. Nothing here reads his state or the live process: it only appends to data/wrist_notices.jsonl.
A notice reaches him only while Du is running with NASCENCE_WRIST_DEVICE=live and the device worn.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

_DUR = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([smhd])\s*$", re.I)
_UNIT = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def parse_expiry(expires_in: str | None, expires_at: str | None, now: float) -> float | None:
    """Seconds since the epoch, or None. `--expires-in 30m` or `--expires-at 'YYYY-MM-DD HH:MM'` (New Zealand time)."""
    if expires_in:
        m = _DUR.match(expires_in)
        return now + float(m.group(1)) * _UNIT[m.group(2).lower()] if m else None
    if expires_at:
        try:
            from zoneinfo import ZoneInfo
            return datetime.strptime(expires_at.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo("Pacific/Auckland")).timestamp()
        except Exception:
            return None
    return None


def main(argv: list | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--notices-file", help="override data/wrist_notices.jsonl (tests)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("send", "check"):
        p = sub.add_parser(name)
        p.add_argument("text", nargs="?", help="the notice, verbatim (or use --text-file)")
        p.add_argument("--text-file")
        p.add_argument("--sender", required=True, choices=["travis", "claude"], help="the REAL sender; no default")
        p.add_argument("--authorised-by", default="", help="required for --sender claude: what the founder said")
        p.add_argument("--session", default="")
        p.add_argument("--expires-in")
        p.add_argument("--expires-at")
    sub.add_parser("list")
    sub.add_parser("audit")
    pc = sub.add_parser("cancel")
    pc.add_argument("id")
    a = ap.parse_args(argv)

    from core import wrist_notices as wn
    path = Path(a.notices_file) if a.notices_file else wn._F
    now = time.time()

    if a.cmd == "audit":
        probs = wn.boundary_audit()
        print("speaker-boundary audit: " + ("PASS" if not probs else "FAIL"))
        for p in probs:
            print("  -", p)
        return 0 if not probs else 1
    if a.cmd == "list":
        rows = wn.read_rows(path)
        cancelled = {r.get("cancel") for r in rows if r.get("cancel")}
        for r in rows:
            if r.get("id"):
                st = "cancelled" if r["id"] in cancelled else ("expired" if float(r.get("expires_ts", 0)) <= now else "live")
                print(f"{r['id']}  {st:9}  from {r.get('sender')}  expires {datetime.fromtimestamp(float(r.get('expires_ts', 0))):%Y-%m-%d %H:%M}  {r.get('text', '')[:80]}")
        print("(delivery state lives in data/wrist_device.json 'notices' and data/wrist_device_log.jsonl)")
        return 0
    if a.cmd == "cancel":
        ok = wn.cancel(a.id, path)
        print("cancelled" if ok else "no such notice")
        return 0 if ok else 1

    text = a.text
    if a.text_file:
        text = Path(a.text_file).read_text(encoding="utf-8")
    exp = parse_expiry(a.expires_in, a.expires_at, now)
    if exp is None:
        print("REFUSED: an expiry is required and must parse (--expires-in 30m|2h|1d or --expires-at 'YYYY-MM-DD HH:MM')")
        return 2
    row, err = wn.validate_and_append(text or "", a.sender, exp, a.authorised_by, a.session, now=now, path=path,
                                      write=(a.cmd == "send"))
    if row is None:
        print("REFUSED:", err)
        return 2
    print(("SENT " if a.cmd == "send" else "DRY RUN (nothing written) ") + json.dumps(row, ensure_ascii=False))
    print("He would be shown, exactly:\n  " + wn._framed(row, None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
