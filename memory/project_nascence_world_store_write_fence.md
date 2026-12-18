---
name: project-nascence-world-store-write-fence
description: "🟢 LIVE — (stage 2 enforce live since J-2309, post-boot read clean F-3281) World Store Write Fence (designed 2026-09-05, J-0574) — isolation-by-default so one-off scripts and inline diagnostics that import a world-store module cannot spend Du's real matches/oil/provisions. Built 2026-09-06 (J-0610, F-0995): LIVE flag + guard_path() in core/profile.py, wired into all 23 real writer call sites, 48/48 isolated smoke passes; restart-gated, not yet exercised by a real Du boot. D-0179 ruled (redirect-and-warn → hard raise); J-0704 open to implement."
metadata:
  node_type: memory
  type: project
  originSessionId: 6087377a-3b4d-4b97-936a-6b010ff1c4c6
  modified: 2026-09-07T00:00:00.000Z
---

**What it is:** `docs/completed/world_store_write_fence.md` (🟡 BUILT 2026-09-06, J-0610). F-0788/F-0789
(J-0541) found that ~20 of the sixth match box's 22 matches and half a tin of lamp oil were consumed
2026-08-23..09-02 by processes OUTSIDE Du: any script that `import core.study_life` (or provisions,
world_substrate, world_objects, sensorium, garden, garden_life, shore_life, wood_life, life) and calls a
writer while the module's path constants still point at real `data/` files. From inside the module it
looks like one honest step, so no per-tick ceiling can catch it.

**Built (F-0995):** `core/profile.py` gained `LIVE` (default `False`), `mark_live()`, and
`guard_path(path)`; `scripts/run_nascence.py` calls `mark_live()` from its `__main__` guard. All 23 real
writer call sites across the 10 inventoried modules (not ~17 as first estimated — direct source
recount found extra writers in `world_substrate.py` and `sensorium.py`) now route through `guard_path()`.
48/48 isolated smoke passes (not-live redirects to `data/_not_live/<file>`, live writes the real path);
`hud/server.py`'s read paths reconfirmed unaffected. Restart-gated — not yet exercised by a real Du
boot; read J-0694 (~09-13).

**Open (D-0179 RULED 2026-09-06, not yet implemented):** the shipped behavior (silent redirect + one
warning) is being switched to a hard raise/refusal for a non-live process's write — J-0704 open to do
the code change across all 23 call sites.

**Why:** the third instance of the "test/diagnostic leaks into live state" pattern (F-0730/F-0731 fixture
rows, J-0576 log pollution, now world stores) — see [[feedback-test-isolation-live-stores]].

**How to apply:** built and wired; a Claude tool that calls a world-store writer without `mark_live()` is
now redirected under `data/_not_live/` by default rather than touching real state (soon to become a hard
raise instead, per D-0179/J-0704) — but `lab_env.py` isolation remains the deliberate, explicit way to
test these modules, not a substitute for it. Related: [[project-nascence-living-world-upgrade]],
[[project-nascence-garden-living-upgrade]].
