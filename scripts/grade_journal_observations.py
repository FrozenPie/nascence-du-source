"""Manual trigger for core/journal_observation_shadow (J-3680). Usage: python scripts/grade_journal_observations.py [limit]"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import journal_observation_shadow as s  # noqa: E402

if __name__ == "__main__":
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    print(asyncio.run(s.grade_pending(lim)))
    print(s.status())
