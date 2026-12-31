"""Project boxes: every leak row of plan project_boxes section 11, the record shape, and that nothing closed or
unlisted comes out of list, open, fetch, record or search. Temp volumes only."""
import os
from pathlib import Path

import pytest

from scripts.dux1n import boxshape as S
from scripts.dux1n import build_boxes as B
from scripts.dux1n.boxdoor import BoxDoor, CLOSED, NOT_THERE, paginate
from scripts.dux1n.duview import DuView
from scripts.dux1n.model import revise
from scripts.dux1n.writer import Writer

BOXES = {
    "o": ("open", "Open box", "test"), "e": ("open", "Empty box", "test"),
    "c": ("closed", "Closed box", "test"), "u": ("unlisted", "Unlisted box", "test"),
    "skits": ("open", "Skits", "test"), "aside": ("unlisted", "Set aside", "test"),
    "held": ("unlisted", "Held back", "test"),
}


def _item(box, title, raw, **kw):
    e = {"root": "Z:/nowhere", "path": "%s/%s" % (box, title), "box": box, "who": "GPT", "author": "GPT",
         "model": "m", "kind": "notes", "title": title, "why": "test", "date": "2026-01-01",
         "written_for": "test", "raw": raw}
    e.update(kw)
    return e


LONG = ("alpha line\n\n" + "word " * 3000 + "\nünïcode ✓\r\n").encode("utf-8")
SKIT = b"head\nNote for Claude:\nzebrasecret for the assistant\n\n=====\nBossy: order.\n"
ITEMS = [_item("o", "Long one", LONG), _item("o", "Bom", b"\xef\xbb\xbfplain\r\n"),
         _item("c", "Closed thing", b"closedmarker text"), _item("u", "Unlisted thing", b"unlistedmarker text"),
         _item("o", "Names him", b"something odd", aside=True), _item("skits", "Skit", SKIT)]


@pytest.fixture
def vol(tmp_path):
    B.build(str(tmp_path), items=ITEMS, held=[("row 1", "| heldmarker |")], boxes=BOXES, now=1000.0)
    return str(tmp_path / "boxes.dux1n")


def _everything(door):
    """Every string any question of the door can return."""
    out = [door.list_boxes()]
    for name in [v[1] for v in BOXES.values()]:
        got = door.open_box(name)
        out.append(got)
        for t in [i["title"] for i in ITEMS] + got.get("items", []) + ["row 1", "Skit (original)"]:
            out += [door.fetch(name, t), door.record(name, t)]
    for q in ("marker", "closedmarker", "unlistedmarker", "heldmarker", "zebrasecret", "odd", "order"):
        out.append(door.search(q))
    return repr(out)


def test_nothing_closed_or_unlisted_comes_out(vol):
    with BoxDoor(vol) as d:
        seen = _everything(d)
        for bad in ("closedmarker text", "unlistedmarker text", "heldmarker |", "zebrasecret for",
                    "something odd", "Unlisted box", "Held back", "Set aside", "Closed thing'"):
            # asked-for strings are never echoed, so any appearance is a leak
            assert bad not in seen, bad


def test_labels_only_for_closed_and_nothing_for_unlisted(vol):
    with BoxDoor(vol) as d:
        names = [b["name"] for b in d.list_boxes()]
        assert names == ["Empty box", "Open box", "Skits", "Closed box"]
        assert all(set(b) == {"name", "maker", "made", "state"} for b in d.list_boxes())
        assert d.open_box("Unlisted box") == d.open_box("No such box") == {"refused": NOT_THERE}
        assert d.fetch("Unlisted box", "Unlisted thing") == d.fetch("No such box", "x") == {"refused": NOT_THERE}
        assert d.fetch("Closed box", "Closed thing") == d.fetch("Closed box", "no such") == {"refused": CLOSED}
        assert d.record("Closed box", "Closed thing") == {"refused": CLOSED}
        assert set(d.open_box("Closed box")) == {"refused", "label"}


def test_closed_and_empty_do_not_look_the_same(vol):
    with BoxDoor(vol) as d:
        assert d.open_box("Empty box")["items"] == []
        assert "items" not in d.open_box("Closed box")


def test_search_same_wording_for_hidden_and_absent(vol):
    with BoxDoor(vol) as d:
        a = d.search("closedmarker")
        assert a == d.search("unlistedmarker") == d.search("qqqnothing") == d.search("") == {"refused": NOT_THERE}
        assert d.search("bossy order")["hits"] == [{"box": "Skits", "title": "Skit", "pages": [1]}]


def test_whole_text_in_pages_and_record(vol):
    with BoxDoor(vol) as d:
        first = d.fetch("Open box", "Long one")
        assert first["pages"] > 1
        text = "".join(d.fetch("open box", "long ONE", n)["text"] for n in range(1, first["pages"] + 1))
        assert text.encode("utf-8") == LONG
        assert d.fetch("Open box", "Bom")["text"].encode("utf-8") == b"\xef\xbb\xbfplain\r\n"
        assert d.fetch("Open box", "Long one", first["pages"] + 1) == {"refused": NOT_THERE}
        rec = d.record("Open box", "Long one")["record"]
        for k in ("author", "why", "date_written", "date_boxed", "conf_set_by", "checked", "source_path"):
            assert rec[k]
        assert 0 <= rec["confidence"] < 1


def test_no_bare_id_scan_or_as_of(vol):
    iid = S.item_id("Z:/nowhere/o/Long one", "original")
    with BoxDoor(vol) as d:
        assert d.fetch("Open box", iid) == {"refused": NOT_THERE}
        assert d.fetch(iid, iid) == {"refused": NOT_THERE}
        public = [n for n in dir(d) if not n.startswith("_")]
        assert sorted(public) == ["close", "fetch", "list_boxes", "open_box", "record", "search"]


def test_a_visible_record_outside_every_open_box_is_not_served(vol, tmp_path):
    w = Writer(vol, registry=S.registry(), proving=False)
    w.append(S.make_item(b"strayword", {"title": "Stray", "author": "GPT", "written_for": "t", "source_path": "s",
                                        "date_written": "d", "date_basis": "d", "date_boxed": "d", "why": "w",
                                        "conf_set_by": "c", "checked": "n", "form": "original"},
                         "GPT", 0.5, "du", 1.0))
    w.close(seal=False)
    with BoxDoor(vol) as d:
        assert d.search("strayword") == {"refused": NOT_THERE}


def _latest(vol, id):
    v = DuView(vol)
    try:
        return v.fetch([id])[0]
    finally:
        v.close()


@pytest.mark.parametrize("state,visibility", [("closed", "du"), ("unlisted", "lab")])
def test_closing_a_box_later_stops_serving_it(vol, state, visibility):
    """Old revisions stay in the files; the door has no as-of, and the latest box state rules."""
    box = _latest(vol, "box:o")
    w = Writer(vol, registry=S.registry(), proving=False)
    w.append(revise(box, body=dict(box["body"], state=state), visibility=visibility))
    w.close(seal=False)
    with BoxDoor(vol) as d:
        assert d.fetch("Open box", "Long one") == {"refused": CLOSED if state == "closed" else NOT_THERE}
        assert d.search("alpha") == {"refused": NOT_THERE}
        assert ("Open box" in [b["name"] for b in d.list_boxes()]) == (state == "closed")


def test_no_shared_text_blocks_and_build_refuses_shared_text(tmp_path, vol):
    v = DuView(vol)
    assert v.scan(type="TEXT/1") == []
    v.close()
    same = [_item("o", "A", b"same words"), _item("u", "B", b"same words")]
    with pytest.raises(SystemExit):
        B.build(str(tmp_path / "x"), items=same, held=[], boxes=BOXES, now=1.0)
    assert not os.path.exists(tmp_path / "x" / "boxes.dux1n")


@pytest.mark.parametrize("field", S.ITEM_REQUIRED)
def test_item_without_a_required_field_is_refused(field):
    f = {k: "x" for k in S.ITEM_REQUIRED}
    f.pop(field)
    with pytest.raises(S.Incomplete):
        S.make_item(b"t", f, "GPT", 0.5, "du", 1.0)


@pytest.mark.parametrize("conf", [None, 1.0, 1, -0.1, True])
def test_confidence_is_required_and_below_one(conf):
    f = {k: "x" for k in S.ITEM_REQUIRED}
    with pytest.raises(S.Incomplete):
        S.make_item(b"t", f, "GPT", conf, "du", 1.0)
    with pytest.raises(S.Incomplete):
        S.make_box("s", "n", "m", "d", "open", "why", conf, 1.0)


def test_box_without_why_and_undeclared_author_are_refused():
    with pytest.raises(S.Incomplete):
        S.make_box("s", "n", "m", "d", "open", "", 0.5, 1.0)
    with pytest.raises(S.Incomplete):
        S.make_item(b"t", {k: "x" for k in S.ITEM_REQUIRED}, "Mystery", 0.5, "du", 1.0)


def test_undeclared_source_is_hidden_without_the_schema_volume(vol, tmp_path):
    os.rename(tmp_path / "schema.dux1n", tmp_path / "schema.away")
    with BoxDoor(vol) as d:
        assert d.list_boxes() == []


def test_original_skit_kept_byte_for_byte_and_copy_cleaned(vol):
    from scripts.dux1n.lab import LabView
    v = LabView(vol)
    try:
        orig, clean = [v.fetch([S.item_id("Z:/nowhere/skits/Skit", f)])[0] for f in ("original", "cleaned")]
    finally:
        v.close()
    assert S.unpack_bytes(orig["body"]) == SKIT
    assert orig["visibility"] == "lab" and clean["visibility"] == "du"
    assert S.unpack_bytes(clean["body"]) == b"head\n\n=====\nBossy: order.\n"


def test_paginate_never_loses_a_character():
    for text in ("", "x" * 20000, "a b " * 4000, "p\n\n" * 5000):
        assert "".join(paginate(text)) == text


def test_nothing_in_du_imports_the_boxes():
    root = Path(__file__).resolve().parents[3]
    for top in ("core", "nodes"):
        for p in (root / top).rglob("*.py"):
            src = p.read_text(encoding="utf-8", errors="replace")
            banned = ["boxdoor", "boxshape", "build_boxes", "project_boxes/"]
            if p == root / "core" / "wrist_boxes.py":      # phase 3: the one way in, and only through the read door
                banned = ["boxshape", "build_boxes"]
            assert not any(n in src for n in banned), p
