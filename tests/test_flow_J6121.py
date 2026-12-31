"""J-6121 (F-7099): each letter of a thread reaches the reply prompt and the write-first prompt once.

Same method as test_flow_2A: the node module is not imported. The two prompt expressions and the `_flow_*` helpers
are taken from its source with ast and evaluated against a temp correspondence dir and temp switches. No model."""
import ast

import pytest

from test_flow_2A import SRC, TREE, _method, _text, switches  # noqa: F401  (switches is a fixture)

LONG_TAIL = " and the long tail of it"


def _expr(node):
    return compile(ast.Expression(node), "inner_monologue_node", "eval")


def _assigned(name):
    """Every value assigned to `name` in _think, in source order. J-6552: an awaited value is given as its call (a
    coroutine when evaluated), since both letter prompts now come from `self._flow_letter_user(...)`."""
    found = [n for n in ast.walk(_method("_think"))
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == name]
    found.sort(key=lambda n: n.lineno)
    return [_expr(n.value.value if isinstance(n.value, ast.Await) else n.value) for n in found]


def _reply_expr():
    exprs = _assigned("_ru")
    assert len(exprs) == 1, "reply prompt expression not found"
    return exprs[0]


def _first_exprs():
    exprs = _assigned("_iu")
    assert len(exprs) == 2, "write-first prompt expressions not found"
    return exprs


def _run(coro):
    import asyncio
    return asyncio.run(coro)


def _cap():
    return next(n.value.value for n in ast.walk(TREE) if isinstance(n, ast.Assign)
                and getattr(n.targets[0], "id", "") == "_REPLY_LETTER_CAP")


def _stand():
    body = "\n\n".join(_text(_method(m)) for m in ("_flow_on", "_flow_cut", "_flow_letter_ctx", "_flow_letter_front",
                                                    "_flow_letter_user"))
    ns = {"logger": __import__("logging").getLogger("test.j6121")}
    exec("class Stand:\n    conscious_urls = ['http://test-lane']\n" + body + "\n", ns)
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
    from core import letter_voice
    return _run(eval(_reply_expr(), {"self": _stand(), "_rpresent": "", "_nm": peers.PERSONAS["darwin"]["name"],
                                     "_pk": "darwin", "_lr": last, "_last": last["text"], "_peers": peers,
                                     "_REPLY_LETTER_CAP": _cap(), "_REPLY_MAX_TOKENS": 700, "_rsys": "system",
                                     "_voice": letter_voice}))


def _first_prompt():
    from core import peers
    from core import letter_voice
    tail, whole = _first_exprs()
    ns = {"self": _stand(), "_nm2": peers.PERSONAS["darwin"]["name"], "_ik": "darwin",
          "_ictx": peers._thread_context("darwin", n=2, for_me=True), "_ibook": "", "_peers2": peers,
          "thought": "the tide", "_REPLY_MAX_TOKENS": 700, "_isys": "system", "_voice": letter_voice}
    ns["_iu"] = eval(tail, ns)
    return _run(eval(whole, ns))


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
