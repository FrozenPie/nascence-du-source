"""J-6276: NASCENCE_FOLLOW_LINE_STRICT_YES env switch. Stub test, no live writes, no model calls."""
import os, subprocess, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import core  # noqa: F401  (before lab_env)
from core.follow_line_flags import strict_yes_from_env
ok = True
def check(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
check("unset -> False", strict_yes_from_env({}) is False)
check("0/off/garbage -> False", not any(strict_yes_from_env({"NASCENCE_FOLLOW_LINE_STRICT_YES": v}) for v in ("0", "off", "", "maybe")))
check("1/true/ON -> True", all(strict_yes_from_env({"NASCENCE_FOLLOW_LINE_STRICT_YES": v}) for v in ("1", "true", " ON ", "Yes")))
code = ("import core; from core import follow_line as fl; f={'grounds_outcome':'empty'}; "
        "print(json.dumps([fl.FOLLOW_LINE_STRICT_YES, fl.strict_yes_gate('yes', f), fl.strict_yes_gate('yes', {'grounds_outcome':'found','status':'held'}), fl.strict_yes_gate('no', f)]))")
def run(val):
    env = dict(os.environ); env.pop("NASCENCE_FOLLOW_LINE_STRICT_YES", None)
    if val is not None: env["NASCENCE_FOLLOW_LINE_STRICT_YES"] = val
    r = subprocess.run([sys.executable, "-c", "import json;" + code], cwd=ROOT, env=env, capture_output=True, text=True)
    return json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else r.stderr[-300:]
off, on = run(None), run("1")
check("flag off: yes passes unchanged", off == [False, ["yes", False], ["yes", True], ["no", False]])
check("flag on: weak yes -> yes_weak, strict yes kept, no kept", on == [True, ["yes_weak", False], ["yes", True], ["no", False]])
print("ALL PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
