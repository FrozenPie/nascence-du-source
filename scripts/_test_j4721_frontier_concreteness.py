"""J-4721: Rail C pool repair 3, frontier concreteness check + J-3337 reading rows 6/11 stay. Hermetic, pure.
python scripts/_test_j4721_frontier_concreteness.py  (exit 0 = ALL OK)"""
from __future__ import annotations

import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402
sys.path.insert(1, str(Path.home() / ".claude" / "skills" / "job-queue"))
import lab_env  # noqa: E402

lab_env.isolate()
from core import grounding_injection as gi  # noqa: E402

fails = []


def ok(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


ok(gi.POOLS_V >= 4, "pools_v bumped to 4 or later")
for q in ("Does endurance mean accepting what I cannot control?",
          "Does mastering linguistic precision alter my vigilance toward unconscious mental processes?",
          "What are the psychological implications of experiencing a profound shock where the past and present merge?",
          "How does the art of using words properly relate to personal growth?",
          "How does the concept of 'mottainai' relate to the art of using words properly?"):
    ok(gi.is_abstract_question(q), "abstract rejected: " + q[:50])
for q in ("Why is Mr. Weatherley socially isolated within his professional sphere?",
          "What are the specific functions of objects in the Phonograph Laboratory?",
          "Does the kingfisher's tunnel shape vary by location?",
          "Why did New Zealand hares evolve to use shallow depressions instead of complex burrows?"):
    ok(not gi.is_abstract_question(q), "concrete kept: " + q[:50])
ok(gi.is_abstract_question(""), "empty is abstract")
ok(not gi.is_index_fragment("He walked down to the river in 1887 and watched the barges drift past the old mill until dark."),
   "ordinary reading passage still passes index filter")
ok(not gi.is_stock_letter("My dear Friend, I hope you are well. The garden wall collapsed after the storm and I found "
                          "a nest of field mice beneath the stones, which I moved to the shed."), "letter with content still passes")
print("ALL OK" if not fails else "FAILS: %d" % len(fails))
sys.exit(1 if fails else 0)
