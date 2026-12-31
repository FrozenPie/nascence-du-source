"""J-6583: second reader's verdicts on the test 2 key (J-6318), and the frozen key they give.

All 120 drafted items were read on 2026-12-27 (Claude). DROPPED names each bad one with its fault; PICKS names the
replacement from the same class (same age band, except read/1-7d, which had none left and is topped up from over30d,
as the drafter's --top-up does). Only ids, times and fault codes are here: the key holds Travis's words and stays under
data/ (ignored by git). KEY_SHA256 pins the frozen file and load_key() refuses a changed one. No model, no store.

  python scripts/lab_J-6318_key.py --out data/lab/J-6318 --name key --top-up --now 1798167280.2495315
  python scripts/lab_J-6583_freeze.py            # writes data/lab/J-6318/key_frozen.jsonl, checks the sha256
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

NOW = 1798167280.2495315
DRAFT_SHA256 = "74437edcae155e927427a6f64ab1242560976768979f20dd1516d98ffa1f7e90"
KEY_SHA256 = "61a6752385a63f72539123fcb62d24208b1d6ef968c344b442233bfd03528f41"
FROZEN = ROOT / "data" / "lab" / "J-6318" / "key_frozen.jsonl"

DROPPED = {
    "did-1-7d-1": "ambiguous:world-took-him-elsewhere",
    "did-1-7d-6": "unanswerable:no-hand-fired",
    "did-8-30d-7": "unanswerable:no-hand-fired",
    "did-over30d-2": "unanswerable:no-hand-fired",
    "did-over30d-3": "unanswerable:no-hand-fired",
    "did-over30d-4": "unanswerable:no-hand-fired",
    "did-over30d-5": "unanswerable:no-hand-fired",
    "did-1-7d-8": "ambiguous:scored-word-not-the-thing",
    "did-8-30d-1": "ambiguous:scored-word-not-the-thing",
    "did-8-30d-2": "ambiguous:scored-word-not-the-thing",
    "did-8-30d-3": "ambiguous:scored-word-not-the-thing",
    "did-8-30d-4": "ambiguous:scored-word-not-the-thing",
    "did-8-30d-6": "ambiguous:scored-word-not-the-thing",
    "did-over30d-8": "ambiguous:scored-word-not-the-thing",
    "did-over30d-6": "leaks:only-default-words",
    "told-1-7d-1": "ambiguous:same-notice-as-kept-item",
    "told-1-7d-8": "ambiguous:same-notice-as-kept-item",
    "told-8-30d-5": "ambiguous:same-notice-as-kept-item",
    "told-8-30d-8": "ambiguous:same-notice-as-kept-item",
    "told-over30d-1": "ambiguous:same-notice-as-kept-item",
    "told-over30d-5": "ambiguous:same-notice-as-kept-item",
    "told-8-30d-4": "ambiguous:misspelled-scored-words",
    "told-8-30d-6": "ambiguous:very-long-turn-arbitrary-words",
    "told-over30d-6": "ambiguous:very-long-turn-arbitrary-words",
    "told-over30d-7": "ambiguous:very-long-turn-arbitrary-words",
    "read-1-7d-1": "leaks:subject-gives-title-words",
    "read-over30d-2": "leaks:subject-gives-title-words",
    "read-over30d-11": "leaks:subject-gives-title-words",
    "read-1-7d-2": "ambiguous:scored-words-are-edition-only",
    "read-1-7d-8": "ambiguous:several-books-fit",
    "read-over30d-3": "ambiguous:several-books-fit",
    "read-over30d-12": "ambiguous:several-books-fit",
    "world-1-7d-6": "leaks:cue-gives-answer",
    "world-8-30d-3": "leaks:cue-gives-answer",
    "world-1-7d-9": "leaks:cue-gives-answer",
    "world-8-30d-5": "ambiguous:same-opening-different-answers",
    "world-8-30d-9": "ambiguous:same-opening-different-answers",
    "world-1-7d-10": "ambiguous:same-opening-different-answers",
    "world-8-30d-11": "ambiguous:same-opening-different-answers",
    "world-8-30d-12": "ambiguous:same-opening-different-answers",
    "held-8-30d-3": "ambiguous:same-opening-different-answers",
}

# (class, age band, event time) of each replacement
PICKS = [
    ("did", "1-7d", 1797713862.8),
    ("did", "1-7d", 1797792142.2),
    ("did", "1-7d", 1797669030.9),
    ("did", "8-30d", 1795975687.8),
    ("did", "8-30d", 1797013032.5),
    ("did", "8-30d", 1796648471.6),
    ("did", "8-30d", 1795672616.4),
    ("did", "8-30d", 1795671507.6),
    ("did", "8-30d", 1795716156.0),
    ("did", "over30d", 1793758350.5),
    ("did", "over30d", 1794492924.5),
    ("did", "over30d", 1789213690.5),
    ("did", "over30d", 1792259978.6),
    ("did", "over30d", 1790060313.4),
    ("did", "over30d", 1791510748.9),
    ("told", "1-7d", 1798018593.172699),
    ("told", "1-7d", 1798019455.9195085),
    ("told", "8-30d", 1797011811.079798),
    ("told", "8-30d", 1795858136.6468751),
    ("told", "8-30d", 1796930239.330931),
    ("told", "8-30d", 1797016595.4085097),
    ("told", "over30d", 1792307228.6074083),
    ("told", "over30d", 1793488868.690321),
    ("told", "over30d", 1790584433.2584662),
    ("told", "over30d", 1794784597.2257366),
    ("read", "over30d", 1788110038.3898828),
    ("read", "over30d", 1790271180.178198),
    ("read", "over30d", 1786236265.5401058),
    ("read", "over30d", 1790445375.9862194),
    ("read", "over30d", 1789142152.7646658),
    ("read", "over30d", 1786782394.331129),
    ("read", "over30d", 1787318941.0783167),
    ("world", "1-7d", 1798049839.0),
    ("world", "1-7d", 1798053819.0),
    ("world", "1-7d", 1797713741.0),
    ("world", "8-30d", 1797132865.0),
    ("world", "8-30d", 1797137117.0),
    ("world", "8-30d", 1796924298.0),
    ("world", "8-30d", 1796075459.0),
    ("world", "8-30d", 1797012862.0),
    ("held", "8-30d", 1796680247.5125854),
]


def load_key(path: Path = FROZEN) -> list[dict]:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != KEY_SHA256:
        sys.exit("test 2 key does not match the frozen sha256: refusing to run")
    return [json.loads(line) for line in raw.decode("utf-8").splitlines() if line]


def build(data: Path, draft: Path) -> bytes:
    import autobio_recall_probe as ab
    kk = importlib.import_module("lab_J-6318_key")
    raw = draft.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DRAFT_SHA256:
        sys.exit("draft key is not the one that was read: refusing")
    items = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line]
    pools = {c: f(data, NOW - 400 * 86400, NOW - 86400) for c, f in kk.CLASSES.items()}
    df = collections.Counter()
    for evs in pools.values():
        for e in evs:
            df.update(ab.stems(" ".join(str(e.get(k, "")) for k in ("thought", "text", "title"))))
    by = {i["id"]: i for i in items}
    if not set(DROPPED) <= set(by):
        sys.exit("a dropped id is not in the draft")
    kept = [i for i in items if i["id"] not in DROPPED]
    seen = collections.Counter()
    for cls, band, ts in PICKS:
        found = [q for q in (kk.question(cls, e, df) for e in pools[cls] if e["ts"] == ts) if q]
        if not found:
            sys.exit(f"replacement event gone: {cls} {ts}")
        e = found[0]
        seen[(cls, band)] += 1
        kept.append({"id": f"{cls}-{band}-r{seen[(cls, band)]}", "class": cls, "band": band, "ts": e["ts"],
                     "date": str(ab.to_date(e["ts"])), "question": e["question"], "details": e["details"],
                     "gold_record": e.get("text") or e.get("thought") or f"{e.get('title')} ({e.get('subject')})",
                     "source": e["source"], "locator": e["locator"], "second_reader": ""})
    order = list(kk.CLASSES)
    kept.sort(key=lambda i: order.index(i["class"]))
    for i in kept:
        i["second_reader"] = "ok"
    n = collections.Counter(i["class"] for i in kept)
    if set(n.values()) != {24} or len({i["question"] for i in kept}) != 120:
        sys.exit(f"not 24 distinct per class: {dict(n)}")
    return "".join(json.dumps(i, ensure_ascii=False) + "\n" for i in kept).encode("utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(ROOT / "data"))
    ap.add_argument("--key-dir", default=str(FROZEN.parent))
    a = ap.parse_args()
    key_dir = Path(a.key_dir)
    body = build(Path(a.data_dir), key_dir / "key.jsonl")
    sha = hashlib.sha256(body).hexdigest()
    if KEY_SHA256.startswith("@"):
        print("unpinned sha256:", sha)
    elif sha != KEY_SHA256:
        sys.exit(f"rebuilt key has sha256 {sha}, pinned {KEY_SHA256}: a source log changed; nothing written")
    (key_dir / FROZEN.name).write_bytes(body)
    print(f"wrote {key_dir / FROZEN.name}: 120 items, {len(DROPPED)} replaced, sha256 {sha}")


if __name__ == "__main__":
    main()
