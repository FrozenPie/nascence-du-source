"""RFC 8785 canonical JSON, carried over unchanged from scripts/dux1/journal.py (`canon_jcs`)."""
import json


def _jcs_number(x):
    if isinstance(x, int):
        if abs(x) > 2 ** 53:
            raise ValueError("integer beyond 2**53 cannot be written under RFC 8785; store it as a string")
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        raise ValueError("NaN and infinity are not JSON")
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    mant, _, e = repr(abs(x)).partition("e")
    ip, _, fp = mant.partition(".")
    ds = ip + fp
    lead = len(ds) - len(ds.lstrip("0"))
    n = len(ip) + (int(e) if e else 0) - lead
    ds = ds.strip("0")
    k = len(ds)
    if k <= n <= 21:
        out = ds + "0" * (n - k)
    elif 0 < n <= 21:
        out = ds[:n] + "." + ds[n:]
    elif -6 < n <= 0:
        out = "0." + "0" * (-n) + ds
    else:
        ex = n - 1
        out = (ds if k == 1 else ds[0] + "." + ds[1:]) + "e" + ("+" if ex >= 0 else "-") + str(abs(ex))
    return sign + out


def canon_jcs(obj):
    if obj is True:
        return "true"
    if obj is False:
        return "false"
    if obj is None:
        return "null"
    if isinstance(obj, (int, float)):
        return _jcs_number(obj)
    if isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    if isinstance(obj, (list, tuple)):
        return "[" + ",".join(canon_jcs(v) for v in obj) + "]"
    if isinstance(obj, dict):
        return "{" + ",".join(json.dumps(k, ensure_ascii=False) + ":" + canon_jcs(obj[k])
                              for k in sorted(obj, key=lambda k: k.encode("utf-16-be", "surrogatepass"))) + "}"
    raise TypeError("not a JSON value: %r" % type(obj))


def line(rec):
    """The text-view line of one record (spec 4.4.1), as bytes without the newline."""
    return canon_jcs(rec).encode("utf-8")
