"""J-5745: whole idle-prompt capture. Temp paths only, no model calls."""
import json, os, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import idle_prompt_capture as ipc
from core import prompt_budget as pb

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    ipc._DIR = td / "cap"
    pb._LOG, pb._PROV, pb._SAMPLES = td / "shadow.jsonl", td / "prov.jsonl", td / "samples.jsonl"
    long_sys, parts = "S" * 40000, ["part one", "part two " + "x" * 30000]
    up = "wrap\n" + "\n".join(parts) + "\nend"

    def call(source=ipc.SOURCE):
        pb.observe_assembly(parts, system_prompt=long_sys, source=source, cycle_id="c1", user_prompt=up,
                            mid_thread=False, wandering=True)

    os.environ.pop(ipc.ENV_FLAG, None)
    call()
    assert not ipc._DIR.exists(), "off must write nothing"

    os.environ[ipc.ENV_FLAG] = "1"
    call("other.site")
    assert not ipc._DIR.exists(), "other sources are not captured"
    ipc._DIR.mkdir()
    for i in range(1, ipc.KEEP_DAYS + 3):
        (ipc._DIR / f"2000-{1 + i // 28:02d}-{1 + i % 28:02d}.jsonl").write_text("{}\n")
    (ipc._DIR / "notes.txt").write_text("keep")
    call(); call()
    days = sorted(ipc._DIR.glob("*.jsonl"))
    assert len(days) == ipc.KEEP_DAYS and (ipc._DIR / "notes.txt").exists()
    rows = [json.loads(l) for l in days[-1].read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 2
    r = rows[0]
    assert r["system_prompt"] == long_sys and r["user_prompt"] == up
    assert r["part_chars"] == [len(p) for p in parts] and r["wandering"] is True and r["mid_thread"] is False
    ipc._DIR = td / "afile"
    ipc._DIR.write_text("not a folder")
    assert ipc.capture("s", "u", source=ipc.SOURCE) is False
print("OK J-5745")
