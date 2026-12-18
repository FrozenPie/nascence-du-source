"""CPU hub: no unload right after a long reply, and prefill uses the configured thread count.

Fake Llama only: no model is loaded, no port is bound, no data store is touched.
    python scripts/test_hub_idle_race_threads.py
"""
import asyncio
import sys
import time
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


class FakeLlama:
    gen_s = 0.0
    n_tokens = 2

    def __init__(self, **kw):
        self.kw, self.closed = kw, False

    def _stream(self, chunk):
        time.sleep(self.gen_s)
        yield {"choices": [{**chunk, "finish_reason": "stop"}]}

    def create_chat_completion(self, messages, stream, **kw):
        return self._stream({"delta": {"content": "ok"}})

    def __call__(self, prompt, echo, stream, **kw):
        return self._stream({"text": "ok"})

    def close(self):
        self.closed = True


sys.modules["llama_cpp"] = types.ModuleType("llama_cpp")
sys.modules["llama_cpp"].Llama = FakeLlama
import nascence_cpu_server as hub  # noqa: E402

hub.Llama = FakeLlama


class Connected:
    async def is_disconnected(self):
        return False


def _args(idle_unload=1):
    return types.SimpleNamespace(model="fake.gguf", ctx=64, threads=7, gpu_layers=0, cuda_device=None,
                                 min_ram_load_gb=0.0, idle_unload=idle_unload)


def test_prefill_threads_follow_configured_threads():
    hub._ARGS, hub.llm = _args(), None
    hub._ensure_loaded()
    kw, hub.llm = hub.llm.kw, None
    assert kw["n_threads"] == 7, kw
    assert kw.get("n_threads_batch") == 7, f"n_threads_batch not set to the configured threads: {kw}"


def _long_reply_then_quiet(handler, req):
    async def run():
        real_sleep = asyncio.sleep
        hub.asyncio.sleep = lambda s: real_sleep(0.05 if s == 60 else s)   # fast unloader tick
        hub._gen_lock, hub._ARGS, hub.llm = None, _args(idle_unload=1), None
        hub._ensure_loaded()
        model = hub.llm
        model.gen_s = 1.8                      # one reply longer than the idle limit
        task = asyncio.ensure_future(hub._idle_unloader())
        try:
            await handler(req, Connected())
            await real_sleep(0.4)              # well inside the idle limit, several unloader ticks
            assert hub.llm is model and not model.closed, "model unloaded right after a long reply"
            await real_sleep(1.2)              # now really quiet: the unload must still happen
            assert hub.llm is None and model.closed, "idle model was never unloaded"
        finally:
            task.cancel()
            hub.asyncio.sleep = real_sleep

    asyncio.run(run())


def test_no_unload_after_long_chat():
    _long_reply_then_quiet(hub.chat, hub.ChatRequest(messages=[hub.Message(role="user", content="hi")]))


def test_no_unload_after_long_generate():
    _long_reply_then_quiet(hub.generate, hub.GenerateRequest(prompt="hi"))


if __name__ == "__main__":
    failed = 0
    for check in (test_prefill_threads_follow_configured_threads, test_no_unload_after_long_chat,
                  test_no_unload_after_long_generate):
        try:
            check()
            print(f"PASS {check.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL {check.__name__}: {exc}")
    sys.exit(1 if failed else 0)
