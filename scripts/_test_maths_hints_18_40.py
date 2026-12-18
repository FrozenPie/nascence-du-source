"""D-1379 method hints, levels 18-40: every worked example, checked twice (math_ladder.grade, then sympy/brute force
independent of the ladder's own algebra), and each example is in the text method_hint() serves. No model, no writes."""
import itertools
import sys
from fractions import Fraction as F
from pathlib import Path

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import math_drill as md  # noqa: E402
from core import math_ladder as ml  # noqa: E402

x, y, C = sp.symbols("x y C")
fails = []


def ex(level, shown, key, mode, independent):
    hint = md.method_hint(level)
    if shown not in hint:
        fails.append(f"L{level}: '{shown}' not in hint")
    if not ml.grade(key, ml.Key(key, mode)):
        fails.append(f"L{level}: grader rejects {key}")
    if not independent:
        fails.append(f"L{level}: independent check fails for '{shown}'")


def same(a, b):
    return sp.simplify(a - b) == 0


E = sp.exp
ex(18, "= 9/10", "9/10", "num", F(1, 2) + F(2, 3) * F(3, 5) == F(9, 10))
ex(19, "2x^2 + 5x - 12", "2x^2 + 5x - 12", "expand", same((2*x - 3)*(x + 4), 2*x**2 + 5*x - 12))
ex(20, "x = 2 or 3", "2, 3", "set", set(sp.solve(x**2 - 5*x + 6)) == {2, 3})
ex(21, "7*sqrt(2)", "7*sqrt(2)", "surd", same(sp.sqrt(50) + sp.sqrt(8), 7*sp.sqrt(2)))
ex(22, "(-3 + sqrt(29))/2", "(-3 + sqrt(29))/2, (-3 - sqrt(29))/2", "roots",
   set(sp.solve(x**2 + 3*x - 5)) == {(-3 + sp.sqrt(29))/2, (-3 - sp.sqrt(29))/2})
ex(23, "f(-2) = 5", "5", "num", (2 - 4)**2 + 1 == 5)
ex(24, "x = 2", "2", "num", 2**(3*2 + 1) == 128 == 2**7)
ex(25, "x = 3 and y = 2", "3, 2", "list", sp.solve([x + y - 5, 2*x - y - 4]) == {x: 3, y: 2})
ex(26, "= 9", "9", "num", abs(float(sum(6*F(1, 3)**n for n in range(60))) - 9) < 1e-9)
ex(27, "tends to 6 as x tends to 3", "6", "num", sp.limit((x**2 - 9)/(x - 3), x, 3) == 6)
ex(28, "12x^3 - 2", "12x^3 - 2", "expr", same(sp.diff(3*x**4 - 2*x + 7, x), 12*x**3 - 2))
ex(29, "6x(x^2 + 1)^2", "6x(x^2 + 1)^2", "expr", same(sp.diff((x**2 + 1)**3, x), 6*x*(x**2 + 1)**2))
ex(29, "2x e^(3x) + 3x^2 e^(3x)", "2x e^(3x) + 3x^2 e^(3x)", "expr",
   same(sp.diff(x**2*E(3*x), x), 2*x*E(3*x) + 3*x**2*E(3*x)))
ex(30, "= 12", "12", "num", sp.integrate(3*x**2 + 2, (x, 0, 2)) == 12)
if not ml.grade("2x^3 + 2e^(2x) + C", ml.Key("6x^2 + 4e^(2x)", "antideriv")):
    fails.append("L31: grader rejects antiderivative")
if "2x^3 + 2e^(2x) + C" not in md.method_hint(31) or not same(sp.diff(2*x**3 + 2*E(2*x) + C, x), 6*x**2 + 4*E(2*x)):
    fails.append("L31: example")
ex(32, "= 13", "13", "num", sp.Matrix([[1, 2, 0], [0, 1, 3], [2, 0, 1]]).det() == 13)
ex(33, "19, 22, 43, 50", "19, 22, 43, 50", "list",
   list(sp.Matrix([[1, 2], [3, 4]]) * sp.Matrix([[5, 6], [7, 8]])) == [19, 22, 43, 50])
ex(34, "so 5 and 2", "5, 2", "set", set(sp.Matrix([[4, 1], [2, 3]]).eigenvals()) == {5, 2})
draws = list(itertools.permutations("RRRBB", 2))
ex(35, "= 3/10", "3/10", "num", F(draws.count(("R", "R")), len(draws)) == F(3, 10))
ex(35, "= 3/5.", "3/5", "num", F(sum(a != b for a, b in draws), len(draws)) == F(3, 5))
ex(36, "3^5 = 12 = 5", "5", "num", (3**2 % 7, 3**4 % 7, 3**5 % 7) == (2, 4, 5))
ex(36, "Inverse of 3 mod 7 is 5", "5", "num", [n for n in range(1, 7) if 3*n % 7 == 1] == [5])
ex(37, "5 + i", "5 + i", "expand", sp.expand((2 + 3*sp.I)*(1 - sp.I)) == 5 + sp.I)
f = x**2*y + y**3
ex(38, "4 and 13", "4, 13", "list", [sp.diff(f, v).subs({x: 1, y: 2}) for v in (x, y)] == [4, 13])
s = 2*E(x) + E(2*x)
ex(39, "y = 2e^x + e^(2x)", "2e^(x) + e^(2x)", "expr",
   same(s.diff(x, 2) - 3*s.diff(x) + 2*s, 0) and (s.subs(x, 0), s.diff(x).subs(x, 0)) == (3, 4))
for lv in (29, 31, 34, 36, 39):
    if md.method_hint(lv) not in md.method_hint(40):
        fails.append(f"L40: lacks the level {lv} method")
generic = md.method_hint(1)
if md.HINT_AUTHORED_MAX_LEVEL != md.MAX_LEVEL or any(md.method_hint(l) == generic for l in range(18, 41)):
    fails.append("a level 18-40 falls through to the column-addition text")
print("\n".join(fails) or "ALL OK: levels 18-40 worked examples")
sys.exit(1 if fails else 0)
