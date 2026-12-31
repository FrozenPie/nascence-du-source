"""DuX1 Phase 0b: the F-2017 ribbon recomputed from the saved audio and persisted as the geom example
(founder ruling D-1228 A, J-5405). Lab only; no model call; nothing under data/ is written.

F-2017 (2026-09-27) laid the measured per-second contour of data/music/Heavyweight.mp3 against the per-section
summary Du is handed, on three axes, and reported the ribbon's width and twist. Its script and numbers lived in a
scratchpad that is gone. This script rebuilds the ribbon:

  measured   per second, from `core.audio_features.extract()` run on the mp3 now (the first three columns of each
             section's `string6`: RMS energy, spectral centroid, onset density over the section's own mean+std
             threshold). `--cache` reads the same columns from data/music/Heavyweight.features.json instead.
  summary    the section's own energy, brightness_hz and onset_density, repeated for each of its seconds.
  normalised by describe_section()'s scales, clipped to 0..1: energy / the loudest section's energy (its "loud"
             and "quiet" lines are 0.66 and 0.33 of that), brightness_hz / 4000 (its top line), onset / 8 (its top
             line). The original script's exact normalisation is not on record; this is the reading that comes
             closest to the F-2017 figures, and the difference is printed, not hidden.
  the last second is a partial bin (the tail of the final frame window) and F-2017 reported 520 s: it is left out.

  python scripts/dux1/ribbon_f2017.py [--cache] [--out FOLDER] [--export FILE]

Writes one RIBBON/1 geom record to FOLDER/volumes (default docs/lab/dux1_ribbon_data) as run `ribbon-f2017-1`, and the
record plus the comparison with F-2017 to FILE (default FOLDER/ribbon_heavyweight.json).
"""
import argparse
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import convert as C                  # noqa: E402
import journal as J                  # noqa: E402
import phase0b_batch1 as B1          # noqa: E402

AUDIO = "data/music/Heavyweight.mp3"
CACHE = "data/music/Heavyweight.features.json"
OUT = os.path.join(C.REPO, "docs", "lab", "dux1_ribbon_data")
RUN = "ribbon-f2017-1"
VOLUME = "results"
NAME = "f2017_heavyweight"
AXES = ("energy", "brightness", "onset")
BRIGHT_TOP, ONSET_TOP = 4000.0, 8.0          # describe_section(): "brilliant" from 4000 Hz, "dense" from 8 per second
# what F-2017 reported (docs/findings.jsonl, F-2017)
F2017 = {"seconds": 520, "width_mean": 0.294, "width_p90": 0.569, "twist_mean_deg": 62.7,
         "section_width_min": 0.113, "section_width_min_at": 8, "section_width_max": 0.632,
         "section_width_max_at": 20, "last_three_sections": [0.51, 0.44, 0.63], "audio_md5": "f919173de4724e4680466d2215407d3b"}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def features_from_audio(repo=C.REPO):
    """extract() on the saved mp3 (ffmpeg decode, numpy only). Imports the audio module of `repo`, read-only."""
    if repo not in sys.path:
        sys.path.insert(0, repo)
    import core
    if not os.path.abspath(core.__file__).startswith(os.path.abspath(repo)):
        raise RuntimeError("core was imported from %s, not from %s" % (core.__file__, repo))
    from core import audio_features
    return audio_features.extract(os.path.join(repo, AUDIO))


def features_from_cache(repo=C.REPO):
    with open(os.path.join(repo, CACHE), encoding="utf-8") as f:
        return json.load(f)


def _unit(x):
    return min(1.0, max(0.0, x))


def channels(feats, drop_last_partial=True):
    """-> (measured rows, summary rows, section index per row). Rows are [second, energy, brightness, onset]."""
    secs = feats["sections"]
    emax = max(s["energy"] for s in secs) or 1e-9
    measured, summary, sec_of = [], [], []
    t = 0
    for k, s in enumerate(secs):
        own = [_unit(s["energy"] / emax), _unit(s["brightness_hz"] / BRIGHT_TOP), _unit(s["onset_density"] / ONSET_TOP)]
        for e, b, o in (row[:3] for row in s["string6"]):
            measured.append([t, _unit(e / emax), _unit(b / BRIGHT_TOP), _unit(o / ONSET_TOP)])
            summary.append([t] + own)
            sec_of.append(k)
            t += 1
    if drop_last_partial and measured:
        measured, summary, sec_of = measured[:-1], summary[:-1], sec_of[:-1]
    return measured, summary, sec_of


def ribbon(feats, source, audio_md5):
    """The RIBBON/1 record for the piece, with the per-section mean width added to its body."""
    measured, summary, sec_of = channels(feats)
    rec = B1.ribbon_record(NAME, AXES, measured, summary, {
        "store": AUDIO, "audio_md5": audio_md5, "measured_from": source, "summary_from": "the section rows of extract()",
        "normalised": "energy / loudest section energy; brightness_hz / %d; onset per second / %d; each clipped to 0..1 "
                      "(describe_section()'s scales)" % (BRIGHT_TOP, ONSET_TOP),
        "dropped": "the last second, a partial bin", "finding": "F-2017", "ruling": "D-1228"})
    width = rec["body"]["width"]
    per = []
    for k, s in enumerate(feats["sections"]):
        w = [x for x, j in zip(width, sec_of) if j == k]
        per.append({"section": k, "start_s": s["start_s"], "seconds": len(w),
                    "width_mean": (sum(w) / len(w)) if w else None})
    rec["body"]["sections"] = per
    return rec


def compare(rec):
    """The rebuilt figures beside the ones F-2017 reported."""
    st, per = rec["body"]["stats"], [p for p in rec["body"]["sections"] if p["width_mean"] is not None]
    lo, hi = min(per, key=lambda p: p["width_mean"]), max(per, key=lambda p: p["width_mean"])
    got = {"seconds": st["steps"], "width_mean": round(st["width_mean"], 3), "width_p90": round(st["width_p90"], 3),
           "twist_mean_deg": None if st["twist_mean_deg"] is None else round(st["twist_mean_deg"], 1),
           "section_width_min": round(lo["width_mean"], 3),
           "section_width_min_at": lo["section"], "section_width_max": round(hi["width_mean"], 3),
           "section_width_max_at": hi["section"],
           "last_three_sections": [round(p["width_mean"], 2) for p in rec["body"]["sections"][-3:]],
           "audio_md5": rec["src"]["audio_md5"]}
    diff = {k: (round(got[k] - F2017[k], 3) if isinstance(got[k], float) else got[k] == F2017[k]) for k in F2017
            if not isinstance(got[k], list)}             # a number: recomputed minus F-2017; anything else: equal or not
    diff["last_three_sections"] = got["last_three_sections"] == F2017["last_three_sections"]
    return {"f2017": F2017, "recomputed": got, "difference": diff}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", action="store_true", help="read the per-second columns from the features cache")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--export", default=None)
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    if os.path.abspath(os.path.join(C.REPO, "data")) in out:
        raise SystemExit("refusing to write under data/")
    audio_md5 = md5(os.path.join(C.REPO, AUDIO))
    cached = features_from_cache()
    if a.cache:
        feats, source = cached, CACHE
    else:
        feats, source = features_from_audio(), "core.audio_features.extract() run on the mp3 by this script"
    same = [s["string6"] for s in feats["sections"]] == [s["string6"] for s in cached["sections"]]
    rec = ribbon(feats, source, audio_md5)
    B1.register()
    folder = os.path.join(out, "volumes")
    os.makedirs(folder, exist_ok=True)
    counts = J.run_conversion(folder, RUN, {VOLUME: [rec]}, {VOLUME: {"store": AUDIO, "md5": audio_md5}}, [VOLUME])
    import validate as V
    rep = V.validate_dir(folder)
    result = {"written": counts, "validator_ok": rep.ok, "errors": rep.rules(), "measured_from": source,
              "fresh_extract_equals_cache": same, "compare": compare(rec),
              "width_and_twist_recomputed_ok": _self_check(rec)}
    with open(a.export or os.path.join(out, "ribbon_heavyweight.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"result": result, "record": rec}, f, ensure_ascii=False, indent=0)
    return result


def _self_check(rec):
    """Width and twist of the stored record, recomputed here from its two channels."""
    b = rec["body"]
    m, s = b["channels"]["measured"], b["channels"]["summary"]
    offs = [[y - x for x, y in zip(p[1:], q[1:])] for p, q in zip(m, s)]
    width = [math.sqrt(sum(x * x for x in o)) for o in offs]
    return all(abs(x - y) < 1e-12 for x, y in zip(width, b["width"])) and len(b["twist_deg"]) == len(width) - 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(main(), indent=1, ensure_ascii=False))
