"""DuX1 field ids in the schema volume (D-1130 change 5, after Lance and Iceberg): never reused, matched by id.

A PAYLOAD_TYPE/1 record in the `schema` volume may carry, beside `name` and `versions`:

  "fields":        [{"id": 3, "names": {"1": "color", "2": "colour"}, "dropped_in": null}, ...]
  "max_field_id":  the highest id ever issued for this type (never lowered)

`names` maps a payload version to the field's name in that version, so a rename keeps the id. A dropped field
stays in the list with `dropped_in` set (a tombstone): its id is never issued again. A type with no `fields` is
older and is read by name as before; nothing is retrofitted. Standalone, stdlib only.
"""
import journal as J

TYPE = "PAYLOAD_TYPE/1"


def _table(body):
    return [f for f in body.get("fields", []) if isinstance(f, dict)]


def history_problems(state, body):
    """Check one PAYLOAD_TYPE body against the earlier ones for the same type name. `state` is a dict the caller
    keeps across the volume's lines (in sequence order); it is updated. Returns a list of problem texts."""
    name = body.get("name")
    out = []
    fields = _table(body)
    seen = {}
    for f in fields:
        fid = f.get("id")
        if not isinstance(fid, int) or isinstance(fid, bool) or fid < 1:
            out.append("%s: field id %r is not a positive integer" % (name, fid))
            continue
        if fid in seen:
            out.append("%s: field id %d appears twice" % (name, fid))
        seen[fid] = f
        names = f.get("names")
        if not isinstance(names, dict) or not names or not all(
                isinstance(k, str) and k.isdigit() and isinstance(v, str) and v for k, v in names.items()):
            out.append("%s: field %d needs `names` mapping a payload version to a name" % (name, fid))
        else:
            vs = sorted(int(k) for k in names)
            d = f.get("dropped_in")
            if d is not None and (not isinstance(d, int) or d <= vs[-1]):
                out.append("%s: field %d is dropped in version %r but still named in version %d"
                           % (name, fid, d, vs[-1]))
    prev = state.get(name, {"max": 0, "fields": {}})
    for fid, old in prev["fields"].items():
        new = seen.get(fid)
        if new is None:
            out.append("%s: field id %d was removed; a dropped field stays as a tombstone (dropped_in)" % (name, fid))
        elif old.get("dropped_in") is not None and new.get("dropped_in") is None:
            out.append("%s: field id %d was dropped in version %s and is issued again" % (name, fid, old["dropped_in"]))
        elif old.get("dropped_in") is not None and new.get("dropped_in") != old.get("dropped_in"):
            out.append("%s: field id %d changed the version it was dropped in" % (name, fid))
        else:
            for k, v in (old.get("names") or {}).items():
                if (new.get("names") or {}).get(k) != v:
                    out.append("%s: field id %d changed its name in version %s" % (name, fid, k))
    for fid in seen:
        if fid not in prev["fields"] and fid <= prev["max"]:
            out.append("%s: new field id %d is not above the highest id ever issued (%d)" % (name, fid, prev["max"]))
    top = max(list(seen) + [prev["max"]]) if (seen or prev["max"]) else 0
    mx = body.get("max_field_id")
    if fields or "max_field_id" in body:
        if not isinstance(mx, int) or isinstance(mx, bool):
            out.append("%s: max_field_id is missing" % name)
        elif mx < top:
            out.append("%s: max_field_id %d is below the highest id ever issued (%d)" % (name, mx, top))
    state[name] = {"max": max(top, mx if isinstance(mx, int) and not isinstance(mx, bool) else 0),
                   "fields": {fid: f for fid, f in seen.items()}}
    return out


def _version(rec):
    return J.split_type(rec["t"])[1]


def read_by_id(rec, type_body):
    """The record's body keyed by field id. Returns (by_id, unmatched): keys the type's table does not name for
    this record's payload version stay in `unmatched`, carried and never dropped."""
    ver = str(_version(rec))
    body = rec.get("body") or {}
    by_name = {}
    for f in _table(type_body):
        n = (f.get("names") or {}).get(ver)
        if n is not None:
            by_name[n] = f["id"]
    by_id, unmatched = {}, {}
    for k, v in body.items():
        if k in by_name:
            by_id[by_name[k]] = v
        else:
            unmatched[k] = v
    return by_id, unmatched


def as_version(rec, type_body, version):
    """The record's body as payload `version` names its fields, matched by id: a v1 record read under the v2
    names, with no written conversion needed for a rename. Fields that do not exist in `version` are left out."""
    by_id, unmatched = read_by_id(rec, type_body)
    want = str(version)
    out = {}
    for f in _table(type_body):
        n = (f.get("names") or {}).get(want)
        if n is not None and f["id"] in by_id:
            out[n] = by_id[f["id"]]
    out.update(unmatched)
    return out
