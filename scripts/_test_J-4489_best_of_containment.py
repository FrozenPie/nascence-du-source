"""J-4489 (F-5270): a ReflectionNode-like subclass whose _build_prompt / _write_output raises -- run() and
run_best_of() must both contain it (return False), not propagate. Fake call_node_json; failure log redirected."""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core import node_base
assert os.path.dirname(os.path.dirname(os.path.abspath(__file__))) in os.path.abspath(core.__file__), core.__file__
rows = []
node_base.log_failure = lambda *a, **k: rows.append((a, k))
node_base.log_hedged = lambda *a, **k: None
node_base.log_hedge_agreement = lambda *a, **k: None
node_base.log_example = lambda *a, **k: None
async def fake(*a, **k): return {"draft": "x"}
node_base.call_node_json = fake
class S:
    cycle_id = "c"; input_type = "human"; raw_input = "hi"; affect = None; think_license = False
def mk(fail):
    class N(node_base.NodeBase):
        node_id = "reflection"
        system_prompt = "s"
        def __init__(self):
            import logging; self.logger = logging.getLogger("t"); self.base_urls = []; self.max_tokens = 10
            self.base_temperature = 0.5; self.affect_modulated = False
        def _build_prompt(self, state):
            if fail == "build": raise RuntimeError("boom build")
            return "p"
        def _write_output(self, state, data):
            if fail == "write": raise RuntimeError("boom write")
    return N()
ok = True
for fail in ("build", "write"):
    for meth in ("run", "run_best_of"):
        rows.clear()
        try:
            r = asyncio.run(getattr(mk(fail), meth)(S()))
            res = f"returned {r}, failure rows={len(rows)} stage={rows[0][1].get('stage') if rows else None}"
            good = (r is False and len(rows) == 1)
        except Exception as e:
            res = f"PROPAGATED {type(e).__name__}: {e}"; good = False
        ok &= good
        print(f"{fail:5} {meth:12} {res}  {'PASS' if good else 'FAIL'}")
print("ALL PASS" if ok else "FAILURES"); sys.exit(0 if ok else 1)
