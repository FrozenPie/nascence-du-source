"""J-5321: offline test of the roll-up gate with a synthetic snapshot (no live stores, no lab_env)."""
import sys
sys.path.insert(0, "C:/Nascence")
import core.world_ledger_ask as w

P = {"p": {"status": "KNOWN", "values": ["x"], "observations": 1}}
def ref(props=None, seen=0):
    return {"kind": "item", "depth": {"seen": seen}, "properties": props or {}}
refs = {"plant": ref(), "stone": ref(),
        "bone": ref(), "bone_1": ref(P), "bottle": ref(), "b_1": ref(P), "b_2": ref(P)}
refs.update({f"pl_{i}": ref() for i in range(6)}); refs["pl_zz"] = ref(P); refs["pl_zy"] = ref(P)
snap = {"doc": {"referents": refs},
        "instances_of": {"plant": [f"pl_{i}" for i in range(6)] + ["pl_zy", "pl_zz"],
                         "bone": ["bone_1"], "bottle": ["b_1", "b_2"]}}
def rec(l):
    r = refs[l]; rr = w._knowledge(l, r); rr["instances"] = []
    w._rollup(snap, l, rr, refs); return rr
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("ok  " if c else "FAIL"), n)
b = rec("bone"); chk("single-instance blocked", b["knowledge"] != "per_property" and b.get("rollup_blocked") == "single_instance")
t = rec("bottle"); chk("two evidencing instances allowed", t["knowledge"] == "per_property" and t["knowledge_via"] == "nested_instance")
from core.world_ledger_rollup_gate import order_instances
shown = order_instances(snap["instances_of"]["plant"], refs, w._earned_properties)[:w._MAX_INSTANCES]
chk("evidencing instances are in the shown slice", "pl_zz" in shown and "pl_zy" in shown)
sys.exit(0 if ok else 1)
