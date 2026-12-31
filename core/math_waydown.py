"""
The way down for a maths level that holds him (D-1491, J-5982, design in
docs/staged/maths_method_hints_levels_18_up_DRAFT.md section 1).

Three rungs, each tried before the next:
  1. the method hint on a taught re-attempt (exists, nodes/inner_monologue_node.py _math_drill);
  2. a graduated hint: when 3 of the last 5 attempts at this level were missed, the re-attempt also carries the FIRST
     step of this problem, computed here in plain Python (no model, never the answer), and a second re-attempt is allowed;
  3. a rare demotion by one level, only on repeated demonstrated failure (all three conditions in the constants below).

Switch: environment variable NASCENCE_MATH_WAYDOWN (1/true/on). OFF by default; off means every function here returns
the "nothing changes" value and writes nothing. All state lives in the maths drill state dict under "waydown" and is
cleared when the level changes. Every function fails open.
"""
from __future__ import annotations

import ast
import json
import logging
import os
import time

logger = logging.getLogger("nascence.math_waydown")

# One block, changed in one place (D-1491). Starting values chosen so a level that is merely hard (he still gets about
# half) does not demote.
HINT_WINDOW = 5            # rung 2: look at this many latest attempts at the level ...
HINT_MISSES = 3            # ... and add the second layer when this many were missed
DEMOTE_MIN_ATTEMPTS = 20   # rung 3: at least this many attempts at the level since arrival or the last demotion
DEMOTE_MAX_ACCURACY = 0.40 # accuracy over the last DEMOTE_MIN_ATTEMPTS at or below this
DEMOTE_MIN_PERSISTENT = 6  # at least this many of those misses stayed wrong after the taught re-attempt
NO_REENTRY_ATTEMPTS = 40   # the level he left is not re-entered until this many attempts at the lower level
MIN_LEVEL = 1


def enabled() -> bool:
    return os.environ.get("NASCENCE_MATH_WAYDOWN", "").strip().lower() in ("1", "true", "on", "yes")


def _wd(d: dict) -> dict:
    w = d.setdefault("waydown", {})
    w.setdefault("recent", [])        # [[correct, persistent], ...] at the current level, newest last
    w.setdefault("barrier", None)     # {"level": left_level, "remaining": n}
    return w


def rung2_due(d: dict) -> bool:
    """True when the graduated hint applies to the next miss at the current level."""
    if not enabled():
        return False
    try:
        last = _wd(dict(d))["recent"][-HINT_WINDOW:]
        return len(last) >= HINT_WINDOW and sum(1 for c, _p in last if not c) >= HINT_MISSES
    except Exception:
        return False


def holds(d: dict, target_level: int) -> bool:
    """True when advancing into target_level is blocked by the no-re-entry period after a demotion."""
    if not enabled():
        return False
    try:
        b = _wd(d)["barrier"]
        # the attempt being recorded is itself the last of the NO_REENTRY_ATTEMPTS, so "1 left" no longer holds
        return bool(b) and b.get("level") == target_level and b.get("remaining", 0) > 1
    except Exception:
        return False


def after_record(d: dict, level: int, correct: bool, persistent, advanced: bool, log_path) -> dict | None:
    """Fold one independent attempt into the way-down state, mutating `d`. Returns the demote row if the level dropped.
    `persistent` is True when a miss stayed wrong after the taught re-attempt, None when not known."""
    if not enabled():
        return None
    try:
        w = _wd(d)
        if advanced:                                  # a fresh level: nothing carried over
            w["recent"] = []
            w["barrier"] = None
            return None
        b = w.get("barrier")
        if b and level < b.get("level", 0) and b.get("remaining", 0) > 0:
            b["remaining"] -= 1
        w["recent"] = (w["recent"] + [[1 if correct else 0, 1 if (persistent and not correct) else 0]])[-DEMOTE_MIN_ATTEMPTS:]
        r = w["recent"]
        if level <= MIN_LEVEL or len(r) < DEMOTE_MIN_ATTEMPTS:
            return None
        n_ok = sum(c for c, _p in r)
        n_persist = sum(p for _c, p in r)
        if n_ok / len(r) > DEMOTE_MAX_ACCURACY or n_persist < DEMOTE_MIN_PERSISTENT:
            return None
        row = {"ts": time.time(), "event": "demote", "from": level, "to": level - 1,
               "window": {"n": len(r), "correct": n_ok, "persistent_misses": n_persist}}
        d["level"] = level - 1
        d["window"] = []                              # clears, as on level-up
        w["recent"] = []
        w["barrier"] = {"level": level, "remaining": NO_REENTRY_ATTEMPTS}
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        except Exception:
            pass
        logger.warning("[math-waydown] demoted level %d -> %d (%s)", level, level - 1, row["window"])
        return row
    except Exception as e:
        logger.debug("[math-waydown] after_record failed open: %s", e)
        return None


# ---- the computed first step (rung 2) ----------------------------------------------------------------------

def _leaf_ops(node):
    if isinstance(node, ast.BinOp):
        if isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant):
            yield node
        else:
            yield from _leaf_ops(node.left)
            yield from _leaf_ops(node.right)


_SYM = {ast.Add: "+", ast.Sub: "-", ast.Mult: "x", ast.Div: "/", ast.Pow: "^", ast.FloorDiv: "/"}


def first_step(problem_text: str) -> str:
    """The first single operation of a plain-arithmetic problem, worked out, never the final answer. "" when the
    problem is not plain arithmetic, or the first step is the whole problem."""
    try:
        t = (problem_text or "").replace("×", "*").replace("÷", "/").replace("^", "**").strip().rstrip("=? ")
        if not t or any(ch not in "0123456789+-*/() " for ch in t):
            return ""
        tree = ast.parse(t, mode="eval").body
        leaves = sorted(_leaf_ops(tree), key=lambda n: (n.col_offset, n.end_col_offset))
        if not leaves or tree is leaves[0]:
            return ""
        # a leaf with the highest-binding operator among those that stand alone first; ties go leftmost
        rank = {ast.Pow: 0, ast.Mult: 1, ast.Div: 1, ast.FloorDiv: 1, ast.Add: 2, ast.Sub: 2}
        depth = {}

        def walk(n, dpt):
            depth[id(n)] = dpt
            for c in ast.iter_child_nodes(n):
                walk(c, dpt + 1)
        walk(tree, 0)
        def _bracketed(n):
            return 0 if t[:n.col_offset].rstrip().endswith("(") else 1
        leaves.sort(key=lambda n: (-depth[id(n)], _bracketed(n), rank.get(type(n.op), 3), n.col_offset))
        n = leaves[0]
        a, b = n.left.value, n.right.value
        if isinstance(n.op, ast.Add):
            v = a + b
        elif isinstance(n.op, ast.Sub):
            v = a - b
        elif isinstance(n.op, ast.Mult):
            v = a * b
        elif isinstance(n.op, ast.Pow):
            if b > 12 or b < 0:
                return ""
            v = a ** b
        elif isinstance(n.op, ast.Div):
            if not b or a % b:
                return ""
            v = a // b
        else:
            return ""
        return f"{a} {_SYM[type(n.op)]} {b} = {v}"
    except Exception:
        return ""


def hint_layer(d: dict, prob: dict) -> str:
    """Extra text for the taught re-attempt prompt at rung 2 ("" when off, not due, or no first step exists)."""
    try:
        if not rung2_due(d):
            return ""
        step = first_step(str(prob.get("text", "")))
        if not step:
            return ""
        return f" Here is how to begin this one: the first step is {step}. Carry on from there yourself."
    except Exception:
        return ""


def layer_now(prob: dict) -> str:
    """hint_layer for the live drill state (what the node's re-attempt prompt appends). "" when off."""
    try:
        if not enabled():
            return ""
        from core import math_drill
        return hint_layer(math_drill._load(), prob)
    except Exception:
        return ""
