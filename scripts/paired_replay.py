"""Paired replay (J-6318): run every item several ways and keep one row per item and arm.

A lab tool, never imported by Du. No model call lives here: the caller's `runner` does the work.

The five general arms, for any test that asks "does this one thing reaching him change what comes out":

  in       the item as it is (the unchanged run)
  in2      the unchanged run a second time: the gap between `in` and `in2` is the noise floor
  out      the thing taken away
  swap     the thing replaced by what another item of the same stratum got
  neutral  a neutral line in its place

A test may add arms of its own by name (`extra_arms`); the runner is handed the arm name and decides what it means.

    def runner(item, arm, given):
        # given = {"mode": arm, "capture": ..., "partner": item or None, "neutral": line}
        # `capture` is what the `in` run of this item returned as "capture"; for arm `swap` it is the PARTNER's.
        return {"score": 1.0, "capture": anything_json}     # `async def` works too; a plain one runs in a thread

    run_paired(items, runner, out_dir, stratum=lambda i: (i["class"], i["band"]), limit_s=75 * 60)

Rows are appended and flushed one at a time to out_dir/rows.jsonl, so a stopped run keeps what it has, and a second
call with the same out_dir goes on where the first stopped. Captures go to out_dir/captures/<id>.json (they may hold
private text, so out_dir belongs under an ignored folder). `restore` is called before every item and arm so that one
case never becomes another case's history. A case whose swap partner is missing or whose runner raised is written
with chance=false and is left out by scripts/test_precheck.py (--chance-field chance).

`noise_files()` writes the `in` and `in2` rows as the two files test_precheck's check 4 wants.
"""
from __future__ import annotations

import asyncio
import inspect
import json
import os
import random
import shutil
import time
from pathlib import Path

GENERAL_ARMS = ("in", "in2", "out", "swap", "neutral")
NEUTRAL_LINE = "Nothing in particular comes to mind."


def swap_partners(items: list[dict], stratum=None, seed: int = 0, id_field: str = "id") -> dict:
    """id -> the id of another item in the same stratum (never itself), or None when the stratum has one item.
    Deterministic for a seed: each stratum is shuffled and every item takes the next one round the ring."""
    groups: dict = {}
    for it in items:
        groups.setdefault(stratum(it) if stratum else None, []).append(it[id_field])
    rng = random.Random(seed)
    out = {}
    for key in sorted(groups, key=repr):
        ids = sorted(groups[key])
        rng.shuffle(ids)
        for n, i in enumerate(ids):
            out[i] = ids[(n + 1) % len(ids)] if len(ids) > 1 else None
    return out


class DirRestore:
    """Per-case state restore for a folder: snapshot() once, then restore() puts back every file that changed and
    removes every file that was added. A file counts as changed when its size or modification time differs.
    `after` callables run only when something was put back (drop in-process caches there)."""

    def __init__(self, root, pristine=None, after=(), ignore=None):
        self.root = Path(root)
        self.ignore = ignore or (lambda rel, size: False)   # ignore(rel_path, size) -> True: not state
        self.pristine = Path(pristine) if pristine else self.root.with_name(self.root.name + ".pristine")
        self.after = list(after)
        self.manifest: dict = {}
        self.failed: list[str] = []

    def _scan(self) -> dict:
        out = {}
        for p in self.root.rglob("*"):
            if p.is_file():
                rel, st = p.relative_to(self.root).as_posix(), p.stat()
                if not self.ignore(rel, st.st_size):
                    out[rel] = (st.st_size, st.st_mtime_ns)
        return out

    def snapshot(self) -> int:
        if self.pristine.exists():
            shutil.rmtree(self.pristine)
        self.manifest = self._scan()
        for rel in self.manifest:
            (self.pristine / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.root / rel, self.pristine / rel)
        return len(self.manifest)

    def restore(self) -> dict:
        now = self._scan()
        changed = [k for k, v in self.manifest.items() if now.get(k) != v]
        added = [k for k in now if k not in self.manifest]
        for k in added:
            try:
                (self.root / k).unlink()
            except OSError as exc:
                self.failed.append(f"remove {k}: {exc}")
        for k in changed:
            try:
                (self.root / k).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(self.pristine / k, self.root / k)
            except OSError as exc:
                self.failed.append(f"put back {k}: {exc}")
        if changed or added:
            self.manifest = {**self.manifest, **{k: v for k, v in self._scan().items() if k in self.manifest}}
            for fn in self.after:
                fn()
        return {"put_back": len(changed), "removed": len(added), "failed": len(self.failed)}

    def __call__(self):
        return self.restore()


def load_rows(path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _append(path: Path, row: dict) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


async def arun_paired(items, runner, out_dir, arms=GENERAL_ARMS, extra_arms=(), stratum=None,
                      neutral: str = NEUTRAL_LINE, restore=None, limit_s: float | None = None, seed: int = 0,
                      id_field: str = "id", clock=time.monotonic) -> dict:
    """Run every arm over every item, arm by arm with `in` first (swap needs the partner's `in` capture).
    Returns {"rows": n written this call, "skipped": n already there, "partial": bool, "left": n not run}."""
    out = Path(out_dir)
    cap_dir = out / "captures"
    cap_dir.mkdir(parents=True, exist_ok=True)
    rows_path = out / "rows.jsonl"
    order = [a for a in ("in",) if a in arms] + [a for a in arms if a != "in"] + list(extra_arms)
    if ("swap" in order or extra_arms) and "in" not in order:
        raise ValueError("arm `in` is needed: swap and the extra arms read its capture")
    partners = swap_partners(items, stratum, seed, id_field)
    by_id = {it[id_field]: it for it in items}
    done = {(r["id"], r["arm"]) for r in load_rows(rows_path)}
    t0, wrote, skipped, left = clock(), 0, 0, 0
    stopped = False

    def capture_of(item_id):
        f = cap_dir / f"{item_id}.json"
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None

    for arm in order:
        for it in items:
            iid = it[id_field]
            if (iid, arm) in done:
                skipped += 1
                continue
            if stopped or (limit_s is not None and clock() - t0 >= limit_s):
                stopped = True
                left += 1
                continue
            partner = partners.get(iid) if arm == "swap" else None
            given = {"mode": arm, "neutral": neutral, "partner": by_id.get(partner),
                     "capture": capture_of(partner if arm == "swap" else iid) if arm != "in" else None}
            row = {"id": iid, "arm": arm, "stratum": repr(stratum(it)) if stratum else None,
                   "partner": partner, "chance": True}
            if arm == "swap" and (partner is None or given["capture"] is None):
                row.update(chance=False, why="no swap partner with a capture")
            else:
                if restore is not None:
                    row["restore"] = restore()
                t = clock()
                try:
                    if inspect.iscoroutinefunction(runner):
                        res = await runner(it, arm, given)
                    else:   # a plain runner works off the event loop, as Du's own blocking recall calls do
                        res = await asyncio.to_thread(runner, it, arm, given)
                    res = dict(res or {})
                    cap = res.pop("capture", None)
                    if arm == "in" and cap is not None:
                        (cap_dir / f"{iid}.json").write_text(json.dumps(cap, ensure_ascii=False), encoding="utf-8")
                    row.update(res)
                except Exception as exc:   # a failed case is a row, not a hole
                    row.update(chance=False, why=f"runner raised {type(exc).__name__}: {exc}")
                row["wall_s"] = round(clock() - t, 3)
            row["ts"] = round(time.time(), 1)
            _append(rows_path, row)
            wrote += 1
    return {"rows": wrote, "skipped": skipped, "partial": stopped, "left": left,
            "wall_s": round(clock() - t0, 1), "rows_path": str(rows_path)}


def run_paired(*args, **kwargs) -> dict:
    return asyncio.run(arun_paired(*args, **kwargs))


def noise_files(out_dir) -> tuple[Path, Path]:
    """Write the `in` rows and the `in2` rows as noise_a.jsonl and noise_b.jsonl (ids both runs have, real chances
    only) for `test_precheck.py --noise-a ... --noise-b ... --id-field id`."""
    out = Path(out_dir)
    rows = [r for r in load_rows(out / "rows.jsonl") if r.get("chance", True)]
    a = {r["id"]: r for r in rows if r["arm"] == "in"}
    b = {r["id"]: r for r in rows if r["arm"] == "in2"}
    both = sorted(set(a) & set(b))
    pa, pb = out / "noise_a.jsonl", out / "noise_b.jsonl"
    pa.write_text("".join(json.dumps(a[i], ensure_ascii=False) + "\n" for i in both), encoding="utf-8")
    pb.write_text("".join(json.dumps(b[i], ensure_ascii=False) + "\n" for i in both), encoding="utf-8")
    return pa, pb


def arm_means(rows: list[dict], score_field: str = "score") -> dict:
    """arm -> {"n": real chances with a score, "mean": mean score}. Counts only; prints no case."""
    out: dict = {}
    for r in rows:
        if not r.get("chance", True) or r.get(score_field) is None:
            continue
        d = out.setdefault(r["arm"], {"n": 0, "sum": 0.0})
        d["n"] += 1
        d["sum"] += float(r[score_field])
    return {a: {"n": d["n"], "mean": round(d["sum"] / d["n"], 4)} for a, d in out.items()}


def paired_gap(rows: list[dict], x: str, y: str, score_field: str = "score") -> dict:
    """Mean of score[x] - score[y] over items that have both, with the discordant counts for a 0/1 score."""
    sx = {r["id"]: float(r[score_field]) for r in rows if r["arm"] == x and r.get("chance", True)
          and r.get(score_field) is not None}
    sy = {r["id"]: float(r[score_field]) for r in rows if r["arm"] == y and r.get("chance", True)
          and r.get(score_field) is not None}
    ids = sorted(set(sx) & set(sy))
    if not ids:
        return {"n": 0, "gap": None, "x_only": 0, "y_only": 0}
    return {"n": len(ids), "gap": round(sum(sx[i] - sy[i] for i in ids) / len(ids), 4),
            "x_only": sum(sx[i] > sy[i] for i in ids), "y_only": sum(sy[i] > sx[i] for i in ids)}
