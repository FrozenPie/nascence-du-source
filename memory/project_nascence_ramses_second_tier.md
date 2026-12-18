---
name: project-nascence-ramses-second-tier
description: "FROZEN 2026-08-30 (D-0101) -- Ramses LLM tier stays exactly as deployed, no further reshuffling. Standing layout: falcon3:7b @ :11436 (reserve), granite3.1-moe:3b @ :11437 (tiebreak+worth-judge), mixtral:8x7b @ :11438 (defeater+dream), command-r7b @ :11441 (background lane + Lane2/Witness stopgap, D-0058)."
metadata: 
  node_type: memory
  type: project
  originSessionId: 5806a02d-4368-4fb6-b86b-d6ade573f337
  modified: 2026-08-30T00:00:00.000Z
---

**For:** three instrument-measured findings (not assumed) from 2026-08-20: station load inverted against
hardware, the 1650 Super already serving undirected, and the i9's 48GB genuinely idle. Diagnosis: "not
enough resources" was wrong; the real problem was "nobody is allocating." §1-4 (the original phased plan)
and §5.1-5.4 (the 08-27/28 redistribution + ollama-retirement history) are historical record now — the
tier moved fast through several real layouts (see the plan doc itself for that full chain) before landing
on the frozen state below.

**Current standing layout (D-0101, 2026-08-30 freeze — "we have shuffled too much," founder):**
| Port | Model | Role |
|---|---|---|
| `:11436` | `falcon3:7b` | reserve, unwired by design |
| `:11437` | `granite3.1-moe:3b` | judge tiebreak + curiosity worth-judge |
| `:11438` | `mixtral:8x7b` | commitment defeater + dream primary (yi:34b @ :11442 failover) |
| `:11441` | `command-r7b` | background lane (sole 3070 tenant) + Lane2/Witness |
| `:11444` | `deepseek-r1:7b` | **not live** — D-0057's planned seat, standup never happened, not pursued |

**Why :11441 does double duty:** D-0057 (08-28 evening) planned the Witness on a dedicated deepseek/i9
hub (:11444) with Lane2 paused until it verified. That hub never stood up (Antigravity's standup never
landed in NASCENCE_NOTES.md). **D-0058** (same evening, founder: "I want it on command for the moment")
stop-gapped the Witness onto the live command-r7b/:11441 hub instead of waiting — un-paused Lane2,
accepting a known quality gap (command-r7b 0.875 vs deepseek 0.932 in the lab) for the Witness ticking
that day. **D-0101** (2026-08-30) generalizes that stopgap into a freeze across the whole tier: nobody is
actively pursuing :11444 or any further reshuffling right now. Both decisions' defeaters name what would
reopen this (echo-disease in lane2_shadow.jsonl, background-lane degradation, or the founder revisiting).

**A real toolchain gap this freeze surfaced:** D-0058 was never recorded in the plan doc at all despite
being ruled the same evening as D-0057 — a session working J-0314 (Ramses fabric verification) caught the
drift between the doc's claimed "final" layout and what `core/lane2.py` actually runs. **J-0314 itself is
now closed moot**: its whole premise (wait for Antigravity's :11444 report, then flip the pause flag) was
already overtaken by D-0058 before this session started.

**Working method (still standing):** a Ramses-side Claude session does standup/verification only, up to
"the hub serves an HTTP endpoint"; the Nascence session owns all wiring and verifies independently.
Antigravity is explicitly not to be used on Ramses for this work (standing founder position) — consistent
with D-0101 not depending on Antigravity's standup ever landing.

Related: [[project-antigravity-off-project]] (the standing distrust this plan's working-method section
carries forward), [[project-nascence-lane2-the-witness]] (D-0058's own plan, the Witness stopgap's home).
