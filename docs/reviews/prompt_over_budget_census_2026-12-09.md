# PROMPT OVER BUDGET census (J-5525, 2026-12-09)

Source: `data/nascence.log`, 154 warnings, 2026-11-24 to 12-09. Read-only. Nothing changed, nothing cut.

**How to read the cap.** The warning fires at `3 x window tokens` in characters (`core/model_client.py` `_cap_prompt`).
It is not the window itself, and it ignores the system prompt and the reply. Only the hot lane (:11433) has the
24576-token window, so that raise covers one of these twelve callers (`_think`). :11441 is 4096 tokens, the CPU hubs 8192.

| Caller (registry) | Lane / cap chars | Hits | Median / max chars | Last seen | Standing | Design question |
|---|---|---|---|---|---|---|
| `_gen_json`, Follow Line stops (P-0044) | :11441 / 12288 | 63 | 16.6k / 25.5k | 12-06 | Over the lane's window | Should WHY / CONSEQUENCES be more, smaller calls, or move to a bigger seat? |
| closure `compose_line` (P-0062), logged as `?` before the label fix | :11442 / 24576 | 30 | 25.7k / 27.6k | 12-09 | Marginal: about 6.5k tokens of 8192 at 4 chars each | Does the "I finished this" line need everything it is given? |
| `_self_relate_check` (P-0052) | :11441 / 12288 | 13 | 14.2k / 19.9k | 11-26 | Prompt now DORMANT | None. Leave it. |
| `grounded_learning.consolidate` (P-0066) | :11441 / 12288 | 11 | 24.0k / 27.3k | 12-09 | Over the lane's window, still firing | One note from a whole day's reading: one call per source, then one over the notes? |
| CuriosityNode via `NodeBase.run` (P-0011) | :11441 / 12288 | 10 | 15.7k / 21.1k | 12-01 | Over; F-5641 saw transport error then hot-lane fallback | Is :11441 the right seat for this node? |
| `_judge_defeater` (P-0037) | :11440 / 24576 | 9 | 62.0k / 111.5k | 12-08 | **Failing**: hub 500, stand dissolves unjudged (F-6546) | Already J-5628. |
| `compose_letter` (P-0083) | :11442 / 24576 | 8 | 103.8k | 12-09 | **Failing**: no letter composed (F-6547) | Already J-5736. |
| `DreamNode._gen_episode` (P-0061) | :11442 / 24576 | 5 | 25.9k / 34.0k | 11-26 | Not seen for 13 days | Watch only. |
| `_t5_compile` (P-0059) | :11441 / 12288 | 2 | 15.7k | 12-01 | Rare | Watch only. |
| `InnerMonologueNode._author` (P-0029) | :11441 / 12288 | 1 | 13.1k | 11-25 | Once | Watch only. |
| `shadow_distill` (P-0063) | :11441 / 12288 | 1 | 13.4k | 12-01 | Once | Watch only. |
| `InnerMonologueNode._think` | :11433 / 73728 | 1 | 85.0k | 12-08 | Once; may exceed the 24576 window | Which idle-thought part was 85k? Find before deciding anything. |

## Proposal, in order (none built)

1. **The two failing ones** (J-5628, J-5736) are the only rows with proven lost behaviour. Rule those first.
2. **The :11441 group** (`_gen_json`, `consolidate`, Curiosity) shares one cause: a 4096-token seat taking 4k-7k token
   prompts. Shadow-first test: run the same real prompts on a larger seat offline and compare answers, before moving a seat.
3. `compose_line`: no action unless the hub starts returning errors.
4. A small instrument fix worth its own job: warn from real token counts, not `3 x ctx` characters.

Token figures here are estimates from character counts, not measured by a tokenizer.
