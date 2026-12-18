"""J-6305: the two overlap scores separate a thought that answers the question from one that only echoes a long return."""
import ast, re
from pathlib import Path

src = (Path(__file__).resolve().parent.parent / "core/follow_line.py").read_text(encoding="utf-8")
ns = {"re": re}
want = {"_OVERLAP_STOP", "_content_terms", "settle_overlap", "SETTLE_OVERLAP_MIN"}
exec(compile(ast.Module(body=[n for n in ast.parse(src).body if ({getattr(n, "name", "")} | {t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)}) & want], type_ignores=[]), "x", "exec"), ns)
so = ns["settle_overlap"]
q = "why does the herring gather near the estuary"
long_return = "The lantern flickers above the harbour wall while gulls wheel over wet shingle and driftwood."
drift = "The lantern over the harbour wall keeps its own shingle and driftwood."
assert so(q, long_return, drift)["score"] > 0.15 and so(q, "", drift)["score"] == 0.0
assert so(q, "", "The herring gather where the estuary feeds them.")["score"] > 0.5
assert '"score_q_only": settle_overlap(ent.get("q") or "", "", thought or "")["score"]' in src
print("ALL PASS")
