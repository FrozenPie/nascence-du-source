"""Knowledge K1 lab (job J-5955, plan docs/staged/knowledge.md phase K1).

Reads Du's stores strictly read-only and writes DuX1 N1 volumes (through scripts/dux1n as a library) holding
claim records, script-proposed evidence links and one reading per proposing rule. Nothing in core/ or nodes/
imports this package; it makes no model call and writes nothing under data/.

    python -m scripts.knowledge_lab.build --data C:/Nascence/data --out <temp folder> --stats <stats.json>
    python -m pytest scripts/knowledge_lab/tests -q
"""

VERSION = "1"
VIA = "knowledge_lab/" + VERSION
