"""J-4718 (F-5492): shadow schema check + sha256 sidecars + backup-manifest hashes. Temp paths only."""
import json, logging, os, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core
assert str(Path(core.__file__).resolve()).startswith(str(ROOT)), core.__file__
from core import store_persist as sp, state_validate as sv

class Cap(logging.Handler):
    def __init__(s): super().__init__(); s.msgs = []
    def emit(s, r): s.msgs.append(r.getMessage())

def run():
    tmp = Path(tempfile.mkdtemp(prefix="j4718_"))
    lg = logging.getLogger("t4718"); cap = Cap(); lg.addHandler(cap); lg.setLevel(logging.DEBUG)
    big = {"questions": ["x" * 50] * 200}
    f = tmp / "frontier.json"
    # flags OFF: no sidecar, no log, loader unchanged even for a schema-violating file
    for k in ("NASCENCE_STATE_VALIDATE", "NASCENCE_STATE_SHA"): os.environ.pop(k, None)
    sp.write_text_durable(f, json.dumps(big)); sp.write_text_durable(f, json.dumps(big))
    assert not sv.sidecar_path(f).exists()
    sp.write_text_durable(f, "[]")
    assert sp.read_json_durable(f, "t", lg) == [] and not cap.msgs
    # shadow validate ON: parse-valid wrong file is logged, still returned
    os.environ["NASCENCE_STATE_VALIDATE"] = "shadow"
    assert sp.read_json_durable(f, "t", lg) == []
    assert any("STATE FILE SCHEMA" in m for m in cap.msgs), cap.msgs
    n = len(cap.msgs); sp.read_json_durable(f, "t", lg); assert len(cap.msgs) == n   # once per signature
    # sha ON: sidecars written, prev sidecar rotated, mismatch logged and file still loaded
    os.environ["NASCENCE_STATE_SHA"] = "1"
    g = tmp / "cat_state.json"
    sp.write_text_durable(g, json.dumps({"phase": 1, "name": "a"}))
    sp.write_text_durable(g, json.dumps({"phase": 2, "name": "b"}))
    rec = sv.parse_sidecar(sv.sidecar_path(g).read_text())
    assert rec and rec[0] == sv.digest(g.read_bytes())
    prec = sv.parse_sidecar(sv.prev_sidecar_path(g).read_text())
    assert prec and prec[0] == sv.digest(sp.prev_path_for(g).read_bytes())
    cap.msgs.clear(); assert sp.read_json_durable(g, "t", lg)["phase"] == 2 and not cap.msgs
    g.write_text(json.dumps({"phase": 3, "name": "c"}))      # a writer that skips the sidecar
    assert sp.read_json_durable(g, "t", lg)["phase"] == 3
    assert any("STATE FILE HASH" in m for m in cap.msgs), cap.msgs
    # shrink vs prev
    assert sv.check_value("frontier.json", big, 100, 20000)
    assert not sv.check_value("frontier.json", big, 15000, 20000)
    assert not sv.check_value("unknown.json", 5, 1, 99999)
    assert sv.check_value("frontier.json", [], 2) and sv.check_value("cat_state.json", {}, 2)
    # backup manifest hashes
    sys.path.insert(0, str(ROOT / "scripts"))
    import backup_memory as bm
    data = tmp / "data"; dest = tmp / "bk"; data.mkdir()
    (data / "keepsakes.json").write_text("[1,2,3]")
    bm.backup_state("T1", data, dest)
    man = json.loads((dest / "state_T1" / bm.MANIFEST).read_text())
    assert man["sha256"]["keepsakes.json"] == sv.digest(b"[1,2,3]"), man
    os.environ.pop("NASCENCE_STATE_SHA")
    bm.backup_state("T2", data, dest)
    assert "sha256" not in json.loads((dest / "state_T2" / bm.MANIFEST).read_text())
    print("J-4718 tests passed")

if __name__ == "__main__":
    run()
