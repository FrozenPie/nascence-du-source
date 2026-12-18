"""J-6121 (F-7099): each letter of a thread reaches the reply prompt and the write-first prompt once.

Same method as test_flow_2A: the node module is not imported. The two prompt expressions and the `_flow_*` helpers
are taken from its source with ast and evaluated against a temp correspondence dir and temp switches. No model."""
import ast

import pytest

from test_flow_2A import SRC, TREE, _method, _text, switches  # noqa: F401  (switches is a fixture)

LONG_TAIL = " and the long tail of it"


def _expr(node):
    return compile(ast.Expression(node), "inner_monologue_node", "eval")


def _reply_expr():
    for n in ast.walk(_method("_think")):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "call_node_json" and len(n.args) > 2 \
                and "letter_heading" in ast.get_source_segment(SRC, n.args[2]):
            return _expr(n.args[2])
    raise AssertionError("reply prompt expression not found")


def _first_expr():
    for n in ast.walk(_method("_think")):
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "_iu":
            return _expr(n.value)
    raise AssertionError("write-first prompt expression not found")


def _cap():
    return next(n.value.value for n in ast.walk(TREE) if isinstance(n, ast.Assign)
                and getattr(n.targets[0], "id", "") == "_REPLY_LETTER_CAP")


def _stand():
    body = "\n\n".join(_text(_method(m)) for m in ("_flow_on", "_flow_cut", "_flow_letter_ctx", "_flow_letter_front"))
    ns = {"logger": __import__("logging").getLogger("test.j6121")}
    exec("class Stand:\n" + body + "\n", ns)
    return ns["Stand"]()


@pytest.fixture
def thread(tmp_path, monkeypatch):
    from core import peers
    monkeypatch.setattr(peers, "_CORR_DIR", tmp_path / "Correspondence")

    def write(rows):
        import json
        p = peers._thread_path("darwin")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return write


def _rows(newest="Third letter, about worms."):
    return [{"from": "darwin", "text": "First letter, about barnacles.", "ts": 100.0},
            {"from": "du", "text": "Second letter, about the shore.", "ts": 200.0},
            {"from": "darwin", "text": newest, "ts": 300.0}]


def _reply_prompt():
    from core import peers
    last = peers._read_thread("darwin")[-1]
    return eval(_reply_expr(), {"self": _stand(), "_rpresent": "", "_nm": peers.PERSONAS["darwin"]["name"],
                                "_pk": "darwin", "_lr": last, "_last": last["text"], "_peers": peers,
                                "_REPLY_LETTER_CAP": _cap()})


def _first_prompt():
    from core import peers
    return eval(_first_expr(), {"self": _stand(), "_nm2": peers.PERSONAS["darwin"]["name"], "_ik": "darwin",
                                "_ictx": peers._thread_context("darwin", n=2, for_me=True), "_ibook": "",
                                "_peers2": peers, "thought": "the tide"})


@pytest.mark.parametrize("whole", [True, False])
@pytest.mark.parametrize("context", [True, False])
def test_each_letter_once(switches, thread, context, whole):
    switches(letter_context=context, whole_text=whole)
    thread(_rows())
    reply = _reply_prompt()
    assert reply.count("about worms") == 1
    assert reply.count("about barnacles") == (1 if context else 0)
    thread(_rows()[:2])                                    # ends on my letter: the write-first case
    first = _first_prompt()
    assert first.count("about barnacles") == 1 and first.count("about the shore") == 1
    assert ("Your correspondence lately:" in first) is (not context)


def test_a_capped_quote_keeps_the_whole_copy(switches, thread):
    """whole_text off and a letter longer than the quote cap: the thread block is the only whole copy, so it stays."""
    switches(letter_context=True, whole_text=False)
    thread(_rows("Third letter. " + "x" * _cap() + LONG_TAIL))
    assert _reply_prompt().count(LONG_TAIL) == 1


def test_only_letter_still_quoted_once(switches, thread):
    switches(letter_context=True, whole_text=True)
    thread(_rows()[-1:])
    reply = _reply_prompt()
    assert reply.count("about worms") == 1 and "Every letter between" not in reply
