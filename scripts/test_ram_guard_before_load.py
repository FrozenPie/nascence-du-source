"""scripts/test_ram_guard_before_load.py (J-4350, D-0761 b/c): hermetic proof of the dreamer hub's load-deferral guard,
`_ram_guard_before_load` in scripts/nascence_cpu_server.py (the hub both launchers run) and its Ramses copy
deploy/ramses/nascence_cpu_server.py. J-4937: the guard was first applied to the Ramses copy only.
Pass a repo-relative hub path as argv[1] to check one copy; with no argument both are checked.

Touches nothing live: the hub module is NOT imported (it needs fastapi + llama_cpp and builds a server). The guard
function is lifted out of the source by AST and exec'd in a scratch namespace with a fake psutil, a fake clock
(no real sleeping), and a fake _ARGS. No network, no data files, no hub.

  [1] 0.5 GB free, guard on  -> raises RuntimeError("load deferred") after --ram-wait-s of polling; logs RAM-GUARD
  [2] 40 GB free, guard on   -> returns at once (load proceeds), never sleeps
  [3] flag OFF (0 / missing)  -> never reads psutil, never sleeps, never raises, even at 0.5 GB
  [4] RAM recovers mid-wait   -> returns without raising (load proceeds)
  [5] shadow mode at 0.5 GB   -> logs RAM-GUARD(shadow), returns, never defers
  [6] fail-open: no psutil / virtual_memory raises -> returns
  [7] wiring in the real source: --min-ram-load-gb defaults to 0.0 (OFF); _ensure_loaded calls the guard before Llama(

Run:  python scripts/test_ram_guard_before_load.py
"""
from __future__ import annotations
import ast, contextlib, io, subprocess, sys, types
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
COPIES = ("scripts/nascence_cpu_server.py", "deploy/ramses/nascence_cpu_server.py")
if len(sys.argv) < 2:
    sys.exit(max(subprocess.call([sys.executable, __file__, c]) for c in COPIES))
SRC = ROOT / sys.argv[1]
print(f"== {sys.argv[1]}")
ok_all = True
def check(name, cond, detail=""):
    global ok_all
    ok_all = ok_all and bool(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"    <- {detail}" if detail and not cond else ""))

source = SRC.read_text(encoding="utf-8")
tree = ast.parse(source)
fn_nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_ram_guard_before_load"]
assert len(fn_nodes) == 1, "guard function missing: patch not applied?"
guard_code = compile(ast.Module(body=fn_nodes, type_ignores=[]), str(SRC), "exec")


class Clock:
    """Fake time module: sleep() advances the clock, so a 30 s wait costs nothing."""
    def __init__(self): self.now = 1000.0; self.sleeps = []
    def time(self): return self.now
    def sleep(self, s): self.sleeps.append(s); self.now += s


class VM:
    def __init__(self, gb): self.available = int(gb * 2**30)


def make(avail_gb=None, *, min_gb=24.0, wait_s=30.0, shadow=False, psutil_raises=False, no_psutil=False,
         recover_after=None, omit_flags=False):
    """Build a fresh namespace + fake psutil. avail_gb may be a number; recover_after=(n_reads, gb_after)."""
    clock = Clock()
    reads = []
    def virtual_memory():
        if psutil_raises:
            raise OSError("fake psutil failure")
        reads.append(1)
        gb = avail_gb
        if recover_after and len(reads) > recover_after[0]:
            gb = recover_after[1]
        return VM(gb)
    fake_psutil = types.ModuleType("psutil"); fake_psutil.virtual_memory = virtual_memory
    args = types.SimpleNamespace() if omit_flags else types.SimpleNamespace(
        min_ram_load_gb=min_gb, ram_wait_s=wait_s, ram_guard_shadow=shadow)
    ns = {"time": clock, "_ARGS": args, "ALIAS": "dreamer", "_ts": lambda: "T"}
    exec(guard_code, ns)
    return ns["_ram_guard_before_load"], clock, reads, fake_psutil, no_psutil


def run(fn, fake_psutil, no_psutil=False):
    """Call the guard with psutil faked in sys.modules; return (exception_or_None, stdout)."""
    saved = sys.modules.get("psutil", None)
    sys.modules["psutil"] = None if no_psutil else fake_psutil   # None in sys.modules => ImportError on import
    buf, exc = io.StringIO(), None
    try:
        with contextlib.redirect_stdout(buf):
            fn()
    except Exception as e:  # noqa: BLE001
        exc = e
    finally:
        if saved is None: sys.modules.pop("psutil", None)
        else: sys.modules["psutil"] = saved
    return exc, buf.getvalue()


print("[1] 0.5 GB free, guard on -> deferred")
fn, clock, reads, ps, nop = make(0.5)
exc, out = run(fn, ps)
check("raises RuntimeError 'load deferred'", isinstance(exc, RuntimeError) and "load deferred" in str(exc), repr(exc))
check("polled for ~--ram-wait-s on the fake clock (>=30 s, every 2 s)", clock.now - 1000.0 >= 30.0 and set(clock.sleeps) == {2.0}, f"{clock.now - 1000.0} {set(clock.sleeps)}")
check("logged RAM-GUARD with the reading", "RAM-GUARD: load deferred" in out and "ram_avail=0.5GB" in out, out)

print("[2] 40 GB free, guard on -> loads")
fn, clock, reads, ps, nop = make(40.0)
exc, out = run(fn, ps)
check("returns without raising", exc is None, repr(exc))
check("did not wait or log", clock.sleeps == [] and out == "" and len(reads) == 1, f"{clock.sleeps} {out!r} {len(reads)}")

print("[3] flag OFF -> never interferes")
for label, kw in (("min_ram_load_gb=0.0", dict(min_gb=0.0)), ("min_ram_load_gb=None", dict(min_gb=None)),
                  ("flag attribute missing", dict(omit_flags=True))):
    fn, clock, reads, ps, nop = make(0.5, **kw)
    exc, out = run(fn, ps)
    check(f"{label}: no raise, no psutil read, no sleep, no log at 0.5 GB",
          exc is None and reads == [] and clock.sleeps == [] and out == "", f"{exc!r} {reads} {clock.sleeps} {out!r}")

print("[4] RAM recovers mid-wait")
fn, clock, reads, ps, nop = make(0.5, recover_after=(3, 40.0))
exc, out = run(fn, ps)
check("returns (load proceeds) after RAM frees up", exc is None, repr(exc))
check("waited some but less than the full window", 0 < len(clock.sleeps) < 15, str(clock.sleeps))

print("[5] shadow mode at 0.5 GB")
fn, clock, reads, ps, nop = make(0.5, shadow=True)
exc, out = run(fn, ps)
check("never defers", exc is None, repr(exc))
check("logs RAM-GUARD(shadow) and does not wait", "RAM-GUARD(shadow)" in out and "loading anyway" in out and clock.sleeps == [], f"{out!r} {clock.sleeps}")

print("[6] fail-open")
fn, clock, reads, ps, nop = make(0.5, psutil_raises=True)
exc, out = run(fn, ps)
check("virtual_memory raises -> returns, load proceeds", exc is None, repr(exc))
fn, clock, reads, ps, nop = make(0.5)
exc, out = run(fn, ps, no_psutil=True)
check("psutil not importable -> returns, load proceeds", exc is None, repr(exc))

print("[7] wiring in the real source (default OFF, guard runs before Llama)")
adds = {}
for node in ast.walk(tree):
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument"
            and node.args and isinstance(node.args[0], ast.Constant)):
        adds[node.args[0].value] = {k.arg: ast.literal_eval(k.value) for k in node.keywords
                                    if isinstance(k.value, ast.Constant)}
check("--min-ram-load-gb exists with default 0.0 (OFF)", adds.get("--min-ram-load-gb", {}).get("default") == 0.0, str(adds.get("--min-ram-load-gb")))
check("--ram-wait-s default 30.0", adds.get("--ram-wait-s", {}).get("default") == 30.0, str(adds.get("--ram-wait-s")))
check("--ram-guard-shadow is store_true (default False)", adds.get("--ram-guard-shadow", {}).get("action") == "store_true", str(adds.get("--ram-guard-shadow")))
ens = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_ensure_loaded")
order = []
for node in ast.walk(ens):
    if isinstance(node, ast.Call):
        nm = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
        if nm in ("_ram_guard_before_load", "Llama"):
            order.append((node.lineno, nm))
order.sort()
check("_ensure_loaded calls _ram_guard_before_load before Llama(...)",
      [n for _, n in order][:2] == ["_ram_guard_before_load", "Llama"], str(order))

print("\nALL PASS" if ok_all else "\nFAILURES")
sys.exit(0 if ok_all else 1)
