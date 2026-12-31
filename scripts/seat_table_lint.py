"""Section 4.5 lints for data/prompt_seat_table.json (plan prompt_seat_routing, J-5699). Read-only; exit 1 on a problem."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import seat_table

if __name__ == "__main__":
    problems = seat_table.lint(*sys.argv[1:3])
    for p in problems:
        print("RED  " + p)
    print("seat table lint: " + (f"{len(problems)} problem(s)" if problems else "GREEN"))
    sys.exit(1 if problems else 0)
