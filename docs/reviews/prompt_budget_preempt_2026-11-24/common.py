"""Shared helpers for the prompt-budget pre-emption study (read-only; no model calls)."""
import json, re, os, sys

ROOT = "C:/Nascence"
OUT = ROOT + "/docs/reviews/prompt_budget_preempt_2026-11-24"
CPT = 3.0  # chars per token used by core/model_client._cap_prompt and core/prompt_budget


def jl(path, errors="replace"):
    """Yield parsed rows of a jsonl, skipping bad lines."""
    with open(path, encoding="utf-8", errors=errors) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except Exception:
                continue


def q(a, p):
    a = sorted(a)
    if not a:
        return None
    return a[min(len(a) - 1, int(len(a) * p))]


def window_tokens(node: str) -> int:
    """Mirror of core.model_client._num_ctx_for under the CURRENT code (2026-11-24, after 3fda5672 / 451dd687)."""
    node = node or ""
    table = {"11433": 24576, "11441": 4096, "11439": 8192, "11440": 8192, "11442": 8192}
    for port, n in table.items():
        if port in node:
            return n
    return 8192


def window_chars(node: str) -> int:
    """Mirror of core.model_client._cap_prompt threshold: llama-server CPU lanes 12000 chars, else num_ctx*3."""
    node = node or ""
    if ":11460" in node or ":11470" in node:
        return 12000
    return int(window_tokens(node) * CPT)


def write_csv(path, header, rows):
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
