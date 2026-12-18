"""The text view both ways (spec 4.4): native -> text lines, and text lines -> a native volume."""
import json
import os

from compression import zstd

from .lab import LabView
from .writer import Writer


def export_text(path, registry=None):
    """The whole volume (sealed units, then the tail) as text: one JCS line per record, each ending in \n."""
    lab = LabView(path, registry=registry)
    try:
        return b"".join(l + b"\n" for l in lab.lines())
    finally:
        lab.close()


def read_cold(path, segno):
    """The cold text export of one sealed segment; needs nothing but zstd to read."""
    with open(os.path.join(path, "cold", "%08d.jsonl.zst" % segno), "rb") as f:
        return zstd.decompress(f.read())


def import_text(text, path, name=None, registry=None, seal_at=(), **writer_kw):
    """Build a native volume from text lines. Each line must already carry the seq it will get (dense from 1);
    `seal_at` lists seqs after which a segment is sealed. Returns the last seq."""
    writer_kw.setdefault("leak_test", False)
    w = Writer(path, name=name, create=True, registry=registry, **writer_kw)
    try:
        for line in text.split(b"\n"):
            if not line:
                continue
            rec = json.loads(line)
            seq = rec.pop("seq")
            got = w.append(rec)
            if got != seq:
                raise ValueError("text line carries seq %d but the volume is at %d" % (seq, got))
            if seq in seal_at:
                w.seal()
        return w.last_seq
    finally:
        w.close(seal=False)
