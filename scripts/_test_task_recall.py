"""core/task_recall: one Recall pass on a task-mode human cycle. No model, no live stores."""
import asyncio, contextlib, sys, types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from core.task_recall import attempt_recall_without_pass


class Stages:
    @contextlib.asynccontextmanager
    async def stage(self, name):
        yield


class Recall:
    def __init__(self, boom=False):
        self.calls, self.boom = 0, boom

    async def run(self, state):
        self.calls += 1
        if self.boom:
            raise ValueError("boom")
        state.recall = types.SimpleNamespace(confidence=0.9, tensions=[])


def case(max_passes=0, input_type="human", should=True, boom=False):
    node = Recall(boom)
    orch = types.SimpleNamespace(state=types.SimpleNamespace(input_type=input_type, recall=None),
                                 nodes={"recall": node}, _should_recall=lambda: should)
    out = asyncio.run(attempt_recall_without_pass(orch, max_passes, Stages(), "test"))
    return out, node.calls, orch.state.recall is not None


assert case() == (True, 1, True)
assert case(max_passes=1) == (False, 0, False)          # the loop already runs Recall
assert case(input_type="internal") == (False, 0, False)
assert case(should=False) == (False, 0, False)
assert case(boom=True) == (False, 1, False)             # failure leaves the raw-memory path
print("OK 5/5")
