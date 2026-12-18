"""
Maths ladder levels 18-40 (founder ruling D-1379, 2026-12-09), school algebra up to university work, and the exact
grader for them. No model anywhere: problems are generated here, and his answer is read by a small parser into exact
form (rational numbers, square roots, i, polynomials in x and y, e^(kx), the constant C) and compared term by term.
No floating point, no eval, no "the right number appears somewhere": the WHOLE answer must parse and match.

Answer modes (Key.mode): num (whole number or fraction in lowest terms), list (nums, in order), set (nums, any order),
roots (surd values, any order), surd (one k*sqrt(n), n square-free), expand (multiplied out, like terms collected),
expr (any equal expression), antideriv (his derivative must equal the integrand, with + C).

Proofs are not set: no code check of a written proof is exact.
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction

MIN_LEVEL, MAX_LEVEL = 18, 40


class Key(str):
    """The true answer as text, carrying how it is to be read."""
    mode: str = "num"

    def __new__(cls, text, mode="num"):
        s = super().__new__(cls, text)
        s.mode = mode
        return s


FORMAT = {
    "num": "one whole number or one fraction in lowest terms such as -3/4, nothing else",
    "list": "the numbers in the order asked, separated by commas (whole numbers or fractions in lowest terms)",
    "set": "every value, separated by commas (whole numbers or fractions in lowest terms)",
    "roots": "both values separated by a comma, exact, writing square roots as sqrt(5), no decimals",
    "surd": "one term written like 7*sqrt(3), no decimals",
    "expand": "multiplied out with like terms collected, no brackets",
    "expr": "one expression in plain text, writing powers as x^2 and exponentials as e^(3x), no decimals",
    "antideriv": "one expression in plain text ending with + C, writing powers as x^2 and exponentials as e^(3x)",
}


# --- exact algebra: {(radicand, ((symbol, power), ...)): Fraction} ---------------------------------------------

def _term(coef, rad=1, syms=()):
    coef = Fraction(coef)
    d = {k: v for k, v in dict(syms).items() if v}
    if "i" in d:                                         # i^2 = -1
        p = d.pop("i") % 4
        if p in (2, 3):
            coef = -coef
        if p % 2:
            d["i"] = 1
    return {(rad, tuple(sorted(d.items()))): coef} if coef else {}


def _add(a, b, sign=1):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0) + sign * v
        if not out[k]:
            del out[k]
    return out


def _mul(a, b):
    out: dict = {}
    if len(a) * len(b) > 2000:
        raise ValueError("too big")
    for (r1, s1), c1 in a.items():
        for (r2, s2), c2 in b.items():
            g = math.gcd(r1, r2)
            syms = dict(s1)
            for k, v in s2:
                syms[k] = syms.get(k, 0) + v
            out = _add(out, _term(c1 * c2 * g, (r1 // g) * (r2 // g), syms))
    return out


def _inv(a):
    if len(a) == 1:
        (r, s), c = next(iter(a.items()))
        return _term(Fraction(1) / (c * r), r, {k: -v for k, v in s})
    if len(a) == 2:                                      # a + b*sqrt(n) or a + b*i: use the conjugate
        keys = sorted(a, key=lambda k: (k != (1, ()), k))
        conj = {keys[0]: a[keys[0]], keys[1]: -a[keys[1]]}
        bottom = _mul(a, conj)
        if len(bottom) == 1:
            return _mul(conj, _inv(bottom))
    raise ValueError("cannot divide by that")


def _const(v):
    if not v:
        return Fraction(0)
    if list(v) != [(1, ())]:
        raise ValueError("not a plain number")
    return v[(1, ())]


def _sqrt(v):
    q = _const(v)
    if q < 0 or q.numerator * q.denominator > 10 ** 12:
        raise ValueError("bad root")
    n, out, f = q.numerator * q.denominator, 1, 2
    while f * f <= n:
        while n % (f * f) == 0:
            n //= f * f
            out *= f
        f += 1
    return _term(Fraction(out, q.denominator), n or 1) if q else {}


def _exp(v):
    """e^(k x) with whole k; e^0 = 1."""
    if not v:
        return _term(1)
    if list(v) != [(1, (("x", 1),))] or v[(1, (("x", 1),))].denominator != 1:
        raise ValueError("unsupported exponent")
    return _term(1, 1, {"E": int(v[(1, (("x", 1),))])})


_SUP = {"²": "^2", "³": "^3", "⁴": "^4", "⁵": "^5"}


def normalise(s: str) -> str:
    s = str(s or "").strip().rstrip(".").replace("$", "").replace("\\left", "").replace("\\right", "")
    s = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", s)
    s = s.replace("\\sqrt", "sqrt").replace("\\cdot", "*").replace("\\times", "*").replace("\\pm", "±")
    s = s.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    s = s.replace("**", "^").replace("{", "(").replace("}", ")")
    for k, v in _SUP.items():
        s = s.replace(k, v)
    s = re.sub(r"√\s*(\d+)", r"sqrt(\1)", s).replace("√", "sqrt")
    return s.strip()


def parse(text: str) -> dict:
    """His expression → exact value. Raises ValueError on anything it cannot read exactly."""
    s = normalise(text)
    if not s or len(s) > 300:
        raise ValueError("empty or too long")
    toks = re.findall(r"\d+(?:\.\d+)?|sqrt|exp|[A-Za-z]|\S", s)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else ""

    def take(want=None):
        nonlocal pos
        t = peek()
        if not t or (want and t != want):
            raise ValueError("unexpected end or symbol")
        pos += 1
        return t

    def expr():
        v = term()
        while peek() in ("+", "-"):
            sign = 1 if take() == "+" else -1
            v = _add(v, term(), sign)
        return v

    def term():
        v = factor()
        while True:
            t = peek()
            if t == "*":
                take()
                v = _mul(v, factor())
            elif t == "/":
                take()
                v = _mul(v, _inv(factor()))
            elif t and (t[0].isalpha() or t == "("):      # 3x, 2sqrt(5), (x+1)(x-2)
                v = _mul(v, factor())
            else:
                return v

    def factor():
        if peek() == "-":
            take()
            return _mul(_term(-1), factor())
        if peek() == "+":
            take()
            return factor()
        if peek() == "e":
            take()
            if peek() != "^":
                raise ValueError("bare e")
            take()
            return _exp(factor())
        v = atom()
        if peek() == "^":
            take()
            n = _const(factor())
            if n.denominator != 1 or abs(n) > 20:
                raise ValueError("unsupported power")
            base = v if n >= 0 else _inv(v)
            v = _term(1)
            for _ in range(abs(int(n))):
                v = _mul(v, base)
        return v

    def atom():
        t = take()
        if t[0].isdigit():
            if len(t) > 15:
                raise ValueError("number too long")
            return _term(Fraction(t))
        if t == "(":
            v = expr()
            take(")")
            return v
        if t in ("sqrt", "exp"):
            take("(")
            v = expr()
            take(")")
            return _sqrt(v) if t == "sqrt" else _exp(v)
        if t in ("x", "y", "C", "i"):
            return _term(1, 1, {t: 1})
        raise ValueError(f"unknown symbol {t!r}")

    v = expr()
    if pos != len(toks):
        raise ValueError("trailing text")
    return v


def derivative(v: dict) -> dict:
    out: dict = {}
    for (r, s), c in v.items():
        d = dict(s)
        n, k = d.get("x", 0), d.get("E", 0)
        if n:
            out = _add(out, _term(c * n, r, {**d, "x": n - 1}))
        if k:
            out = _add(out, _term(c * k, r, d))
    return out


# --- reading his answer ------------------------------------------------------------------------------------------

def _after_equals(s: str) -> str:
    return s.rsplit("=", 1)[-1].strip()


def _items(response: str) -> list[str]:
    s = normalise(response)
    s = re.sub(r"\s+(?:and|or)\s+", ",", s).replace(";", ",")
    if s[:1] in "([" and s[-1:] in ")]" and "," in s and s[1:-1].count("(") == s[1:-1].count(")"):
        s = s[1:-1]
    out: list[str] = []
    for part in s.split(","):
        p = _after_equals(part)
        if "±" in p:
            out += [p.replace("±", "+", 1), p.replace("±", "-", 1)]
        else:
            out.append(p)
    return out


_NUM = re.compile(r"-?\d+(/\d+)?")


def _number(item: str) -> Fraction:
    t = item.replace(" ", "")
    if not _NUM.fullmatch(t) or len(t) > 60:
        raise ValueError("not a plain number or fraction")
    f = Fraction(t)
    if "/" in t:
        p, q = t.split("/")
        if math.gcd(int(p), int(q)) != 1 or int(q) == 1:
            raise ValueError("not in lowest terms")
    return f


def _canon(v: dict):
    return tuple(sorted(v.items()))


def grade(response: str, key: Key) -> bool:
    """Is his whole answer exactly the true one, in the form asked? Anything unreadable is not passed."""
    mode = getattr(key, "mode", "num")
    bare = re.sub(r"sqrt|exp|and|or", " ", normalise(response))
    if len(bare) > 300 or re.search(r"[A-Za-z]{3,}", bare):    # words: a restated question ("... to x = 1") is no answer
        return False
    try:
        if mode in ("num", "list", "set", "roots"):
            read = (lambda t: _canon(parse(t))) if mode == "roots" else _number
            mine = [read(t) for t in _items(response)]
            true = [read(t) for t in _items(str(key))]
            return mine == true if mode in ("num", "list") else sorted(mine) == sorted(true)
        text = _after_equals(normalise(response))
        if mode == "surd":
            m = re.fullmatch(r"-?(\d+\*?)?sqrt\((\d+)\)", text.replace(" ", ""))
            if not m or list(_sqrt(_term(int(m.group(2))))) != [(int(m.group(2)), ())]:
                return False
        v = parse(text)
        if mode == "antideriv":
            consts = [(k, c) for k, c in v.items() if "C" in dict(k[1])]
            if len(consts) != 1 or consts[0][0] != (1, (("C", 1),)):
                return False
            return derivative(v) == parse(str(key))
        if mode == "expand":
            if "(" in re.sub(r"e\^\([^()]*\)", "", text):
                return False
            written = len([t for t in re.split(r"(?<![\^(\s])\s*[+-]|(?<=\s)[+-]", text.strip()) if t.strip()])
            if written != len(v):
                return False
        return v == parse(str(key))
    except (ValueError, ZeroDivisionError, OverflowError, RecursionError):
        return False


# --- generators: each returns (problem text, Key) ----------------------------------------------------------------

def _poly(coefs: list) -> str:
    """Highest power first, e.g. [3, 0, -2] → '3x^2 - 2'."""
    out = ""
    n = len(coefs) - 1
    for i, c in enumerate(coefs):
        p = n - i
        if not c:
            continue
        body = ("" if abs(c) == 1 and p else str(abs(c))) + ("x" if p else "") + (f"^{p}" if p > 1 else "")
        out += (f" {'-' if c < 0 else '+'} " if out else ("-" if c < 0 else "")) + body
    return out or "0"


def _nz(lo, hi):
    return random.choice([v for v in range(lo, hi + 1) if v])


def _s(v) -> str:
    return str(Fraction(v))


def _l18():                              # fractions
    a, b, c, d, e, f = (random.randint(1, 9), random.randint(2, 9), random.randint(1, 9),
                        random.randint(2, 9), random.randint(1, 9), random.randint(2, 9))
    op = random.choice("+-")
    val = Fraction(a, b) + (1 if op == "+" else -1) * Fraction(c, d) * Fraction(e, f)
    return f"evaluate {a}/{b} {op} {c}/{d} × {e}/{f}", Key(_s(val))


def _l19():                              # expanding two brackets
    a, b, c, d = random.randint(2, 6), _nz(-9, 9), random.randint(1, 6), _nz(-9, 9)
    return (f"expand ({_poly([a, b])})({_poly([c, d])})",
            Key(_poly([a * c, a * d + b * c, b * d]), "expand"))


def _l20():                              # quadratics that factorise
    p, q = random.sample([v for v in range(-9, 10) if v], 2)
    return f"find both solutions of {_poly([1, -(p + q), p * q])} = 0", Key(f"{p}, {q}", "set")


def _l21():                              # surds
    r = random.choice((2, 3, 5, 6, 7))
    a, b = random.randint(2, 7), random.randint(2, 7)
    op = random.choice("+-") if a != b else "+"
    k = a + b if op == "+" else a - b
    ks = {1: "", -1: "-"}.get(k, f"{k}*")
    return f"simplify sqrt({a * a * r}) {op} sqrt({b * b * r})", Key(f"{ks}sqrt({r})", "surd")


def _l22():                              # quadratics with irrational roots
    while True:
        b, c = _nz(-9, 9), _nz(-9, 9)
        d = b * b - 4 * c
        if d > 0 and math.isqrt(d) ** 2 != d:
            break
    return (f"find both exact solutions of {_poly([1, b, c])} = 0",
            Key(f"({-b} + sqrt({d}))/2, ({-b} - sqrt({d}))/2", "roots"))


def _l23():                              # functions composed
    a, b, c, t = random.randint(2, 5), _nz(-9, 9), _nz(-9, 9), _nz(-6, 6)
    g = t + c
    return (f"given f(x) = {_poly([a, 0, b])} and g(x) = {_poly([1, c])}, find f(g({t}))", Key(_s(a * g * g + b)))


def _l24():                              # logarithms
    b1, b2 = random.choice((2, 3, 5)), random.choice((2, 3, 5))
    m, n, k = random.randint(2, 6), random.randint(2, 4), random.randint(2, 4)
    if random.random() < 0.5:
        return f"evaluate log_{b1}({b1 ** m}) - {k} × log_{b2}({b2 ** n})", Key(_s(m - k * n))
    c = _nz(-5, 5)
    return f"find x when {b1}^({_poly([k, c])}) = {b1 ** (k * m + c) if k * m + c >= 0 else 1}", \
        Key(_s(m if k * m + c >= 0 else Fraction(-c, k)))


def _l25():                              # two equations, two unknowns
    while True:
        x, y = _nz(-9, 9), _nz(-9, 9)
        a, b, c, d = _nz(-6, 6), _nz(-6, 6), _nz(-6, 6), _nz(-6, 6)
        if a * d - b * c:
            break
    eq = lambda p, q: f"{p}x {'+' if q > 0 else '-'} {abs(q)}y = {p * x + q * y}"
    return f"solve for x and y (give x then y): {eq(a, b)} and {eq(c, d)}", Key(f"{x}, {y}", "list")


def _l26():                              # geometric series to infinity
    a = random.randint(2, 60)
    r = Fraction(random.choice([v for v in range(-3, 4) if v]), random.randint(4, 7))
    t = [Fraction(a), a * r, a * r * r]
    terms = ", ".join(_s(v) for v in t)
    return f"the sum to infinity of the geometric series with first three terms {terms}", Key(_s(a / (1 - r)))


def _l27():                              # limits
    if random.random() < 0.5:
        a, b = _nz(-9, 9), _nz(-9, 9)
        return (f"the limit as x tends to {a} of ({_poly([1, b - a, -a * b])}) / ({_poly([1, -a])})", Key(_s(a + b)))
    a, b, c, d = _nz(-9, 9), _nz(-9, 9), random.randint(2, 9), _nz(-9, 9)
    return (f"the limit as x tends to infinity of ({_poly([a, b, 1])}) / ({_poly([c, 0, d])})", Key(_s(Fraction(a, c))))


def _l28():                              # derivatives of polynomials
    cs = [_nz(-7, 7) for _ in range(5)]
    return (f"differentiate {_poly(cs)} with respect to x",
            Key(_poly([cs[0] * 4, cs[1] * 3, cs[2] * 2, cs[3]]), "expr"))


def _l29():                              # product and chain rules
    a, b, n = random.randint(2, 5), _nz(-6, 6), random.randint(3, 4)
    if random.random() < 0.5:
        return (f"differentiate ({_poly([a, 0, b])})^{n} with respect to x",
                Key(f"{n * 2 * a}*x*({_poly([a, 0, b])})^{n - 1}", "expr"))
    k, m = _nz(-4, 4), random.randint(2, 3)
    return (f"differentiate x^{m} × e^({_poly([k, 0])}) with respect to x",
            Key(f"({m}*x^{m - 1} + {k}*x^{m})*e^({k}x)", "expr"))


def _l30():                              # definite integrals
    a, b, c = _nz(-6, 6), _nz(-6, 6), _nz(-6, 6)
    lo = random.randint(-2, 1)
    hi = lo + random.randint(1, 3)
    F = lambda x: Fraction(a * x ** 3, 3) + Fraction(b * x ** 2, 2) + c * x
    return f"the integral of ({_poly([a, b, c])}) dx from x = {lo} to x = {hi}", Key(_s(F(hi) - F(lo)))


def _l31():                              # antiderivatives, including e^(kx)
    a, b, k, m = _nz(-6, 6), _nz(-8, 8), random.choice((2, 3, 4, -2)), random.choice((-5, -4, -3, -2, 2, 3, 4, 5))
    f = f"{_poly([a, 0, b])} {'+' if m > 0 else '-'} {abs(m)}*e^({k}x)"
    return f"find the antiderivative of {f} (include the constant C)", Key(f, "antideriv")


def _l32():                              # determinants
    m = [[random.randint(-5, 5) for _ in range(3)] for _ in range(3)]
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    rows = ", ".join("[" + ", ".join(map(str, r)) + "]" for r in m)
    return f"the determinant of the 3 by 3 matrix with rows {rows}", Key(_s(det))


def _l33():                              # matrix product
    a, b, c, d, e, f, g, h = (_nz(-7, 7) for _ in range(8))
    out = (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)
    return (f"the product AB where A has rows [{a}, {b}], [{c}, {d}] and B has rows [{e}, {f}], [{g}, {h}] "
            "(give the four entries row by row)", Key(", ".join(map(str, out)), "list"))


def _l34():                              # eigenvalues, built from them
    l1, l2 = random.sample(range(-6, 10), 2)
    b = _nz(-4, 4)
    p = _nz(-4, 4)                       # A = [[l1 + b p, b], [p (l2 - l1 - b p), l2 - b p]]
    return (f"both eigenvalues of the matrix with rows [{l1 + b * p}, {b}], [{p * (l2 - l1 - b * p)}, {l2 - b * p}]",
            Key(f"{l1}, {l2}", "set"))


def _l35():                              # probability without replacement
    r, b = random.randint(3, 9), random.randint(3, 9)
    n = r + b
    kind = random.choice(("both red", "at least one red", "one of each colour"))
    val = {"both red": Fraction(r * (r - 1), n * (n - 1)),
           "at least one red": 1 - Fraction(b * (b - 1), n * (n - 1)),
           "one of each colour": Fraction(2 * r * b, n * (n - 1))}[kind]
    return (f"a bag holds {r} red and {b} blue balls; two are drawn without replacement; the probability of "
            f"{kind}", Key(_s(val)))


def _l36():                              # modular arithmetic
    if random.random() < 0.5:
        m = random.choice((11, 13, 17, 19, 23, 29))
        a, n = random.randint(2, 9), random.randint(40, 300)
        return f"the remainder when {a}^{n} is divided by {m}", Key(_s(pow(a, n, m)))
    m = random.choice((23, 26, 29, 31, 37, 41, 43))
    while True:
        a = random.randint(3, m - 2)
        if math.gcd(a, m) == 1:
            break
    return f"the inverse of {a} modulo {m} (the number from 1 to {m - 1})", Key(_s(pow(a, -1, m)))


def _l37():                              # complex numbers
    a, b, c, d = _nz(-7, 7), _nz(-7, 7), _nz(-7, 7), _nz(-7, 7)
    cx = lambda p, q: f"{p} {'+' if q > 0 else '-'} {abs(q)}i"
    re_, im = a * c - b * d, a * d + b * c
    key = cx(re_, im) if re_ and im else (str(re_) if re_ else f"{im}i")
    return f"multiply out ({cx(a, b)})({cx(c, d)})", Key(key, "expand")


def _l38():                              # partial derivatives at a point
    a, b, c = (random.choice((-5, -4, -3, -2, 2, 3, 4, 5)) for _ in range(3))
    x, y = _nz(-4, 4), _nz(-4, 4)
    sg = lambda v: f"{'+' if v > 0 else '-'} {abs(v)}"
    return (f"for f(x, y) = {a}x^2 y {sg(b)}y^3 {sg(c)}x y, give df/dx then df/dy at x = {x}, y = {y}",
            Key(f"{2 * a * x * y + c * y}, {a * x * x + 3 * b * y * y + c * x}", "list"))


def _l39():                              # differential equations with starting values
    if random.random() < 0.5:
        k, a = random.choice((-5, -4, -3, -2, 2, 3, 4, 5)), _nz(-9, 9)
        return (f"solve dy/dx = {k}y with y(0) = {a}; give y as a function of x", Key(f"{a}*e^({k}x)", "expr"))
    r1, r2 = random.sample([v for v in range(-4, 5) if v], 2)
    A, B = _nz(-5, 5), _nz(-5, 5)
    s, p = r1 + r2, r1 * r2
    mid = "" if not s else f" {'-' if s > 0 else '+'} {abs(s)}y'"
    return (f"solve y''{mid} {'+' if p > 0 else '-'} {abs(p)}y = 0 with y(0) = {A + B} and y'(0) = {A * r1 + B * r2}; "
            "give y as a function of x", Key(f"{A}*e^({r1}x) + {B}*e^({r2}x)", "expr"))


def _l40():                              # mixed capstone
    return random.choice((_l29, _l31, _l34, _l36, _l39))()


_GEN = {n: globals()[f"_l{n}"] for n in range(MIN_LEVEL, MAX_LEVEL + 1)}


def generate(level: int) -> tuple[str, Key]:
    return _GEN[min(max(level, MIN_LEVEL), MAX_LEVEL)]()
