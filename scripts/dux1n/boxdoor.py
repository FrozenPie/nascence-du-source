"""Project boxes: the narrow read door (plan docs/staged/project_boxes.md sections 5 and 11). Lab only: nothing in
`core/` or `nodes/` imports it.

The access rule lives here. The door reads through the Du view only. It takes box names and item titles, never ids,
and an item is reachable only through membership of an open box. It has no as-of read and no scan of items. An
unlisted box and a box that does not exist answer the same way; a closed box gives its label and nothing else, and
answers the same for any title asked of it. Text is never cut: a long item comes as pages that join back to the
whole.
"""
from .boxshape import BOX, ITEM, LABEL_KEYS
from .duview import DuView

NOT_THERE = "I do not have that."
CLOSED = "That box is closed."
PAGE_CHARS = 6000

RECORD_KEYS = ("title", "author", "model", "written_for", "source_path", "date_written", "date_basis",
               "date_boxed", "why", "came_from", "note", "form", "conf_set_by", "checked")


def paginate(text, size=PAGE_CHARS):
    """Pages that join back to exactly `text`, broken at a blank line, else a line end, else a space."""
    pages, i, n = [], 0, len(text)
    while n - i > size:
        cut = 0
        for sep in ("\n\n", "\n", " "):
            j = text.rfind(sep, i, i + size)
            if j > i + size // 2:
                cut = j + len(sep)
                break
        cut = cut or i + size
        pages.append(text[i:cut])
        i = cut
    pages.append(text[i:])
    return pages


def _fold(s):
    return " ".join(str(s).split()).casefold()


class BoxDoor:
    def __init__(self, path):
        self._v = DuView(path)

    def close(self):
        self._v.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    # ---------------------------------------------------------------- inside
    def _boxes(self):
        recs = self._v.fetch(self._v.scan(kind="bracket", type=BOX))
        return [r for r in recs if r.get("body", {}).get("state") in ("open", "closed")]

    def _box(self, name):
        want = _fold(name)
        for r in self._boxes():
            if _fold(r["body"]["name"]) == want:
                return r
        return None

    def _items(self, box):
        """Item records of one open box. The caller has already checked the state."""
        recs = self._v.fetch(self._v.members(box["id"]))
        return [r for r in recs if r.get("t") == ITEM and "text" in r.get("body", {}) and "conf" in r]

    def _open_item(self, box_name, title):
        """(item record, None) or (None, refusal)."""
        box = self._box(box_name)
        if box is None:
            return None, NOT_THERE
        if box["body"]["state"] != "open":
            return None, CLOSED
        want = _fold(title)
        for r in self._items(box):
            if _fold(r["body"]["title"]) == want:
                return r, None
        return None, NOT_THERE

    # ---------------------------------------------------------------- the questions
    def list_boxes(self):
        """Labels of open and closed boxes: name, who made it, when, state. Nothing about what is inside."""
        out = [{k: r["body"][k] for k in LABEL_KEYS} for r in self._boxes()]
        return sorted(out, key=lambda b: (b["state"] != "open", _fold(b["name"])))

    def open_box(self, name):
        """{"label":..., "items": [titles]} for an open box, else {"refused":..., "label": only if closed}."""
        box = self._box(name)
        if box is None:
            return {"refused": NOT_THERE}
        label = {k: box["body"][k] for k in LABEL_KEYS}
        if label["state"] != "open":
            return {"refused": CLOSED, "label": label}
        return {"label": label, "items": [r["body"]["title"] for r in self._items(box)]}

    def fetch(self, box, title, page=1):
        r, no = self._open_item(box, title)
        if r is None:
            return {"refused": no}
        pages = paginate(r["body"]["text"])
        if not isinstance(page, int) or not 1 <= page <= len(pages):
            return {"refused": NOT_THERE}
        return {"title": r["body"]["title"], "author": r["body"]["author"], "page": page, "pages": len(pages),
                "text": pages[page - 1]}

    def record(self, box, title):
        r, no = self._open_item(box, title)
        if r is None:
            return {"refused": no}
        out = {k: r["body"][k] for k in RECORD_KEYS if k in r["body"]}
        out["confidence"] = r["conf"]
        return {"record": out}

    def search(self, query):
        """Items in open boxes whose title or text holds every word of `query`, with the pages that hold any."""
        words = _fold(query).split()
        hits = []
        for box in self._boxes() if words else ():
            if box["body"]["state"] != "open":
                continue
            for r in self._items(box):
                title, text = r["body"]["title"], r["body"]["text"]
                hay = _fold(title + " " + text)
                if all(w in hay for w in words):
                    pages = [n for n, p in enumerate(paginate(text), 1) if any(w in p.casefold() for w in words)]
                    hits.append({"box": box["body"]["name"], "title": title, "pages": pages})
        return {"hits": hits} if hits else {"refused": NOT_THERE}
