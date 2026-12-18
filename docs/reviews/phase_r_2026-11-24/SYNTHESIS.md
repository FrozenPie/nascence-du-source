# Phase R synthesis (2026-11-24): ten briefs, one page

Source: `brief_01` to `brief_10` in this folder, each written by a research agent that opened sources by URL. This page was written from the agents' hand-back reports and the briefs' own "not verified" lists, not from a second reading of the papers. Most sources were checked at abstract level (PubMed, PMC and Nature pages were blocked). Nothing here is a ruling.

## Auditor claims, checked
| Claim | Result |
|---|---|
| 2025 Ghibellini and Meier meta-analysis: no memory advantage for unfinished tasks, general tendency to resume | Exists; abstract confirms both parts. The "about 67%" figure is **not in the abstract** (secondary sources give 66.79% over 20 studies); the resumption evidence is for experimenter-imposed interruptions only. |
| 2024 spontaneous-thought study of 3,359 people (Mildner and Tamir) | Real, but 3,359 is **responses from 1,679 participants**, not people. |
| 2024 curiosity and optimal-exploration review (Poli et al., TICS) | Exists, matches the description; abstract only. |
| Boredom as effort-versus-reward in anterior insula and cingulate | **Not supported** by the sources opened (cingulate appears for fatigue and foraging value; insula involvement is called inconsistent). |
| Basal ganglia suppress all but the strongest signal | **Mis-stated.** The model describes disinhibition of the most salient channel; dopamine level changes how many are selected; salience comes from the requesting channels. |
| Octopus: a narrow brain-arm link forces local autonomy | The authors' **inference**, not an established mechanism; the evidence shows selection at several levels. |
| Hard three-goal limit | The source itself calls it untested inference. |
| "People cannot stand doing nothing" (Wilson 2014) | Contested (Fox et al. commentary). |
| Stateless model cannot self-initiate except through scaffolding | **Untested**: every no-task LLM-agent study opened used an external re-invocation loop and memory and none ran an ablation. The strong form is not supported. |

## What the literature says that bears on the plan
1. **No verified account of how spontaneous thought becomes an act** (brief 1). Four competing mechanisms for Q2: accrued pressure crossing a threshold, noise crossing a weak-drive threshold, content or structure carrying the act, aversion to idleness. The last two need no authored imperative.
2. **Stopping is a moving threshold and felt completion is fallible** (brief 6): supports Q5 as a judge plus a felt state that is treated as unreliable.
3. **Naming is not supplying** (brief 7): affordances come from the situation, ideomotor accounts need an experienced or observed effect, self-generated option sets differ from supplied ones, and listed LLM tools are steered by wording and position (supports D-1036). Widening regex rows only recognises acts he already describes; a new act kind is naming. No evidence found that a first use needs neither naming, experience nor observation (absence of evidence only). For E6 this means adding draw, code and wrist as kinds is a new act of naming, not a neutral measurement.
4. **Goals coexist with one winner at a time; relation type matters** (brief 10): rivals serving the same purpose suppress each other more, helpers do not, so the relation between loops should be stored (Q12). Stickiness is the human default (goal shielding; brief 4), which matches Du's recency-winner pattern (E8) but Du has no commitment term, no goal-relation term and no backward-inhibition counterweight.
5. **The split cases fail differently** (brief 4): a parent decays while a child runs; parallel lanes interfere through a bottleneck; interruption and resumption can become rumination.
6. **Resumption is cue-triggered** (brief 2): only the prospective-memory route transfers to Du; there is no standing tension. Plan-making can stand in for completion.
7. **Boredom is an opportunity-cost signal, curiosity pulls toward information** (brief 3); whether they are mirror images is open. Du's `felt_note` is a state and `escape()` an imperative, which fits E1 b1 versus b2.
8. **A feeling of knowing is a cue-based guess** (brief 5); Du's frontier questions carry no such signal, which fits E7 and E10.
9. **Selection is hierarchical, with salience supplied by the requesting channels** (brief 9): the whole does select, but a loop that only exposes state is consistent with D-1034.

## Predictions the briefs hand to Du's logs (none run yet except where noted)
- Act hazard against run length, stratified with a permutation null (brief 1; an unstratified pass found it falls, 0.27 to 0.11, which does not support plain accumulation).
- Displaced pursuits return more often when the interposed thought shares rare tokens with them (brief 4); A-B-A return rate in `data/pursuits_shadow.jsonl` (brief 10); switch-event test (brief 9).
- Next-thought overlap after a question mark, on the idle train rather than the cycle (brief 6; the crude check found no difference, 0.111 against 0.107, and used the wrong unit).
- Familiarity-and-accessibility proxy against organic return of questions (brief 5).
- Since 09-29, 1,983 of 5,603 dispatches were hand-declined; draw is mentioned in 177 rows but led to 1 dispatch, wrist 67 rows and 4, code 134 rows and 0 (brief 7, the agent's own counts).

## Open for the founder
- **E6** (draw, code, wrist as kinds in the `act` field): the literature says this is naming, not neutral. Rule before it is run.
- Q12 relation types and the "one winner per moment" shape feed Phase D, Row 13 first.
