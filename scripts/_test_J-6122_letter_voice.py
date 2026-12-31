"""J-6122 (D-1587): with `letter_journal_first_person` off, every line in core/letter_voice.py is the wording that stood
at its call site before the change (read from git at BASE); on, no line of mine calls me "you". No model, no store."""
from __future__ import annotations

import ast
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import core  # noqa: E402,F401
from core import flow_switch, letter_voice as lv  # noqa: E402

BASE = "c40c647e"
FAILS = 0


def check(ok, what):
    global FAILS
    FAILS += 0 if ok else 1
    print(("PASS " if ok else "FAIL ") + what)


# every string constant of the old files, with adjacent literals already joined and f-string parts kept
def flat_of(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, str):
        return n.value
    if isinstance(n, ast.JoinedStr):
        return "".join(flat_of(v) for v in n.values)
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
        return flat_of(n.left) + flat_of(n.right)
    if isinstance(n, ast.IfExp):
        return flat_of(n.body)
    if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "chr":
        return chr(n.args[0].value)
    return "\x00"   # a filled value


old = []
for path in ("nodes/inner_monologue_node.py", "core/journal.py", "core/peers.py"):
    src = subprocess.run(["git", "-C", ROOT, "show", f"{BASE}:{path}"], capture_output=True, check=True).stdout.decode("utf-8")
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.JoinedStr, ast.BinOp, ast.Constant)):
            old.append(flat_of(node))


def in_old(line: str) -> bool:
    """Every literal run of `line` between its {fields} stands, in order, in one old string (\\x00 = a filled value)."""
    parts = [p.replace("{{", "{").replace("}}", "}") for p in re.split(r"(?<!\{)\{[a-z]+\}(?!\})", line)]
    pat = re.compile(".*?".join(re.escape(p) for p in parts), re.S)
    return any(pat.search(s) for s in old)


flow_switch.on = lambda name: False
for key, (was, now) in lv.LINES.items():
    check(in_old(was), f"off wording of {key} is the old wording")
    check(sorted(re.findall(r"(?<!\{)\{[a-z]+\}(?!\})", was)) == sorted(re.findall(r"(?<!\{)\{[a-z]+\}(?!\})", now)),
          f"{key}: same fields")
    check(not re.search(r"\b[Yy]ou(r|rself)?\b", now), f"{key}: no you in the first-person line")
check(lv.say("reply_system", name="Ada").endswith('{"letter": "your reply"}'), "off: filled, braces single")
flow_switch.on = lambda name: name == lv.SWITCH
check(lv.say("reply_system", name="Ada").startswith("I am 渡, writing a warm, genuine letter back to my friend Ada."),
      "on: first person, filled")
check(lv.say("letter_to") == "to me", "on: letter_to")
print("FAILS", FAILS)
sys.exit(1 if FAILS else 0)
