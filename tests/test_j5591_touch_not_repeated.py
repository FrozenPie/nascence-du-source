"""J-5591 (F-6514): "It touches" does not repeat a sentence a ground line already printed. Pure render, no model, no store."""
from core import follow_line as fl

A = "The kettle sang before the water boiled over."
B = "A gate left open lets the goats into the beans."
C = "Frost sat on the north side of the shed all day."


def _touch(judged, know, seen=()):
    cargo = {"grounds": [{"fragment_id": "a", "origin": "book", "age": "today", "text": A}], "grounds_outcome": "found",
             "connections": {"know": [{"text": t} for t in know], "seen": [{"text": t} for t in seen]}}
    text = fl.render({"q": "does heat make noise?", "source": "t"}, cargo, judged)
    return text.partition("It touches: ")[2]


def test_printed_ground_is_skipped_and_next_takes_its_place():
    t = _touch({"a": "yes"}, [A, B, C])
    assert A not in t and B in t and C in t


def test_ground_not_printed_stays_a_connection():
    assert A in _touch({"a": "unclear"}, [A])


def test_seen_does_not_repeat_know():
    assert _touch({"a": "yes"}, [B], [B]).count(B) == 1
