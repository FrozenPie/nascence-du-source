"""Project boxes: the box and item record shape (plan docs/staged/project_boxes.md, phases 0-1). Lab only.

A box is a `BOX/1` bracket, an item an `ITEM/1` block, membership a `MEMBER_OF/1` link. Item text sits inline in
the item body, never in a shared `TEXT/1` block, so text written for a hidden item cannot surface through a visible
one (plan section 11, row 1). Both constructors refuse a record with no why, dates, author or confidence.

States:  open      box du, its items du, memberships du
         closed    box du (label only), its items and memberships lab
         unlisted  box lab, items and memberships lab
"""
import base64
import hashlib

from .model import (MEMBER_OF, TypeRegistry, link_type_block, member_link, source_block)

BOX = "BOX/1"
ITEM = "ITEM/1"
CLEANED_FROM = "CLEANED_FROM/1"
STATES = ("open", "closed", "unlisted")
VIA = "boxes/1"

# every identity a box record may carry in `who`; all are outside sources to Du and show only with src and conf
AUTHORS_OUTSIDE = ("GPT", "Gemini", "Claude", "Antigravity", "Perplexity", "sim-persona", "author-not-stated",
                   "founder-and-assistant")

LABEL_KEYS = ("name", "maker", "made", "state")
ITEM_REQUIRED = ("title", "author", "written_for", "source_path", "date_written", "date_basis", "date_boxed",
                 "why", "conf_set_by", "checked", "form")


class Incomplete(ValueError):
    """The record lacks something every box record must have."""


def schema_blocks():
    out = [source_block(a, "outside") for a in AUTHORS_OUTSIDE]
    out.append(link_type_block("CLEANED_FROM", lab_only=True))
    return out


def registry():
    return TypeRegistry(schema_blocks())


def check_conf(c):
    if isinstance(c, bool) or not isinstance(c, (int, float)) or not 0 <= c < 1.0:
        raise Incomplete("confidence must be a number from 0 up to, not including, 1.0 (got %r)" % (c,))


def _need(d, keys, where):
    for k in keys:
        v = d.get(k)
        if not isinstance(v, str) or not v.strip():
            raise Incomplete("%s: missing %s" % (where, k))


def item_id(source_path, form):
    return "item:" + hashlib.sha256(("%s|%s" % (source_path, form)).encode("utf-8")).hexdigest()[:24]


def _env(who, src, conf, visibility, at):
    by = "founder" if who == "founder" else "agent"
    return {"by": by, "who": who, "via": VIA, "src": src, "conf": conf, "visibility": visibility, "at": float(at)}


def make_box(slug, name, maker, made, state, why, conf, at, who="Claude"):
    """[box bracket, lab-only note holding why]. The bracket body is the label and nothing else."""
    if state not in STATES:
        raise Incomplete("box %s: state must be one of %s" % (slug, STATES))
    label = {"name": name, "maker": maker, "made": made, "state": state}
    _need(label, LABEL_KEYS, "box " + slug)
    _need({"why": why, "who": who}, ("why", "who"), "box " + slug)
    check_conf(conf)
    box = {"k": "bracket", "id": "box:" + slug, "t": BOX, "rev": 1, "body": label}
    box.update(_env(who, "project_boxes", conf, "lab" if state == "unlisted" else "du", at))
    note = {"k": "block", "id": "note:box:" + slug, "t": "BOXWHY/1", "rev": 1, "body": {"why": why}}
    note.update(_env(who, "project_boxes", conf, "lab", at))
    return [box, note]


def pack_text(raw):
    """Bytes to body fields that give back the same bytes."""
    out = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
    try:
        out["text"] = raw.decode("utf-8")
    except UnicodeDecodeError:
        out["b64"] = base64.b64encode(raw).decode("ascii")
    return out


def unpack_bytes(body):
    return body["text"].encode("utf-8") if "text" in body else base64.b64decode(body["b64"])


def make_item(raw, fields, who, conf, visibility, at):
    """An ITEM/1 block holding `raw` (bytes) whole, with its record."""
    body = {k: v for k, v in fields.items() if v not in (None, "")}
    where = "item %s" % (body.get("source_path") or body.get("title") or "?")
    _need(body, ITEM_REQUIRED, where)
    _need({"who": who}, ("who",), where)
    if who != "founder" and who not in AUTHORS_OUTSIDE:
        raise Incomplete("%s: author identity %r is not a declared source" % (where, who))
    if visibility not in ("du", "lab"):
        raise Incomplete("%s: visibility must be du or lab" % where)
    check_conf(conf)
    body.update(pack_text(raw))
    rec = {"k": "block", "id": item_id(body["source_path"], body["form"]), "t": ITEM, "rev": 1, "body": body}
    rec.update(_env(who, body["source_path"], conf, visibility, at))
    return rec


def membership(item, box, ord, visibility, at, who="Claude"):
    return member_link(item, box, ord, **_env(who, "project_boxes", 0.9, visibility, at))


__all__ = ["BOX", "ITEM", "CLEANED_FROM", "MEMBER_OF", "STATES", "Incomplete", "schema_blocks", "registry",
           "make_box", "make_item", "membership", "pack_text", "unpack_bytes", "item_id"]
