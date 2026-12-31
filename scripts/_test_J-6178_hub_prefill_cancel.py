"""J-6178 / F-7219 (Claude): a give-up during the prompt read stops at the next batch. No model, no server.

Runs llama-cpp-python's REAL Llama.eval against a stub context, wrapped by the hub's _make_eval_cancellable, and
the hub's _drain. Not covered: a real model's KV cache (needs a hub on a spare port).
"""
import sys
import threading
import types
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nascence_cpu_server as srv  # noqa: E402
from llama_cpp import Llama  # noqa: E402

assert Path(srv.__file__).resolve().parent == Path(__file__).resolve().parent


class Stub:
    n_batch = 4
    _logits_all = False

    def __init__(self, on_decode=lambda n: None):
        self.n_tokens, self.input_ids, self.calls = 0, np.zeros(64, dtype=np.intc), []
        self._ctx = types.SimpleNamespace(kv_cache_seq_rm=lambda *a: True,
                                          decode=lambda b: on_decode(len(self.calls)))
        self._batch = types.SimpleNamespace(
            set_batch=lambda batch, n_past, logits_all: self.calls.append((list(batch), n_past)))
        self.eval = types.MethodType(Llama.eval, self)


def stream_of(model, tokens):
    model.eval(tokens)
    yield {"choices": [{"delta": {"content": "ok"}, "finish_reason": "stop"}]}


def drain(model, tokens, cancel):
    srv.llm = model
    return srv._drain(stream_of(model, tokens), "delta", cancel, {"max_tokens": 8}, "chat")


def main():
    tokens = list(range(1, 19))                                  # 18 tokens, 5 batches of 4

    plain, wrapped = Stub(), Stub()
    srv._make_eval_cancellable(wrapped)
    plain.eval(tokens)
    out = drain(wrapped, tokens, threading.Event())
    assert out["choices"][0]["message"]["content"] == "ok"
    assert wrapped.calls == plain.calls and wrapped.n_tokens == plain.n_tokens == 18
    assert list(wrapped.input_ids) == list(plain.input_ids)

    cancel = threading.Event()
    model = Stub(on_decode=lambda n: n == 2 and cancel.set())    # client goes during the second batch
    srv._make_eval_cancellable(model)
    assert drain(model, tokens, cancel) is None
    assert len(model.calls) == 2 and model.n_tokens == 8         # that batch finishes, none after it
    assert list(model.input_ids[:8]) == tokens[:8]
    assert srv._eval_cancel is None

    model.eval(tokens[8:])                                       # the next call is not cancelled
    assert model.n_tokens == 18 and list(model.input_ids[:18]) == tokens
    print("OK J-6178: same batches as Llama.eval; give-up stops at the batch; next eval runs")


main()
