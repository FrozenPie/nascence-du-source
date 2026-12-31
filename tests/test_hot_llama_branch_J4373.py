"""J-4373: flag-gated hot-lane llama-server branch. Pure unit tests, no network, no live data."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from core import model_client as mc
assert os.path.dirname(os.path.abspath(core.__file__)).startswith(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
mc._HOT_SELF_CHECKED = True   # J-6586: no self-check of the live hot lane (:11433) from a test


def _engine_file(monkeypatch, tmp_path, text):
    """D-1422: the engine comes from data/hot_lane_engine.txt (latched). Point it at a temp file, unlatch."""
    from core import hot_lane_engine as hle
    f = tmp_path / "hot_lane_engine.txt"
    if text is not None:
        f.write_text(text, encoding="utf-8")
    monkeypatch.setattr(hle, "ENGINE_FILE", f)
    monkeypatch.setattr(hle, "_latched", None)
    monkeypatch.delenv("NASCENCE_HOT_LLAMA", raising=False)
    return hle


def test_flag_default_off(monkeypatch, tmp_path):
    _engine_file(monkeypatch, tmp_path, None)          # no file = ollama
    assert not mc._hot_llama_on("http://127.0.0.1:11433")


def test_engine_file_switch_and_latch(monkeypatch, tmp_path):
    hle = _engine_file(monkeypatch, tmp_path, "llama")
    assert hle.engine() == "llama" and mc._hot_llama_on("http://127.0.0.1:11433")
    (tmp_path / "hot_lane_engine.txt").write_text("ollama", encoding="utf-8")
    assert hle.engine() == "llama"                       # latched: a live edit changes nothing until restart
    monkeypatch.setattr(hle, "_latched", None)
    assert hle.engine() == "ollama"
    assert not mc._hot_llama_on("http://127.0.0.1:11439")


def test_flag_on_only_for_hot_lane(monkeypatch):
    monkeypatch.setenv("NASCENCE_HOT_LLAMA", "1")
    assert mc._hot_llama_on("http://127.0.0.1:11433")
    for u in ("http://127.0.0.1:11439", "http://LAN-HOST:11441", "http://127.0.0.1:11442", ""):
        assert not mc._hot_llama_on(u)
    monkeypatch.setenv("NASCENCE_HOT_LLAMA", "0")
    assert not mc._hot_llama_on("http://127.0.0.1:11433")


def test_payload_shape():
    p = mc._hot_llama_payload("sys", "usr", 0.7, 300, False, True, None, "qwen3.5:9b")
    assert p["chat_template_kwargs"] == {"enable_thinking": False}
    assert p["response_format"] == {"type": "json_object"}
    for k in ("think", "options", "keep_alive", "format"):
        assert k not in p
    assert p["messages"][0]["content"] == "sys"          # no /no_think prefix: hard flag instead
    assert "response_format" not in mc._hot_llama_payload("s", "u", 0.7, 9, False, False, None, "m")
    assert "response_format" not in mc._hot_llama_payload("s", "u", 0.7, 9, False, True, False, "m")  # D-0354
    assert mc._hot_llama_payload("s", "u", 0.7, 9, True, False, None, "m")["chat_template_kwargs"]["enable_thinking"] is True


def test_call_node_routes_to_llama(monkeypatch):
    import asyncio
    monkeypatch.setenv("NASCENCE_HOT_LLAMA", "1")
    seen = {}

    async def fake(base_url, sp, capped, temperature, max_tokens, timeout, **kw):
        seen.update(base_url=base_url, kw=kw)
        return '{"thought": "x"}'
    monkeypatch.setattr(mc, "_call_hot_llama", fake)
    out = asyncio.run(mc.call_node("http://127.0.0.1:11433", "sys", "usr", json_mode=True))
    assert out == '{"thought": "x"}' and seen["kw"]["think"] is False and seen["kw"]["json_mode"] is True
