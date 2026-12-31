"""J-6191 golden test: moving the idle wrapper and seed wording into core/prompt_lines.py changed no byte.

  1. Every Table line equals a string expression of the pre-move source (BASE), slots in the same places.
  2. The literal fragments nodes/idle_thought/first_person.py reads from core/ and nodes/ are the same set in both trees.
  4. With the calls replaced by their words, the three edited sources have the same syntax tree as at BASE, so
     every slot gets the expression it got before and nothing else in them changed (checked before 3).
  3. Over the saved idle assemblies (>= 500), the complete request payload (system, user, max_tokens, temperature)
     built by the BASE tree from the saved parts equals the one built by this tree from the parts re-rendered
     through the Table, for every combination of the three wording switches.

J-6210 moved a third batch (scene line frames, deep-memory heads, ask-history line) from BASE3; checks 1 and 4 cover it.
J-6255 moved a fourth (follow-line return frames, the ago/origin phrases, sitting notes, own-musing labels) from BASE4.

Read-only on live data; no model call. Run-time order, side effects and state reads in _think
are exercised by scripts/think_equivalence.py.

J-6198 moved a second batch (mood line, wandering lead-ins, opener note) out of three helper modules, from BASE2.
Its lines get the same checks against BASE2: 1 and 4 for the two pools; 5 runs both trees' mood_line_words over a grid
of affect readings, because that line was put together in three statements and has no single old expression.

Check 4 pins BASE, so a later wording or code change in these
files makes this acceptance test fail: the standing check is scripts/_test_prompt_table_orphans.py.

  python scripts/_test_prompt_lines_golden.py [--base REV] [--base2 REV] [--data DIR] [--min 500]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import itertools
import json
import re
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "997443e7"                       # the commit before the move
SOURCES = ("nodes/inner_monologue_node.py", "nodes/idle_thought/closing_ask.py", "nodes/idle_thought/seed_part_voice.py")
BASE2 = "7c9fd368"                      # the commit before the J-6198 move
SOURCES2 = ("core/wandering.py", "nodes/idle_thought/opener_diversity.py")
BATCH2 = ("idle.seed.mood", "idle.pool.wander_lead.", "idle.pool.opener_note.")     # key prefixes moved by J-6198
BASE3 = "79b5e5fd"                      # the commit before the J-6210 move
SOURCES3 = ("core/sensorium.py", "core/spatial.py", "nodes/idle_thought/seed_part_deep_memory.py",
            "nodes/idle_thought/seed_part_ask_history.py")
BATCH3 = ("idle.scene.", "idle.seed.deep_memory.", "idle.seed.ask_history")      # key prefixes moved by J-6210
BASE4 = "c370ca45"                      # the commit before the J-6255 move
SOURCES4 = ("core/follow_line.py", "core/follow_own_material.py", "nodes/idle_thought/seed_part_follow_sittings.py",
            "nodes/idle_thought/seed_part_own_musing.py")
BATCH4 = ("idle.follow.", "idle.seed.own_musing.")      # key prefixes moved by J-6255
HOLE = "\0"


# ------------------------------------------------------------------ 1. lines against the old source
def skeleton(node) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(skeleton(v) if isinstance(v, ast.Constant) else HOLE for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return skeleton(node.left) + skeleton(node.right)
    return HOLE


def squash(s: str) -> str:
    return re.sub(HOLE + "+", HOLE, s)


def old_skeletons(tree_dir: Path, sources=SOURCES) -> set:
    out = set()
    for rel in sources:
        for n in ast.walk(ast.parse((tree_dir / rel).read_text(encoding="utf-8-sig"))):
            if isinstance(n, (ast.Constant, ast.JoinedStr, ast.BinOp)):
                out.add(squash(skeleton(n)))
    return out


# ------------------------------------------------------------------ 4. whole-source equivalence
class Canon(ast.NodeTransformer):
    """Put the Table's words back where the calls are, then write every string concatenation one way
    (CAT of pieces). Two sources that differ only by the move give the same tree."""

    def __init__(self, table):
        self.pl = table

    def visit_ImportFrom(self, n):
        return None if [a.name for a in n.names] == ["prompt_lines"] else n

    def _words(self, arg):
        if isinstance(arg, ast.IfExp):
            return ast.IfExp(test=arg.test, body=self._words(arg.body), orelse=self._words(arg.orelse))
        return ast.Constant(self.pl.text(arg.value))

    def visit_DictComp(self, n):
        if "_plines" not in ast.dump(n):
            return self.generic_visit(n)
        names = [e.value for e in n.generators[0].iter.elts]
        return ast.Dict(keys=[ast.Constant(k) for k in names],
                        values=[ast.Constant(self.pl.text(n.value.args[0].left.value + k)) for k in names])

    def visit_Call(self, n):
        self.generic_visit(n)
        f = n.func
        if not (isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "_plines"):
            return n
        if f.attr == "text":
            return self._words(n.args[0])
        if f.attr == "pool":
            return ast.List(elts=[ast.Constant(t) for t in self.pl.pool(n.args[0].value)], ctx=ast.Load())
        kw = {w.arg: w.value for w in n.keywords}
        bits = re.split(r"\{(\w+)\}", self.pl.text(n.args[0].value))
        return self._cat([kw[b] if i % 2 else ast.Constant(b) for i, b in enumerate(bits)])

    def _cat(self, items):
        out = []
        for x in items:
            if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "CAT":
                xs = x.args
            elif isinstance(x, ast.JoinedStr):
                xs = [v.value if isinstance(v, ast.FormattedValue) else v for v in x.values]
            else:
                xs = [x]
            for y in xs:
                if isinstance(y, ast.Constant) and y.value == "":
                    continue
                if isinstance(y, ast.Constant) and out and isinstance(out[-1], ast.Constant):
                    out[-1] = ast.Constant(out[-1].value + y.value)
                else:
                    out.append(y)
        if len(out) == 1 and isinstance(out[0], ast.Constant):
            return out[0]
        return ast.Call(func=ast.Name(id="CAT", ctx=ast.Load()), args=out, keywords=[])

    def visit_JoinedStr(self, n):
        self.generic_visit(n)
        if any(isinstance(v, ast.FormattedValue) and (v.conversion != -1 or v.format_spec) for v in n.values):
            return n
        return self._cat([n])

    def visit_BinOp(self, n):
        self.generic_visit(n)
        if not isinstance(n.op, ast.Add):
            return n
        stringy = lambda x: (isinstance(x, ast.Constant) and isinstance(x.value, str)) or (
            isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == "CAT")
        return self._cat([n.left, n.right]) if stringy(n.left) or stringy(n.right) else n


def canon(tree_dir: Path, rel: str, table) -> list:
    mod = Canon(table).visit(ast.parse((tree_dir / rel).read_text(encoding="utf-8-sig")))
    return [ast.dump(x) for x in mod.body]


# ------------------------------------------------------------------ 3. child: payloads in one tree
def child(tree: str, assemblies: str, out: str, use_table: bool) -> None:
    sys.path.insert(0, tree)
    from nodes.idle_thought import closing_ask, seed_part_voice
    from nodes.idle_thought.seed_part_gate import seed_part_system_text as gate_system
    assert Path(closing_ask.__file__).resolve().is_relative_to(Path(tree).resolve()), closing_ask.__file__
    rows = json.loads(Path(assemblies).read_text(encoding="utf-8"))
    matched = Counter()
    if use_table:
        from core import prompt_lines as pl
        pats = []
        for key in pl.TABLE:
            t = pl.text(key)
            names = re.findall(r"\{(\w+)\}", t)
            if len(t) - sum(len(n) + 2 for n in names) < 12:
                continue                       # too little fixed text to recognise a part by
            bits = re.split(r"\{\w+\}", t)
            rx = "".join(re.escape(b) + (f"(?P<{names[i]}>.*?)" if i < len(names) else "") for i, b in enumerate(bits))
            pats.append((len(t), key, re.compile(rx, re.S)))
        pats.sort(reverse=True, key=lambda p: p[0])

        def rerender(part: str) -> str:
            for _, key, rx in pats:
                m = rx.fullmatch(part)
                if m:
                    matched[key] += 1
                    return pl.render(key, **m.groupdict())
            return part
    result = []
    for noticing, first, conditional in itertools.product((False, True), repeat=3):
        on = {"idle_noticing": noticing, "idle_first_person": first}
        seed_part_voice._on = lambda name, _on=on: _on.get(name, False)
        closing_ask.IDLE_ASK_CONDITIONAL = conditional
        for i, r in enumerate(rows):
            parts = [rerender(p) for p in r["parts"]] if use_table else list(r["parts"])
            user = seed_part_voice.seed_part_user_prompt(parts, closing_ask.seed_part_closing_ask(parts))
            if r["divergent"] is not None:
                user += (pl.render("idle.wrapper.divergent_suffix", divergent=r["divergent"]) if use_table
                         else f"\n\n(A different memory surfaces, unbidden: {r['divergent']})")
            payload = {"system": gate_system(seed_part_voice.seed_part_system_text(r["system"])), "user": user,
                       "max_tokens": 256, "temperature": 0.8 if r["wandering"] else 0.75}
            blob = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8", "surrogatepass")
            result.append([noticing, first, conditional, i, hashlib.sha256(blob).hexdigest()])
    Path(out).write_text(json.dumps({"payloads": result, "matched": matched}), encoding="utf-8")


# ------------------------------------------------------------------ 5. child: mood lines in one tree
_MOOD_CHILD = """
import hashlib, itertools, json, sys, types
sys.path.insert(0, sys.argv[1])
from core import mood
assert mood.__file__.startswith(sys.argv[1]), mood.__file__
seen = []
for v, a, s, f in itertools.product([i / 20 for i in range(-20, 21)], [i / 20 for i in range(21)],
                                    (0.0, 0.2, 0.4, 0.6, 0.9), (0.0, 0.2, 0.4, 0.6, 0.9)):
    seen.append(mood.mood_line_words(types.SimpleNamespace(valence=v, arousal=a, surprise=s, fear=f)))
print(json.dumps([len(seen), len(set(seen)), hashlib.sha256("\\n".join(seen).encode("utf-8")).hexdigest()]))
"""


# ------------------------------------------------------------------ 6. child: saved parts turned to first person
_FP_CHILD = """
import json, sys
sys.path.insert(0, sys.argv[1])
from nodes.idle_thought import first_person as f
assert f.__file__.startswith(sys.argv[1]), f.__file__
rows = json.load(open(sys.argv[2], encoding="utf-8"))
print(json.dumps([f.seed_part_first_person(p) for r in rows for p in r["parts"]]))
"""


# ------------------------------------------------------------------ driver
def load_assemblies(data: Path) -> list:
    rows = []
    for name in ("idle_prompt_samples.jsonl.1", "idle_prompt_samples.jsonl"):
        f = data / name
        if not f.is_file():
            continue
        with f.open(encoding="utf-8") as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r.get("parts"), list):
                    continue
                m = re.search(r"\n\n\(A different memory surfaces, unbidden: (.*)\)\Z", r.get("user_prompt", ""), re.S)
                rows.append({"parts": r["parts"], "system": r.get("system_prompt", ""),
                             "wandering": bool(r.get("wandering")), "divergent": m.group(1) if m else None})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--base2", default=BASE2)
    ap.add_argument("--base3", default=BASE3)
    ap.add_argument("--base4", default=BASE4)
    ap.add_argument("--data", default=r"C:\Nascence\data")
    ap.add_argument("--min", type=int, default=500)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(ROOT))
    fails = []

    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
        if not ok:
            fails.append(name)

    with tempfile.TemporaryDirectory(prefix="j6191_base_") as tmp:
        base = Path(tmp) / "base"
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", a.base, "core", "nodes"],
                             capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(base, filter="data")

        base2 = Path(tmp) / "base2"
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", a.base2, "core", "nodes"],
                             capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(base2, filter="data")

        base3 = Path(tmp) / "base3"
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", a.base3, "core", "nodes"],
                             capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(base3, filter="data")

        base4 = Path(tmp) / "base4"
        tar = subprocess.run(["git", "-C", str(ROOT), "archive", a.base4, "core", "nodes"],
                             capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(base4, filter="data")

        from core import prompt_lines as pl
        old4 = old_skeletons(base4, SOURCES4)
        old3 = old_skeletons(base3, SOURCES3)
        old, old2 = old_skeletons(base), old_skeletons(base2, SOURCES2)
        missing = [k for k in pl.TABLE
                   for have in [old4 if k.startswith(BATCH4) else old3 if k.startswith(BATCH3) else old2 if k.startswith(BATCH2) else old]
                   if k != "idle.seed.mood"                          # check 5
                   and pl.TABLE[k].revisions[0] not in have          # a pool line kept its own {t} slots as text
                   and squash(re.sub(r"\{\w+\}", HOLE, pl.TABLE[k].revisions[0])) not in have]
        check("every line's first revision is an expression of the old source", not missing,
              f"{len(pl.TABLE)} lines, missing={missing}")

        code = ("import sys,json,pathlib; sys.path.insert(0, sys.argv[1]); "
                "from nodes.idle_thought import first_person as f; "
                "assert str(f._ROOT)==str(pathlib.Path(sys.argv[1]).resolve()), f._ROOT; print(json.dumps(f._load()))")
        frags = [set(json.loads(subprocess.run([sys.executable, "-c", code, str(t)], capture_output=True, text=True,
                                               check=True, encoding="utf-8", env=_env()).stdout)) for t in (base, ROOT)]
        check("first_person reads the same literal fragments", frags[0] == frags[1],
              f"base={len(frags[0])} new={len(frags[1])} lost={sorted(frags[0] - frags[1])[:5]} "
              f"gained={sorted(frags[1] - frags[0])[:5]}")

        for tree0, rel in [(base, r) for r in SOURCES] + [(base2, r) for r in SOURCES2] + [(base3, r) for r in SOURCES3] + [(base4, r) for r in SOURCES4]:
            x, y = canon(tree0, rel, pl), canon(ROOT, rel, pl)
            where = [i for i, (p, q) in enumerate(zip(x, y)) if p != q]
            check(f"source differs only by the move: {rel}", x == y, "" if x == y else
                  f"top-level statements {len(x)} vs {len(y)}, first differing {where[:3]}: {x[where[0]][:80] if where else ''}")

        moods = [json.loads(subprocess.run([sys.executable, "-c", _MOOD_CHILD, str(t)], capture_output=True, text=True,
                                           check=True, encoding="utf-8", env=_env()).stdout)
                 for t in (base2.resolve(), ROOT)]
        check("mood_line_words says the same over the affect grid", moods[0] == moods[1],
              f"readings={moods[1][0]} distinct lines={moods[1][1]}")

        rows = load_assemblies(Path(a.data))
        check(f"at least {a.min} saved assemblies", len(rows) >= a.min, str(len(rows)))
        asm = Path(tmp) / "assemblies.json"
        asm.write_text(json.dumps(rows), encoding="utf-8")
        turned = [json.loads(subprocess.run([sys.executable, "-c", _FP_CHILD, str(t), str(asm)], capture_output=True,
                                            text=True, check=True, encoding="utf-8", env=_env()).stdout)
                  for t in (base3.resolve(), ROOT)]
        changed = [i for i, (x, y) in enumerate(zip(*turned)) if x != y]
        check("J-6210 move: saved parts turn to first person as at BASE3", turned[0] == turned[1],
              f"parts={len(turned[1])} different={len(changed)}")
        got = []
        for tree, table in ((base, "0"), (ROOT, "1")):
            out = Path(tmp) / f"out{table}.json"
            subprocess.run([sys.executable, __file__, "--child", str(tree), str(asm), str(out), table],
                           check=True, env=_env())
            got.append(json.loads(out.read_text(encoding="utf-8")))
        diff = [x[:4] for x, y in zip(got[0]["payloads"], got[1]["payloads"]) if x != y]
        check("request payloads identical over all switch combinations",
              len(got[0]["payloads"]) == len(got[1]["payloads"]) == 8 * len(rows) and not diff,
              f"payloads={len(got[1]['payloads'])} different={len(diff)} first={diff[:3]}")
        m = got[1]["matched"]
        print(f"     parts re-rendered through the Table: {sum(m.values()) // 8} over {len(m)} line keys; "
              f"of them J-6198 lines: {sum(v for k, v in m.items() if k.startswith(BATCH2)) // 8}")
    print("ALL PASS" if not fails else f"{len(fails)} FAILED")
    return 1 if fails else 0


def _env() -> dict:
    import os
    return dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--child":
        child(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] == "1")
    elif "--acceptance" not in sys.argv:
        # J-6256 (F-7327): this is a one-time acceptance test pinned to BASE/BASE2/BASE3. Wording and code edited on
        # purpose after those commits (J-6212, J-6232, D-1560 first-person asks, ...) make checks 2, 4 and 3 fail
        # with no fault in the Table. The standing check is scripts/_test_prompt_table_orphans.py. Re-run the pinned
        # acceptance, against a tree where only the move differs from the base, with --acceptance.
        print("RETIRED: pinned acceptance test (J-6191/J-6198/J-6210); standing check is _test_prompt_table_orphans.py;"
              " pass --acceptance to run it against its pinned bases.")
        sys.exit(0)
    else:
        sys.argv.remove("--acceptance")
        sys.exit(main())
