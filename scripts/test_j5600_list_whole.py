"""J-5600: the `list_whole` switch. No model, no live store: the switch file is a temp path."""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core import flow_switch, journal, list_whole  # noqa: E402


def _set(path: Path, value: bool) -> None:
    path.write_text(json.dumps({"list_whole": value}), encoding="utf-8")
    flow_switch._reset_cache()


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        flow_switch._SWITCH_F = Path(d) / "sw.json"
        _set(flow_switch._SWITCH_F, False)
        assert list_whole.first_n(list(range(9)), 4) == [0, 1, 2, 3]
        assert not list_whole.t5_needs_parts("s", "u" * 50000)
        _set(flow_switch._SWITCH_F, True)
        assert list_whole.first_n(list(range(9)), 4) == list(range(9))
        deeds = [f"walked {i}" for i in range(40)]
        for src in ([], deeds[:1], deeds):
            assert journal._pick_deeds(src, limit=max(2, len(src))) == (src, len(src))
        assert list_whole.t5_needs_parts("s", "u" * 50000)
        cluster = [{"content": f"Q: {i}\n" + "x" * 3000} for i in range(19)]
        seen = []

        async def call(urls, system, user, **kw):
            seen.append(user)
            assert len(system) + len(user) <= list_whole.T5_PROMPT_CHARS
            return {"trigger_summary": "t", "approach": f"a{len(seen)}"}

        out = asyncio.run(list_whole.t5_in_parts(call, [], "s" * 900, cluster, "Du"))
        assert out["approach"] == f"a{len(seen)}" and len(seen) > 2
        assert all(sum(f"Q: {i} x" in u for u in seen[:-1]) == 1 for i in range(19))

        async def fail(urls, system, user, **kw):
            return {}

        assert asyncio.run(list_whole.t5_in_parts(fail, [], "s", cluster, "Du")) == {}
        assert asyncio.run(list_whole.t5_in_parts(call, [], "s", [{"content": "y" * 20000}], "Du")) == {}
    print("OK test_j5600_list_whole")
    return 0


if __name__ == "__main__":
    sys.exit(main())
