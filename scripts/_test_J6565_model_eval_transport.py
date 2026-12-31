"""J-6565: scripts/model_eval.py on two transports, and its --replies-out file.

A stub HTTP server on 127.0.0.1 (a free port, this process only) plays a llama-server, an ollama, and a
llama-server whose /props does not answer. NO model call: nothing here reaches a real lane, and the test
fails if model_eval.BASE is not the stub. No lab_env, no store. Files go to a temp directory only.

    python scripts/_test_J6565_model_eval_transport.py
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import core  # noqa: E402   (before anything else that could put another `core` on the path)
sys.path.insert(0, HERE)
import model_eval as me  # noqa: E402
import test_precheck as tp  # noqa: E402

BLOB = "C:\\Users\\someone\\.ollama\\models\\blobs\\sha256-stubstubstub"
LONG = ("I feel the sum settle like stones in a slow river, 渡, and I keep every word of it. " * 80) + "The final number is 27."
JSON_REPLY = '{"intent": "question", "summary": "a stub"}'


class Stub:
    """One stub server. mode: 'llama' | 'ollama' | 'llama_noprops' | 'llama_500' | 'llama_notimings'."""

    def __init__(self, mode):
        self.mode = mode
        self.posts = []          # (path, body dict, reply text sent or None)
        self.gets = []
        stub = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, obj):
                raw = json.dumps(obj).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                stub.gets.append(self.path)
                llama = stub.mode.startswith("llama")
                if self.path == "/props" and llama and stub.mode != "llama_noprops":
                    return self._send(200, {"default_generation_settings": {}, "total_slots": 1, "model_alias": BLOB,
                                            "model_path": BLOB, "model_ftype": "Q4_K - Medium",
                                            "build_info": "b1-stub", "chat_template": "x"})
                if self.path == "/api/ps" and not llama:
                    return self._send(200, {"models": [{"name": "stubtag:latest", "size": 100, "size_vram": 100}]})
                return self._send(404, {"error": {"message": "File Not Found", "code": 404}})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode("utf-8"))
                llama = stub.mode.startswith("llama")
                if self.path == "/v1/chat/completions" and llama:
                    if stub.mode == "llama_500":
                        stub.posts.append((self.path, body, None))
                        return self._send(500, {"error": {"message": "stub is broken"}})
                    text = JSON_REPLY if body.get("response_format") else LONG
                    stub.posts.append((self.path, body, text))
                    out = {"model": BLOB, "choices": [{"finish_reason": "stop",
                                                       "message": {"role": "assistant", "content": text,
                                                                   "reasoning_content": "never returned"}}],
                           "usage": {"completion_tokens": 50, "prompt_tokens": 9}}
                    if stub.mode != "llama_notimings":
                        out["timings"] = {"predicted_ms": 2000.0, "predicted_n": 50}
                    return self._send(200, out)
                if self.path == "/api/chat" and not llama:
                    text = JSON_REPLY if body.get("format") == "json" else LONG
                    stub.posts.append((self.path, body, text))
                    return self._send(200, {"model": "stubtag:latest", "message": {"role": "assistant", "content": text},
                                            "done_reason": "stop", "eval_count": 40, "eval_duration": 1000000000})
                stub.posts.append((self.path, body, None))
                return self._send(404, {"error": {"message": "File Not Found", "code": 404}})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.base = "http://127.0.0.1:%d" % self.httpd.server_address[1]
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        self._old = (me.BASE, dict(me._SERVER), dict(me._THINK_OFF))
        me.BASE = self.base
        me._SERVER.clear()
        me.close_replies()
        return self

    def __exit__(self, *exc):
        me.close_replies()
        me.BASE = self._old[0]
        me._SERVER.clear(); me._SERVER.update(self._old[1])
        me._THINK_OFF.clear(); me._THINK_OFF.update(self._old[2])
        self.httpd.shutdown()
        self.httpd.server_close()

    def answered(self):
        return [p for p in self.posts if p[2] is not None]


def run_main(argv):
    old = sys.argv
    sys.argv = ["model_eval.py"] + argv
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = me.main()
    finally:
        sys.argv = old
    return rc, buf.getvalue()


def read_rows(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def test_modules_come_from_this_tree():
    assert os.path.dirname(os.path.dirname(os.path.abspath(core.__file__))) == ROOT, core.__file__
    assert os.path.dirname(os.path.abspath(me.__file__)) == HERE, me.__file__


def test_llama_server_is_found_by_props_and_gets_the_v1_body():
    with Stub("llama") as s:
        assert me.BASE == s.base and "11433" not in me.BASE
        assert me.server_kind() == "llama"
        r = me.chat("label-only", "SYS", "USER", temp=0.6, max_tokens=900)
        r2 = me.chat("label-only", "SYS", "USER2", temp=0.1, max_tokens=200, json_mode=True, keep_alive=0)
        assert s.gets.count("/props") == 1, s.gets          # probed once, then remembered
        assert [p[0] for p in s.posts] == ["/v1/chat/completions"] * 2
        b1, b2 = s.posts[0][1], s.posts[1][1]
        assert b1 == {"model": "label-only", "stream": False, "temperature": 0.6, "max_tokens": 900,
                      "messages": [{"role": "system", "content": "SYS"}, {"role": "user", "content": "USER"}],
                      "chat_template_kwargs": {"enable_thinking": False}}, b1
        assert b2["response_format"] == {"type": "json_object"} and "response_format" not in b1
        for b in (b1, b2):
            assert not ({"think", "options", "keep_alive", "format"} & set(b)), b
        # the same dict shape the ollama path returns, the whole reply, and never the reasoning text
        assert r["message"]["content"] == LONG and r2["message"]["content"] == JSON_REPLY
        assert r["eval_count"] == 50 and r["eval_duration"] == 2000 * 1000000
        assert "never returned" not in json.dumps(r)
        assert me.vram_placement("label-only") == "llama-server (placement not read)"
        assert "/api/ps" not in s.gets


def test_the_body_is_the_one_the_live_hot_lane_sends():
    from core import model_client as mc
    for json_mode in (False, True):
        live = mc._hot_llama_payload("SYS", "USER", 0.4, 512, False, json_mode, None, "m")
        assert me.llama_payload("m", "SYS", "USER", 0.4, 512, json_mode) == live, (json_mode, live)


def test_ollama_lane_keeps_api_chat():
    with Stub("ollama") as s:
        assert me.server_kind() == "ollama"
        r = me.chat("stubtag", "SYS", "USER", temp=0.4, max_tokens=64, json_mode=True)
        assert [p[0] for p in s.posts] == ["/api/chat"]
        b = s.posts[0][1]
        assert b["think"] is False and b["format"] == "json" and b["keep_alive"] == "2m"
        assert b["options"] == {"temperature": 0.4, "num_predict": 64}
        assert "chat_template_kwargs" not in b and "response_format" not in b
        assert r["message"]["content"] == JSON_REPLY and r["eval_count"] == 40
        assert me.vram_placement("stubtag").startswith("fully on GPU")
        assert "ollama" in me.server_header("stubtag") and "stubtag" in me.server_header("stubtag")


def test_a_404_on_api_chat_switches_to_the_v1_body():
    with Stub("llama_noprops") as s:
        assert me.server_kind() == "ollama"                 # /props did not answer, so it starts as ollama
        with contextlib.redirect_stdout(io.StringIO()):
            r = me.chat("label-only", "SYS", "USER")
            me.chat("label-only", "SYS", "USER")
        assert [p[0] for p in s.posts] == ["/api/chat", "/v1/chat/completions", "/v1/chat/completions"]
        assert r["message"]["content"] == LONG and me.server_kind() == "llama"


def test_no_timings_block_falls_back_to_wall_time():
    with Stub("llama_notimings"):
        r = me.chat("label-only", "SYS", "USER")
        assert r["eval_count"] == 50 and 0 < r["eval_duration"] < 60 * 1e9


def test_main_on_llama_names_the_served_model_and_keeps_every_reply_whole(tmp):
    trials, replies = os.path.join(tmp, "trials.jsonl"), os.path.join(tmp, "replies.jsonl")
    with Stub("llama") as s:
        rc, out = run_main(["hot-label", "--legacy-only", "--trials-out", trials, "--replies-out", replies])
        answered = s.answered()
        assert all(p[0] == "/v1/chat/completions" for p in s.posts), {p[0] for p in s.posts}
    assert rc == 0
    assert "llama-server at %s reports model sha256-stubstubstub, Q4_K - Medium, build b1-stub" % s.base in out, out[:900]
    assert "The tag 'hot-label' is only a label" in out
    assert "llama-server (placement not read)" in out
    rows = read_rows(replies)
    assert len(rows) == len(answered) >= 23, (len(rows), len(answered))
    assert "replies written whole: %d calls in %s" % (len(rows), replies) in out
    assert [r["n"] for r in rows] == list(range(1, len(rows) + 1))
    for row, (_path, body, text) in zip(rows, answered):
        assert row["reply"] == text                                      # whole: nothing cut
        assert row["system"] == body["messages"][0]["content"] and row["user"] == body["messages"][1]["content"]
        assert row["json_mode"] == ("response_format" in body)
        assert row["temp"] == body["temperature"] and row["max_tokens"] == body["max_tokens"]
        assert row["transport"] == "llama" and row["tag"] == "hot-label" and row["base"] == s.base
        assert row["served_model"] == "sha256-stubstubstub" and row["finish"] == "stop"
        assert row["completion_tokens"] == 50 and "error" not in row
    assert any(r["reply"] == LONG and "渡" in r["reply"] for r in rows) and any(r["json_mode"] for r in rows)
    trows, bad = tp.load_jsonl(trials)
    assert bad == 0 and len(trows) > 0
    assert sorted(os.listdir(tmp)) == ["replies.jsonl", "trials.jsonl"]


def test_main_on_ollama_still_runs_and_writes_replies(tmp):
    replies = os.path.join(tmp, "replies.jsonl")
    with Stub("ollama") as s:
        rc, out = run_main(["stubtag", "--legacy-only", "--replies-out", replies])
        n = len(s.answered())
        assert all(p[0] == "/api/chat" for p in s.posts)
    rows = read_rows(replies)
    assert rc == 0 and len(rows) == n >= 23
    assert all(r["transport"] == "ollama" and r["served_model"] == "stubtag:latest" for r in rows)
    assert "server: ollama at" in out and "fully on GPU" in out
    assert os.listdir(tmp) == ["replies.jsonl"]


def test_nothing_is_written_without_the_flag(tmp):
    with Stub("llama"):
        cwd = os.getcwd()
        os.chdir(tmp)
        try:
            rc, out = run_main(["hot-label", "--legacy-only"])
        finally:
            os.chdir(cwd)
    assert rc == 0 and os.listdir(tmp) == [] and "replies written" not in out


def test_a_failed_call_is_written_with_its_error(tmp):
    replies = os.path.join(tmp, "replies.jsonl")
    with Stub("llama_500"):
        me.open_replies(replies)
        try:
            me.chat("hot-label", "SYS", "USER")
            raise AssertionError("a 500 must raise")
        except me.urllib.error.HTTPError as exc:
            assert exc.code == 500
        assert me.close_replies() == 1
    rows = read_rows(replies)
    assert len(rows) == 1 and rows[0]["reply"] is None and "500" in rows[0]["error"] and rows[0]["user"] == "USER"


def test_a_replies_path_under_data_is_refused():
    under = os.path.join(ROOT, "data", "J-6565_must_not_exist.jsonl")
    assert me._under_data(under) and me._under_data(os.path.join(ROOT, "data", "lab", "x.jsonl"))
    assert not me._under_data(os.path.join(ROOT, "docs", "lab", "x.jsonl"))
    try:
        me.open_replies(under)
        raise AssertionError("open_replies must refuse a path under data/")
    except ValueError:
        pass
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            me._parse_args(["tag", "--replies-out", under])
        raise AssertionError("the parser must refuse a path under data/")
    except SystemExit as exc:
        assert exc.code == 2 and "data/" in err.getvalue()
    assert not os.path.exists(under)


def main():
    plain = [test_modules_come_from_this_tree, test_llama_server_is_found_by_props_and_gets_the_v1_body,
             test_the_body_is_the_one_the_live_hot_lane_sends, test_ollama_lane_keeps_api_chat,
             test_a_404_on_api_chat_switches_to_the_v1_body, test_no_timings_block_falls_back_to_wall_time,
             test_a_replies_path_under_data_is_refused]
    with_tmp = [test_main_on_llama_names_the_served_model_and_keeps_every_reply_whole,
                test_main_on_ollama_still_runs_and_writes_replies, test_nothing_is_written_without_the_flag,
                test_a_failed_call_is_written_with_its_error]
    failed = 0
    for fn in plain + with_tmp:
        try:
            if fn in with_tmp:
                with tempfile.TemporaryDirectory(prefix="J-6565_model_") as tmp:
                    fn(tmp)
            else:
                fn()
            print("ok    %s" % fn.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL  %s: %s: %s" % (fn.__name__, type(exc).__name__, str(exc)[:600]))
    total = len(plain) + len(with_tmp)
    print("%d/%d tests passed" % (total - failed, total))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
