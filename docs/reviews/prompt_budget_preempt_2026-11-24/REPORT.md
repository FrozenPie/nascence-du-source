# Prompt size and composition, before restart (2026-11-24)

Written by a research agent from `data/llm_calls.jsonl`, `data/training/*.jsonl`, `data/idle_prompt_samples.jsonl` (518 full idle prompts), `data/prompt_budget_shadow.jsonl` and source-length stores; I (Claude) wrote this file from its hand-back because it could not write it. Numbers are **M** (a script printed it) or **P** (projected, assumption stated). I have not re-run its scripts; they and the CSV tables are in this folder. All logs end 2026-11-24 09:16, before commits 3fda5672 and 451dd687, so every M is "today under the old cuts".

Windows (core/model_client.py): hot :11433 = 24,576 tokens = 73,728 chars; :11441 = 4,096 = 12,288 chars; everything else, including the Ramses hubs :11437/:11438/:11444/:11445 (not in the table, default), = 8,192 = 24,576 chars. 3 chars/token is conservative; measured 3.4 to 4.9 (median about 4.2). System prompt and generation share the window.

## Closest to the window today (M)
| Station | Lane / window | n | median | p95 | max |
|---|---|---|---|---|---|
| ConsolidationNode (Nov training) | :11441 / 12,288 | 159 | 6,985 | 7,492 | 18,048 (5 of 159 already over; p99 14,840) |
| left_lane bucket | :11438+:11439 / 24,576 | 212 | 6,651 | 12,002 | 12,348 |
| grounded_learning.consolidate | :11441 / 12,288 | 17 | 4,825 | 4,851 | 4,851 |
| symbolic_reading | :11441 / 12,288 | 3 | 3,315 | 3,412 | 3,412 |
| shadow_distill | :11441 / 12,288 | 35 | 3,045 | 3,380 | 3,380 |
| idle `_think` | hot / 73,728 | 636 | 7,179 | 11,755 | 14,547 |
Nothing on the hot lane is near its window. Idle p99 12.9k is 17.5% of 73,728.

## Idle prompt composition (M, 518 samples)
Whole prompt median 6,822, p95 12,858, max 14,547.
| Part | Fires | Median chars | Share |
|---|---|---|---|
| SYSTEM prompt (155 variants) | 100% | 3,948 (p95 8,302) | 62.7% |
| Carry / absence line | 100% | 888 | 11.3% |
| MID-THREAD block | 68% | 844 | 7.4% |
| Place / scene | 96% | 258 | 3.4% |
| "Something you asked" | 25% | 816 | 2.5% |
| Question lines | 65% | 211 | 2.3% |
| Innate "WHAT YOU ALREADY KNOW" | 23% | 789 | 2.2% |
| Wrapper | 100% | 115 | 1.4% |
| Opener-diversity | 53% | 194 | 1.3% |
Every other part is under 0.7%. The system prompt's inner parts are not measured (only its sha1 is stored).

## Projection now that cuts are gone (P)
Method: uncut length drawn from the measured length distribution of the source text, conditioned on being longer than the old limit.
- **Idle:** growth per prompt mean +566, median +126, p95 +2,953, p99 +4,439; projected p99 14,345 = 19.5% of the hot window. Driver: the dream line, +378 per prompt on average (fires in 27%, adds +1,485 when present; narrative median 1,573 against a cut of 180). Then last-discussed lines (+98) and thread anchor and last step (+70). Not modelled: night residue, question lines, innate knowledge, Wikipedia.
- **Recall node:** projected max 39,408 = 53% of the window; driver memory-fragment lines cut at 600.
- **Reflection, Executive, Critic, Voice, Consolidation:** barely move.
- **Background stations on :11441 (12,288) that quote N fragments cut to 140-300 chars each.** Reading, study and research fragments are about 2,019 chars each; all-episodic median 346. The origin per call is not logged, so low and high scenarios bracket it; measured sizes cluster at the old limit, so the high case is probably common for world-material stations.
| Station | Window | M p99 | P high (median / p99) | High p99 % of window |
|---|---|---|---|---|
| subconscious `_self_relate_check` | 12,288 | 2,756 | 10,182 / 17,600 | 143% |
| `shadow_distill` semantic clusters | 12,288 | 3,380 | 16,741 / 21,082 | 172% |
| `shadow_distill` episodic clusters | 12,288 | 3,380 | n/a | 127% |
| subconscious `_t2_synthesise` | 12,288 | 2,688 | 13,664 / 14,976 | 122% |
| follow_line `_gen_json` | 12,288 | 3,112 | 3,706 / 10,290 | 84% |
| dream `_gen_episode` | 24,576 | 5,058 | 15,587 / 17,090 | 70% |

## Not measured
61 of 114 registry stations had no own rows (about 18 sit inside the judge_panel / left_lane / lane2 buckets; the rest had no call in the 1.7-day window); the system prompt's inner parts; real hub context sizes for :11437/:11438/:11441/:11444/:11445 (code defaults assumed); which fragment origin each call quoted; raw `/api/chat` posts that bypass model_client; thread state (stored at 300 chars); left_lane `grade_gist_faithfulness` (up to 12 sources cut at 800), the self-revision judge (cut at 5,000 and 2,200), symbolic_reading passage (cut 2,500, n=3).

## Selection that 451dd687 did not touch (observation)
`core/left_lane.py:691-739` (`_NOTES_CHARS` 12,000, `_PROMPT_CHARS` 20,000), and `RETURN_MAX_CHARS` 1,200 at `core/follow_line.py:102` (now unenforced).
