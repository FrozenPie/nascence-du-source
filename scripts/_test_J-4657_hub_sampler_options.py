"""J-4657: the Ramses hub (deploy/ramses copy) forwards opt-in sampler options and nothing else changes.
No model, no network: llama_cpp is stubbed before the hub is imported."""
import asyncio, importlib.util, sys, types
from pathlib import Path

stub = types.ModuleType("llama_cpp")
stub.Llama = object
sys.modules["llama_cpp"] = stub

path = Path(__file__).resolve().parent.parent / "deploy" / "ramses" / "nascence_cpu_server.py"
spec = importlib.util.spec_from_file_location("ramses_hub_J4657", path)
hub = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = hub
spec.loader.exec_module(hub)
from fastapi import HTTPException

# absent fields: byte-for-byte the old kwargs
base = {"temperature": 0.7, "top_p": 0.9, "max_tokens": 512}
assert hub._gen_kwargs({}, None) == base
assert hub._gen_kwargs({"num_ctx": 4096, "seed": 1, "top_k": 3}, None) == base
assert hub._gen_kwargs({}, "json") == {**base, "response_format": {"type": "json_object"}}
assert hub._gen_kwargs({"logit_bias": None, "json_schema": None}, None) == base

schema = {"type": "object", "properties": {"wonder": {"type": "string", "minLength": 1}}, "required": ["wonder"]}
kw = hub._gen_kwargs({"logit_bias": {"42": -100, "7": 1.5}, "repeat_penalty": 1.1, "frequency_penalty": "0.2",
                      "presence_penalty": 0, "json_schema": schema}, "json")
assert kw["logit_bias"] == {42: -100.0, 7: 1.5}
assert (kw["repeat_penalty"], kw["frequency_penalty"], kw["presence_penalty"]) == (1.1, 0.2, 0.0)
assert kw["response_format"] == {"type": "json_object", "schema": schema}

for bad in ({"logit_bias": [1]}, {"logit_bias": {"tide": -1}}, {"logit_bias": {"-1": -1}},
            {"logit_bias": {"3": float("nan")}}, {"repeat_penalty": "x"}, {"json_schema": "{}"}):
    try:
        hub._gen_kwargs(bad, None)
    except HTTPException as exc:
        assert exc.status_code == 400, bad
    else:
        raise AssertionError(f"accepted {bad}")

try:
    asyncio.run(hub.generate(hub.GenerateRequest(prompt="p", options={"json_schema": schema}), None))
except HTTPException as exc:
    assert exc.status_code == 400
else:
    raise AssertionError("/api/generate accepted json_schema")

# end to end through /api/chat with a fake model: the options reach create_chat_completion
seen = {}


class _Fake:
    n_tokens = 1

    def create_chat_completion(self, **kw):
        seen.update(kw)
        return iter([{"choices": [{"delta": {"content": "ok"}, "finish_reason": None}]},
                     {"choices": [{"delta": {}, "finish_reason": "stop"}]}])


class _Req:
    async def is_disconnected(self):
        return False


hub.llm = _Fake()
hub._ensure_loaded = lambda: None
out = asyncio.run(hub.chat(hub.ChatRequest(messages=[{"role": "user", "content": "x"}],
                                           options={"logit_bias": {"5": -100}}), _Req()))
assert out["message"]["content"] == "ok" and seen["logit_bias"] == {5: -100.0}, (out, seen)
assert "response_format" not in seen and "repeat_penalty" not in seen
print("OK J-4657")
