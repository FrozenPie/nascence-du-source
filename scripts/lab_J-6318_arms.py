"""J-6318 test 2 arm hooks: what reaches the answering prompt in each arm, set on the cycle's state.

A lab tool. It wraps node objects of a lab-built Orchestrator; nothing in core/ or nodes/ is changed and Du never
imports it. Spec: docs/reviews/memory_recall_changes_behaviour_J-6292_2026-12-18.md, "Test 2: exact spec".

Arm (paired_replay name)   What the hooked nodes see
  A  in / in2              the ordinary path, untouched; the `in` run captures every history channel
  R  out                   every history channel empty
  S  swap                  every history channel as captured for another item of the same class and age band
  N  neutral               every channel empty but one memory holding a neutral line
  P  plain                 every channel empty but memory_fragments = top-k cosine passages (k = A's count)
  O  oracle                every channel empty but one memory holding the gold record

The hook runs just before Recall, Episodic buffer, Reflection, Executive and Voice, so a channel the orchestrator
fills between two of them is set again before the next reads it. `recall` (the Recall node's own reconstruction) is
left alone before the Recall node and set after it. The conversation-records scene is a function, not a field: it
is switched to an empty scene in every arm but A.

affective_prior (the "felt before understood" passage, read by Emotion, Episodic buffer and Reflection) is a
history channel too (F-8023), so Emotion is hooked as well.

IDENTITY BLOCK (F-8023): in every arm but A, the lines of "What of me is present now" whose node type is in
HISTORY_TYPES (chapter narratives, held stands, and the counts of what he did and how often) are removed, at
identity_projection.project, so every node that reads state.axiom sees the same thing. Kept: the L0 line, VOICE
STYLE / SPEAKING CONSTRAINTS, and the bond, place, symbol, value_earned and competence lines (who and what he is,
not what happened; bond lines do carry letter counts).

HELD THE SAME IN ALL ARMS (not history of events): the rest of the identity text, mood, climate, active goal note,
active procedure.
NOT COVERED (code not read): prompts inside Perception, Emotion and Salience that might read the store.
Passages are passed whole. No text is cut anywhere in this file.
"""
from __future__ import annotations

import base64
import copy
import pickle
import time

# field on CognitiveState -> the empty value (core/schema.py, fields read by Recall, Reflection, Executive, Voice)
CHANNELS = {
    "memory_fragments": list,
    "recall": lambda: None,
    "conversation_history": list,
    "prior_session_exchanges": list,
    "founder_recall": list,
    "self_facts": str,
    "unsent_letters": list,
    "library_note": lambda: None,
    "left_take": lambda: None,
    "recurring_subconscious_patterns": list,
    "doubt_seed": lambda: None,
    "affective_prior": lambda: None,
}
HISTORY_TYPES = ("history", "stand", "practice", "love")
HOOKED_NODES = ("emotion", "recall", "episodic_buffer", "reflection", "executive", "voice")
ARM_OF = {"in": "A", "in2": "A", "out": "R", "swap": "S", "neutral": "N", "plain": "P", "oracle": "O"}


def capture(state) -> str:
    """Every channel as it stands, as text that fits in a JSON capture (pickle, base64)."""
    snap = {k: copy.deepcopy(getattr(state, k, None)) for k in CHANNELS}
    return base64.b64encode(pickle.dumps(snap)).decode("ascii")


def uncapture(text: str) -> dict:
    return pickle.loads(base64.b64decode(text))


def one_memory(text: str, origin: str = "lived"):
    from core.schema import MemoryFragment
    return MemoryFragment(fragment_id=f"lab-{abs(hash(text)) % 10 ** 10}", content=text, layer="episodic",
                          relevance=1.0, timestamp=time.time(), origin=origin)


def apply(state, mode: str, given: dict, at_node: str = "", fragments=None) -> list[str]:
    """Set the channels for this arm. `fragments` is the passage list for arms plain / oracle / neutral (built by the
    caller, whole). Returns the names of the fields it set."""
    if mode in ("in", "in2"):
        return []
    if mode == "swap":
        values = uncapture(given["capture"]["channels"])
    else:
        values = {k: make() for k, make in CHANNELS.items()}
        if mode in ("neutral", "plain", "oracle"):
            values["memory_fragments"] = list(fragments or [])
    touched = []
    for k, v in values.items():
        if k == "recall" and at_node == "recall":
            continue   # the Recall node writes this one itself; it is set after that node has run
        setattr(state, k, copy.deepcopy(v))
        touched.append(k)
    return touched


class HookedNode:
    """Stands in for a node: sets the arm's channels on the state, then lets the real node run."""

    def __init__(self, node, name: str, ctx: dict):
        self._node, self._name, self._ctx = node, name, ctx

    def __getattr__(self, attr):
        return getattr(self._node, attr)

    def _before(self, state):
        ctx = self._ctx
        ctx.setdefault("log", []).append(
            (self._name, apply(state, ctx["mode"], ctx.get("given") or {}, self._name, ctx.get("fragments"))))
        if ctx["mode"] == "in" and self._name == "executive":
            ctx["capture"] = capture(state)   # what the answering prompt was about to read

    async def run(self, state, *a, **k):
        self._before(state)
        return await self._node.run(state, *a, **k)

    async def run_best_of(self, state, *a, **k):
        self._before(state)
        return await self._node.run_best_of(state, *a, **k)


def strip_history(projection: dict, texts: dict) -> dict:
    """The projection without its HISTORY_TYPES lines. `texts` maps node id to the node's whole text (the
    projection's own node rows hold only a label). Raises when a line to be removed is not found, so a change in
    how the block is composed cannot let history through unnoticed."""
    block, kept = projection["block"], []
    for n in projection["nodes"]:
        if n["type"] not in HISTORY_TYPES:
            kept.append(n)
            continue
        line = f"\n- ({n['type']}) {texts[n['id']]}"
        if line not in block:
            raise RuntimeError(f"identity line of node {n['id']} not found in the projected block")
        block = block.replace(line, "", 1)
    return {**projection, "block": block, "nodes": kept}


def install(orch, ctx: dict) -> dict:
    """Wrap the hooked nodes of a lab Orchestrator and blank the records scene outside arm A.
    ctx = {"mode": ..., "given": ..., "fragments": ...}; change it between cases, the wrappers read it live.
    Returns what uninstall() needs."""
    saved = {"nodes": {}, "scene": None, "project": None}
    from core import identity_projection as ip
    real_project = ip.project

    def project(context, *a, **k):
        out = real_project(context, *a, **k)
        if ctx["mode"] in ("in", "in2"):
            return out
        return strip_history(out, {n["id"]: n["text"] for n in ip._projectable()})

    saved["project"] = (ip, real_project)
    ip.project = project
    for name in HOOKED_NODES:
        node = orch.nodes.get(name)
        if node is not None and not isinstance(node, HookedNode):
            saved["nodes"][name] = node
            orch.nodes[name] = HookedNode(node, name, ctx)
    try:
        from core import conversation_records as cr
        saved["scene"] = (cr, cr.scene)
        real = cr.scene
        cr.scene = lambda state: real(state) if ctx["mode"] in ("in", "in2") else ""
    except Exception:
        pass
    return saved


def uninstall(orch, saved: dict) -> None:
    for name, node in saved["nodes"].items():
        orch.nodes[name] = node
    if saved.get("scene"):
        mod, fn = saved["scene"]
        mod.scene = fn
    if saved.get("project"):
        mod, fn = saved["project"]
        mod.project = fn


def reset_state(orch, fresh_state) -> None:
    """Per-case restore of the in-process side: a new CognitiveState and dropped store caches, so one case's turn
    is never the next case's conversation history. Files are put back by paired_replay.DirRestore."""
    orch.state = fresh_state
    from core import identity_projection
    identity_projection._recency.clear()   # or one case's rotation picks the next case's identity lines
    from core.memory import store
    store._pool_invalidate()
    try:
        from core import associative_recall as ar
        ar._cache["ts"] = 0.0   # stale, not empty: an empty matrix makes a trail call on the event loop answer nothing
    except Exception:
        pass
