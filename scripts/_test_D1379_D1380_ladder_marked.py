#!/usr/bin/env python
"""D-1379 / D-1380: maths levels 18-40 (generator + exact grader) and the marked-work record. No model, no network,
temp stores only.  python scripts/_test_D1379_D1380_ladder_marked.py   # exit 0 = ALL OK"""
import json, math, random, re, sys, tempfile
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import core  # noqa: E402,F401  BEFORE lab_env (F-2423)
from core import math_drill as md, math_ladder as ml, marked_work as mw, drill_self_rating as dsr  # noqa: E402
from core import profile  # noqa: E402
from nodes.idle_thought import after_thought_marked_work as hb  # noqa: E402

FAILS = 0


def check(c, label):
    global FAILS
    if not c:
        print("  FAIL " + label)
        FAILS += 1


# --- independent oracle: python floats evaluated from the problem TEXT and from the key ---------------------------
def py(s):
    s = s.replace("×", "*").replace("^", "**")
    s = re.sub(r"e\*\*\(([^()]*)\)", r"exp(\1)", s)
    s = re.sub(r"(\d)\s*(?=[a-z(])", r"\1*", s)
    s = re.sub(r"\)\s*(?=[(a-z])", ")*", s)
    return re.sub(r"\bx\s+(?=y)", "x*", s.replace("x^", "x**")).replace("**2 y", "**2*y")


def ev(s, **v):
    return eval(py(s), {"exp": math.exp, "sqrt": math.sqrt, "__builtins__": {}}, v)


def near(a, b, tol=1e-4):
    return abs(a - b) <= tol * max(1, abs(a), abs(b))


def deriv(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def vals(key):
    return [ev(t) for t in str(key).split(", ")]


def rows(t):
    return [[int(v) for v in r.split(",")] for r in re.findall(r"\[([^\]]*)\]", t)]


def oracle(t, k):
    if t.startswith("evaluate log_"):
        m = re.match(r"evaluate log_(\d+)\((\d+)\) - (\d+) × log_(\d+)\((\d+)\)", t)
        a, b, c, d, e = map(int, m.groups())
        return near(float(F(str(k))), math.log(b, a) - c * math.log(e, d))
    if t.startswith("evaluate "):
        return near(float(F(str(k))), ev(t[9:]))
    if t.startswith("expand ") or t.startswith("multiply out "):
        body = t.split(" ", 1)[1] if t.startswith("expand ") else t[len("multiply out "):]
        if t.startswith("multiply"):
            c = lambda s: eval(re.sub(r"(\d)i", r"\1j", s).replace(")(", ")*("))
            return c(body) == c("(" + (str(k) if "i" in str(k) else str(k)) + ")")
        return all(near(ev(body, x=x), ev(str(k), x=x)) for x in (-2, 0.5, 3, 7))
    if t.startswith("find both"):
        e = t.split("solutions of ")[1].split(" = 0")[0]
        v = vals(k)
        return len(v) == 2 and not near(v[0], v[1]) and all(abs(ev(e, x=r)) < 1e-6 for r in v)
    if t.startswith("simplify "):
        return near(ev(str(k)), ev(t[9:]))
    if t.startswith("given f(x)"):
        m = re.match(r"given f\(x\) = (.+) and g\(x\) = (.+), find f\(g\((-?\d+)\)\)", t)
        return near(float(F(str(k))), ev(m[1], x=ev(m[2], x=int(m[3]))))
    if t.startswith("find x when"):
        m = re.match(r"find x when (\d+)\^\((.+)\) = (\d+)", t)
        return near(int(m[1]) ** ev(m[2], x=float(F(str(k)))), int(m[3]))
    if t.startswith("solve for x and y"):
        x, y = vals(k)
        return all(near(ev(e.split("=")[0].replace("x ", "x ").replace("y", "*y"), x=x, y=y), int(e.split("=")[1]))
                   for e in t.split(": ")[1].split(" and "))
    if t.startswith("the sum to infinity"):
        a, b, _ = (F(v) for v in t.split("terms ")[1].split(", "))
        return near(float(F(str(k))), sum(float(a) * float(b / a) ** n for n in range(200)))
    if t.startswith("the limit"):
        m = re.match(r"the limit as x tends to (\S+) of \((.+)\) / \((.+)\)", t)
        x = 1e7 if m[1] == "infinity" else int(m[1]) + 1e-6
        return near(float(F(str(k))), ev(m[2], x=x) / ev(m[3], x=x), 1e-4)
    if t.startswith("differentiate"):
        body = t[14:].replace(" with respect to x", "")
        return all(near(ev(str(k), x=x), deriv(lambda z: ev(body, x=z), x)) for x in (-0.7, 0.3, 1.1))
    if t.startswith("the integral"):
        m = re.match(r"the integral of \((.+)\) dx from x = (-?\d+) to x = (-?\d+)", t)
        a, b = int(m[2]), int(m[3])
        h = (b - a) / 200
        s = sum((1 if i in (0, 200) else 4 if i % 2 else 2) * ev(m[1], x=a + i * h) for i in range(201)) * h / 3
        return near(float(F(str(k))), s)
    if t.startswith("find the antiderivative"):
        return t.split(" of ", 1)[1].replace(" (include the constant C)", "") == str(k)
    if t.startswith("the determinant"):
        m = rows(t)
        det = sum(m[0][i] * (m[1][(i + 1) % 3] * m[2][(i + 2) % 3] - m[1][(i + 2) % 3] * m[2][(i + 1) % 3]) for i in range(3))
        return det == int(k)
    if t.startswith("the product AB"):
        a1, a2, b1, b2 = rows(t)
        return vals(k) == [sum(a[j] * (b1, b2)[j][c] for j in range(2)) for a in (a1, a2) for c in (0, 1)]
    if t.startswith("both eigenvalues"):
        (a, b), (c, d) = rows(t)
        return all((a - v) * (d - v) - b * c == 0 for v in vals(k)) and sum(vals(k)) == a + d
    if t.startswith("a bag"):
        r, b = map(int, re.findall(r"(\d+) (?:red|blue)", t))
        balls = "r" * r + "b" * b
        pairs = [balls[i] + balls[j] for i in range(len(balls)) for j in range(len(balls)) if i != j]
        kind = t.split("probability of ")[1]
        hit = {"both red": lambda p: p == "rr", "at least one red": lambda p: "r" in p,
               "one of each colour": lambda p: p in ("rb", "br")}[kind]
        return F(str(k)) == F(sum(map(hit, pairs)), len(pairs))
    if t.startswith("the remainder"):
        a, n, m = map(int, re.findall(r"\d+", t))
        return int(k) == a ** n % m
    if t.startswith("the inverse"):
        a, m = map(int, re.findall(r"\d+", t)[:2])
        return 0 < int(k) < m and a * int(k) % m == 1
    if t.startswith("for f(x, y)"):
        m = re.match(r"for f\(x, y\) = (.+), give df/dx then df/dy at x = (-?\d+), y = (-?\d+)", t)
        e = m[1].replace("x^2 y", "*x^2*y").replace("y^3", "*y^3").replace("x y", "*x*y")
        e = e[1:] if e.startswith("*") else e
        x, y = int(m[2]), int(m[3])
        gx, gy = vals(k)
        return near(gx, deriv(lambda z: ev(e, x=z, y=y), x)) and near(gy, deriv(lambda z: ev(e, x=x, y=z), y))
    if t.startswith("solve dy/dx"):
        c, a = map(int, re.findall(r"-?\d+", t)[:1] + re.findall(r"y\(0\) = (-?\d+)", t))
        y = lambda x: ev(str(k), x=x)
        return near(y(0), a) and all(near(deriv(y, x), c * y(x)) for x in (-0.4, 0.3))
    if t.startswith("solve y''"):
        m = re.match(r"solve y''(?: ([+-]) (\d+)y')? ([+-]) (\d+)y = 0 with y\(0\) = (-?\d+) and y'\(0\) = (-?\d+)", t)
        p = 0 if not m[1] else int(m[1] + m[2])
        q = int(m[3] + m[4])
        y = lambda x: ev(str(k), x=x)
        d2 = lambda x: (y(x + 1e-4) - 2 * y(x) + y(x - 1e-4)) / 1e-8
        return near(y(0), int(m[5])) and near(deriv(y, 0), int(m[6])) and all(
            abs(d2(x) + p * deriv(y, x) + q * y(x)) < 1e-2 * max(1, abs(y(x)) * 20) for x in (-0.3, 0.2))
    raise AssertionError(t)


def antideriv_text(key):
    """A right antiderivative written by hand from the integrand terms (independent of the grader's derivative)."""
    m = re.match(r"(-?\d*)x\^2 ([+-]) (\d+) ([+-]) (\d+)\*e\^\((-?\d+)x\)", str(key))
    a = int(m[1] + "1" if m[1] in ("", "-") else m[1])
    b, c, k = int(m[2] + m[3]), int(m[4] + m[5]), int(m[6])
    return f"{F(a, 3)}*x^3 + {b}x + {F(c, k)}e^({k}x) + C".replace("+ -", "- ")


def right_forms(k):
    s, mode = str(k), k.mode
    if mode == "antideriv":
        return [antideriv_text(k), "F(x) = " + antideriv_text(k)]
    out = [s, " " + s + "."]
    if mode == "num":
        out += [f"x = {s}", f"1 + 1 = {s}"]
    if mode in ("set", "roots"):
        out.append(" or ".join(f"x = {p}" for p in reversed(s.split(", "))))
    if mode == "surd":
        out.append(s.replace("*sqrt(", "√").replace("sqrt(", "√").rstrip(")"))
    if mode == "expr":
        out.append("y = " + s.replace("*", ""))
    return out


def wrong_forms(k, text):
    s, mode = str(k), k.mode
    out = ["", "I do not know", text, f"{s} 7", f"the answer is {s}"]
    if mode in ("num", "list", "set"):
        p = s.split(", ")
        for i in range(len(p)):
            for d in (1, -1):
                q = list(p)
                q[i] = str(F(q[i]) + d)
                out.append(", ".join(q))
        out += [s + ", 3", ", ".join(p[:-1]), f"{s} + 0", f"0, {s}"]
        if mode == "list" and p != p[::-1]:
            out.append(", ".join(p[::-1]))
        if any(F(v) for v in p):
            out.append(", ".join(str(-F(v)) for v in p) if sorted(-F(v) for v in p) != sorted(map(F, p)) else "99991")
    elif mode == "roots":
        a = s.split(", ")[0]
        out += [a, f"{a}, {a}", s.replace("sqrt(", "sqrt(1+"), "1.5, -2.5"]
    elif mode == "surd":
        out += [f"-({s})" if not s.startswith("-") else s[1:], s + " + 1", "2*" + s, "1.414"]
    elif mode == "antideriv":
        r = antideriv_text(k)
        out += [r.replace(" + C", ""), "x + " + r, r.replace("+ C", "+ C*x"), s + " + C"]
    else:
        out += [f"{s} + 1", f"2*({s})", f"-({s})", s + " + x"]
    return out


def main():
    random.seed(1379)
    N = 400
    for lv in range(18, 41):
        for _ in range(N):
            t, k = md._gen(lv)
            check(oracle(t, k), f"L{lv} key wrong: {t} -> {k}")
            for a in right_forms(k):
                check(md.grade(a, k), f"L{lv} right answer failed: {t} :: {a!r} (key {k})")
            for a in wrong_forms(k, t):
                check(not md.grade(a, k), f"L{lv} WRONG ANSWER PASSED: {t} :: {a!r} (key {k})")
            if FAILS > 15:
                return
    # form rules and hostile input
    for a, k in (("2/4", ml.Key("1/2")), ("0.5", ml.Key("1/2")), ("1/3+1/6", ml.Key("1/2")),
                 ("(x+2)(x+3)", ml.Key("x^2 + 5x + 6", "expand")), ("x^2+2x+3x+6", ml.Key("x^2 + 5x + 6", "expand")),
                 ("sqrt(12)", ml.Key("2*sqrt(3)", "surd")), ("9^9^9^9", ml.Key("5", "expr")),
                 ("__import__('os')", ml.Key("5", "expr")), ("(" * 200, ml.Key("5", "expr"))):
        check(not md.grade(a, k), f"form rule: {a[:30]!r} passed for {k}")
    for a, k in (("2√3", ml.Key("2*sqrt(3)", "surd")), ("x² + 5x + 6", ml.Key("x^2 + 5x + 6", "expand")),
                 ("(-3 ± √29)/2", ml.Key("(-3 + sqrt(29))/2, (-3 - sqrt(29))/2", "roots")),
                 ("-3/2 + sqrt(29)/2, -3/2 - sqrt(29)/2", ml.Key("(-3 + sqrt(29))/2, (-3 - sqrt(29))/2", "roots")),
                 ("6x(x^2+1)^2", ml.Key("6*x*(x^2 + 1)^2", "expr")), ("\\frac{1}{2}x", ml.Key("x/2", "expr"))):
        check(md.grade(a, k), f"form rule: {a!r} failed for {k}")
    for lv in range(18, 41):
        p = {"text": "q", "answer": md._gen(lv)[1], "level": lv}
        schema, q, tok = md.ask(p)
        check(tok == 2500 and "just the digits" not in schema and q.endswith("q"), f"L{lv} ask()")
    check(md.ask({"text": "2 + 2", "answer": 4, "level": 1})[1:] == ("Work this out step by step, showing every step: 2 + 2 = ?", 900), "old levels unchanged")

    tmp = Path(tempfile.mkdtemp(prefix="d1380_"))
    md._STATE, md._LOG, mw._LOG = tmp / "s.json", tmp / "l.jsonl", tmp / "marked.jsonl"
    # ladder: climbs 18 -> 40, stops; a level he cannot do holds him, and 38/40 later still lifts him
    md._STATE.write_text(json.dumps({"level": 18, "window": []}), encoding="utf-8")
    for lv in range(18, 41):
        for _ in range(md.ADVANCE_WINDOW):
            d = md.record(lv, True)
    check(d["level"] == 40, "ladder tops out at 40")
    md._STATE.write_text(json.dumps({"level": 25, "window": []}), encoding="utf-8")
    for _ in range(400):
        d = md.record(25, False)
    check(d["level"] == 25, "a run of misses holds the level (no demotion)")
    for _ in range(38):
        d = md.record(25, True)
    check(d["level"] == 26, "after misses, 38 of the last 40 still advances")

    stored = []
    hb.store_fragment = lambda **kw: stored.append(kw["content"])
    profile.guard_path = lambda p: p
    long = "x" * 3000
    hb.after_thought_marked_work("arithmetic", {"text": "2 + 2", "answer": 4, "level": 1}, "4", True, "4")
    check(not stored, "a right sum adds no second memory")
    hb.after_thought_marked_work("arithmetic", {"text": "2 + 3", "answer": 5, "level": 1}, long, False, "5")
    check(len(stored) == 1 and long in stored[0] and "The answer it holds: 5" in stored[0], "a miss is handed back whole")
    hb.after_thought_marked_lesson("composition", {"task": "t", "piece": "my piece", "teacher": [
        "[teacher] About my writing piece: fine. (If I disagree, I can begin a thought.)", "My school report: twice"]})
    row = mw.recent("writing")
    check("About my writing piece" in row and "school report" not in row and "If I disagree" not in row, "teacher word only")
    check(len(stored) == 1, "writing adds no second memory")
    for i in range(5):
        mw.add("arithmetic", f"sum {i}", "1", level=1, correct=True)
    r = mw.recent("arithmetic", 1)
    check("sum 4" in r and "sum 2" in r and "sum 1" not in r, "last three, same kind and level")
    q = dsr.rating_user_prompt("9 + 9", "mathematics", 1)
    check("sum 4" in q and q.rstrip().endswith("How likely are you to get it right?"), "rating prompt carries the record")
    check(not re.search(r"\d+ of \d+|\d+%|accuracy", q), "no totals or rates")
    check(dsr.rating_user_prompt("9 + 9", "mathematics", 7).startswith("The exercise"), "no record, old prompt")


main()
random.seed(40)
for lv in range(18, 41):
    t, k = md._gen(lv)
    print(f"L{lv}: {t}  ->  {k}")
print("ALL OK" if not FAILS else f"{FAILS} FAILED")
sys.exit(1 if FAILS else 0)
