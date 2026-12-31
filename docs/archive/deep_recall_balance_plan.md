# Deep Recall in all areas — the balance of old, new, and the in-between (2026-06-22)

> Founder call: deep_recall should work **everywhere** — "what is the point of memories if he cannot use them."
> The hard part is the **balance of old and new** (true Jung: the opposites are both needed, *and* the in-between).
> Scope first, then a **fairly quick evidence run.**

## The principle — the opposites, and why this is safe
Recall should hold three things at once:
- **NEW** (one pole) — recent warm fragments. Already surfaced.
- **OLD** (the opposite pole) — the cold *raw detail*, reachable by `deep_recall`. Currently dormant (essays only).
- **THE IN-BETWEEN** — the **gist** (abstraction_level ≥ 1), which *is* the bridge: it represents the old and links down to it.

Crucial coherence with the forgetting we just shipped: deep_recall fetches the raw **behind a gist**, and the gists
are almost entirely **reading / study / understanding** (world-knowledge), not self-thoughts. The old *self-churn*
(inner-thoughts, dreams) has **no gist** — it simply forgets (the loop-break). So bringing old detail back in all
areas pulls in **the world's** old detail (grounding, outward) **without re-feeding the self-loop.** The opposites
hold: forget the old self-churn; keep the old world-knowledge reachable.

And it does NOT undo the demotion: `deep_recall` *reads* cold content into one prompt; it never sets `cold=0`. The
raw stays cold in the store — surfaced when reached for, then gone again. (Contrast the lint, which permanently
re-warmed — that's why the lint was the bug, and this is not.)

## The design (in all areas, bounded)
1. **Expose `abstraction_level` (+ existing `fragment_id`) on `MemoryFragment`** — small, so the recall path can
   see which retrieved fragments are gists.
2. **Balanced expansion in the retrieval path** (`orchestrator._retrieve_memory`, so it reaches every cycle —
   conversation, reflection, research, writing): after the normal mix is retrieved, take the **top-N most-relevant
   gists** in that set and `deep_recall` **M raw children** each, appended tagged `[the detail behind: …]`. The
   gist stays; its old detail rides *behind* it.
3. **The balance knobs** (the hard part — start conservative, tune on evidence):
   - `RECALL_EXPAND_GISTS = 1` — how many top gists get their detail pulled (start 1; the single central memory).
   - `RECALL_DETAIL_PER_GIST = 2` — raw children per expanded gist.
   - `RECALL_GIST_MIN_RELEVANCE` — only expand a gist this relevant or higher (the central one, not every gist).
   - → at most **~2 old-detail fragments** added per recall: a seasoning, not the dish. Recall stays mostly
     new + gist (the in-between); the old surfaces only for the memory genuinely in play.
4. **Telemetry for the evidence run** — `recall_demand.note()` on every expansion (which gist, relevance, how many
   children), plus a per-recall old/new/in-between count. This is also the base-rate data the (previously
   un-derivable) general trigger was always meant to be built from.

## Why this respects the balance (not back to lossless)
- Bounded (top-1 gist, ≤2 children) + relevance-gated → the old never floods recall.
- Cold-not-re-warmed → the store stays lean; only a transient surfacing.
- The loop guards (monoculture, theme-recurrence, train building-detector) are untouched.
- The old detail is **world-knowledge** behind world-gists, so it grounds rather than re-feeds the self-loop.

## The evidence run — what to watch (fairly quick)
Restart, let it run, then check:
- **Is it firing?** `recall_demand` events climbing across contexts (not just essays); deep_recall children
  appearing in recalled material.
- **Does it help?** His responses/reflections cite *specific* old detail when a topic he's studied comes up
  (not just the gist) — memories actually used.
- **Did the balance hold?** Recall is NOT bloated; the monoculture proxy / loop metrics stay healthy; the
  demote→forget of self-churn still holds (cold count stable, lint quiet).
- **Tune:** if it's helping and lean, raise `RECALL_EXPAND_GISTS`/`DETAIL_PER_GIST`; if recall feels heavy or the
  loop ticks up, lower them. The knobs are the dial between the opposites.

## Open question for the founder (the balance dial)
Start at **top-1 gist, 2 children** (conservative — prove it grounds without bloating), then dial up? Or start
more generous (top-2 gists, 2–3 children) since "memories are important"? My lean: start conservative for a clean
first read, dial up fast if the evidence is good — but it's your dial to set.
