"""Recompute every `sum` of a DuX1 volume with the standard library only (D-1130 change 4).
No repo imports. RFC 8785 for a volume whose header requires `canon_jcs`, the older rule (py1) otherwise.
Usage: python -I verify_sums.py VOLUME.dux1   -> prints "ok N" and exits 0, or "bad LINE ..." and exits 1."""
import hashlib
import json
import sys
from decimal import Decimal


def num(x):
    if isinstance(x, int):
        return str(x)
    if x == 0:
        return "0"
    t = Decimal(repr(abs(x))).as_tuple()
    n = len(t.digits) + t.exponent                  # value = 0.DIGITS * 10**n
    ds = "".join(map(str, t.digits)).rstrip("0")
    k = len(ds)
    if k <= n <= 21:
        s = ds + "0" * (n - k)
    elif 0 < n <= 21:
        s = ds[:n] + "." + ds[n:]
    elif -6 < n <= 0:
        s = "0." + "0" * -n + ds
    else:
        e = n - 1
        s = ds[0] + ("." + ds[1:] if k > 1 else "") + "e" + ("+" if e >= 0 else "-") + str(abs(e))
    return ("-" if x < 0 else "") + s


def jcs(v):
    if v is True or v is False or v is None:
        return {True: "true", False: "false", None: "null"}[v]
    if isinstance(v, (int, float)):
        return num(v)
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list):
        return "[" + ",".join(map(jcs, v)) + "]"
    return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + jcs(v[k])
                          for k in sorted(v, key=lambda k: k.encode("utf-16-be"))) + "}"


def main(path):
    bad, n = [], 0
    with open(path, "rb") as f:
        head = json.loads(f.readline())
        rule = jcs if "canon_jcs" in head.get("requires", []) else (
            lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False))
        for i, raw in enumerate(f, 2):
            rec = json.loads(raw)
            body = {k: v for k, v in rec.items() if k != "sum"}
            n += 1
            if rec["sum"] != hashlib.sha256(rule(body).encode("utf-8")).hexdigest()[:16]:
                bad.append(i)
    print("bad " + " ".join(map(str, bad)) if bad else "ok %d" % n)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
