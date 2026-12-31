import sys, re, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import core
from core import answer_kind as ak
LOG = "C:/Nascence/data/nascence.log"
mono = re.compile(r"^(\S+ \S+) \[nascence\.monologue\] \[monologue\] \([^)]*\) (.*)$")
res = re.compile(r"^(\S+ \S+) \[nascence\.frontier\] \[frontier\] question RESOLVED by his own settling \((\w+)\): (.*)$")
last = None; lastn = -99; c = collections.Counter(); tot = 0; shown = {}
for n, line in enumerate(open(LOG, encoding="utf-8", errors="replace")):
    if " [nascence.monologue] [monologue] (" in line[:60]:
        m = mono.match(line.rstrip())
        if m: last, lastn = m.group(2), n
        continue
    if "RESOLVED by his own settling" not in line: continue
    m = res.match(line.rstrip())
    if not m or m.group(1) < "2026-11-18": continue
    th = last if n - lastn <= 15 else ""
    k = ak.classify(th); c[k] += 1; tot += 1
    if m.group(1)[:19] in ("2026-12-18 07:15:53", "2026-12-18 08:45:03"): shown[m.group(1)[:19]] = k
print("resolved lines since 2026-11-18:", tot); print(dict(c)); print(shown)
