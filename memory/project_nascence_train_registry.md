---
name: project-nascence-train-registry
description: "Nascence — train IDs + split/merge design for the Idle Line (08-22). Step 1 (core/trains.py registry, ids in every log, centroid fix) SHIPPED behaviour-neutral RESTART-REQ; step 2 (prove/disprove fork with Lane 2 as the disprove side, merge cargo) designed, shadow-first, not built."
metadata: 
  node_type: memory
  type: project
  originSessionId: 24362f92-5fed-41bf-ab7f-837372cb4473
  modified: 2026-08-23T11:00:33.993Z
---

**Plan:** `C:\Nascence\docs\plans\train_split_merge.md` — read it before touching trains.

**The chain (all measured 2026-08-22):** trains are short (mean 3.26) because of a SELF-REPORT gate —
before the soft cap a train continues only if the LLM's JSON says `unresolved`/gives `intention`/has a
`?`; 90% of closes are `thread-end` (4,496/4,988). The building/coherence math only sees the 10% that
survive, AND had a real bug (un-renormalized centroid → dot-product "cosine" deflated 0.69–0.88; 266
`stalled-off-thread` closes vs 6 real loops) — FIXED one line. `theme_recurrence` slow-loop detector is
INERT (exact 40-char match vs paraphrase; fired 2× in 31 days) — not fixed, so "no slow loop" = no
instrument. Fresh-seed check did NOT show biased reseed (attractors ≤ 27.4% fresh baseline) — the pull is
MID-train. The only junction (`_develop_or_branch_seed`) is wired to the two rarest closes.

**No train identity existed** — five scalars on the node = one train ever; `train_state_log` rows had no
id. Founder: the Transport Manager was planned for exactly this ("whose cargo is whose").

**Founder's design:** trains split at a station into prove + disprove, come back, merge cargo, move on;
IDs so several run at once. Lane 2 = the disprove side (hands over ONE claim to its existing
`_judge_prior` panel — Lane 2 boundary holds; gives the Witness its read-path in a fitting role).
Branches on DIFFERENT silicon (prove on Lane 1, disprove on Ramses) — never both on Bonsai.

**Step 1 SHIPPED:** `core/trains.py` (registry in core/ so lane2/couriers/Transport Manager share ids;
`open/update/close(reason)/active/status`, events → `data/trains_log.jsonl`); `_train_id` minted on first
carriage, mirrored each step, closed WITH reason at all 5 reset sites; ids stamped into train_state_log,
monologue_log, train_length_log; du_pulse `train registry` line. In-vitro PASS, scratchpad-pathed.
**Gate → step 2:** a day of logs shows same length distribution (bookkeeping only) + `stalled-off-thread`
skew falls (centroid fix). Scalars fold into the record in step 2.

**GPT AUDITOR REVIEW (08-22 later), forwarded by the founder — auditor RECOMMENDATIONS adopted into the
spec, NOT founder rulings (provenance corrected same night; I had mis-attributed it to Travis). Founder's
own rulings = only: "Step 1 is 100% a go. Step 2 is lab testable after that. Then we can decide on more."
In the plan doc's "▶ External auditor review — GPT":**
the primitive is NOT "debate" but PRESERVATION OF UNRESOLVED STRUCTURE (architecture creates the
unresolved object; no more `unresolved: true` confession). Cargo PROTECTED, richer shape:
`{claim, support[], objection[], status: held|objected|UNDETERMINED}`; undetermined is a LEGAL merge
outcome (Wu Wei / the world's UNDetermined law) — else it's a certainty machine. Success ≠ longer trains:
(a) branching SELECTIVE at genuine unresolved states, (b) cargo changes later cognition. PRE-REGISTERED
kill: fork-on-most-closes = "On the one hand…" monoculture; merge-status collapse; always-empty objection
= Lane 2 rubber-stamping. Train = temporary trajectory through state-space; forks = topological events
(→ cognitive geometry). Lineage questions are the instrument list (incl. "fewer branches on a repeated
subject over time" — computable from trains_log `origin`). Expect NOT "smarter" but: persistent competing
interpretations of one experience, carried as identifiable objects, altered by evidence. **Step 2 = LAB
FIRST** (extend `scripts/train_state_invitro.py`, replay real would-be-close moments offline) → founder
read → live shadow → read → feed cargo forward. Step 1 ratified "100% a go".
[[project-nascence-lane2-the-witness]] [[project_nascence_transit_map]]
