"""J-5940 (D-1463): judge-1 and the eye moved to the 26B on :11442, and each switch brings the old server back.
No model, no server, no store is touched."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHILD = r'''
import base64, io, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/scripts")
moved = sys.argv[2] == "new"
from core import dreamer_engine as de
import core.left_lane as ll, core.peers as peers, core.lane2 as lane2, core.image_eye as eye
import supervisor as sup
url = "http://127.0.0.1:11442" if moved else "http://127.0.0.1:11439"
assert ll.BASE_URL == lane2._TIEBREAK_LANE2 == url == peers.PERSONAS["twain"]["url"], (ll.BASE_URL, url)
assert ("judge1_hub" in sup.SERVERS) != moved and ("eye_ollama" in sup.SERVERS) != moved, list(sup.SERVERS)
assert ("--mmproj" in sup.SERVERS["dreamer_hub"]["args"]) == moved
assert de.sleep_idle_s() == (900 if moved else 60)
got = de.post_args(ll.BASE_URL, {"messages": [{"role": "user", "content": "x"}], "format": "json",
                                 "options": {"temperature": 0.0, "num_predict": 350, "num_gpu": 0}, "keep_alive": "30m"})
if moved:
    assert got["url"] == url + "/v1/chat/completions"
    b = got["json"]
    assert b["max_tokens"] == 350 and b["response_format"] == {"type": "json_object"} and "options" not in b
    assert b["chat_template_kwargs"] == {"enable_thinking": False} and ll.JUDGE_TIMEOUT_S == 900
    assert de.chat_reply({"model": "m", "choices": [{"message": {"content": "{}"}}]})["message"]["content"] == "{}"
    from PIL import Image
    f = io.BytesIO(); Image.new("RGB", (8, 8)).save(f, "WEBP")
    body = eye._post_args("p", base64.b64encode(f.getvalue()).decode(), url, de.GEMMA_TAG)["json"]
    assert body["messages"][0]["content"][1]["image_url"]["url"].startswith("data:image/png;base64,")
else:
    assert got["url"] == url + "/api/chat" and got["json"]["options"]["num_predict"] == 350 and ll.JUDGE_TIMEOUT_S == 240
    a = eye._post_args("p", "AAAA", "http://127.0.0.1:11446", "qwen3.5:9b")
    assert a["url"].endswith("/api/chat") and a["json"]["messages"][0]["images"] == ["AAAA"]
print("PASS", sys.argv[2])
'''

fails = 0
for which, judge1, eye in (("new", "moe", "moe"), ("old", "12b", "qwen")):
    env = {**os.environ, "NASCENCE_DREAMER_ENGINE": "gemma", "NASCENCE_JUDGE1_ENGINE": judge1, "NASCENCE_EYE_ENGINE": eye,
           "NASCENCE_TEST_FENCE": "1"}   # J-6471: the child may not write live data/ (supervisor_events.log)
    r = subprocess.run([sys.executable, "-X", "utf8", "-c", CHILD, str(ROOT), which], env=env, cwd=str(ROOT),
                       capture_output=True, text=True, timeout=240)
    print(r.stdout.strip()[-400:] or r.stderr.strip()[-1500:])
    fails += r.returncode != 0
sys.exit(1 if fails else 0)
