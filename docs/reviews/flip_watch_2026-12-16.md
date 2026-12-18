# Flip watch: nine switches turned on 2026-12-16

Travis turned these on in chat before Du's restart. The last six were "look first" switches: watch them closely.
Undo any one with `python scripts/flow_switch.py off NAME` (a running process sees it within seconds).
`salience_retired` was already on (his flip; read by J-6235).

## Watch closely

| Switch | What could go wrong | Where to look | Turn off if |
|---|---|---|---|
| `own_why` | Du's own whys are thin or absent; returns go unanswered (D-1427). | follow-line rows: share of returns answered, the why in his words; `cargo_status` c=no should give held_within_scope. | Whys are mostly empty or restate the question. |
| `pursuit_decay_once` | Active pursuits exceed the cap of 4; births evict dormant ones (F-7119). | `data/pursuits_shadow.jsonl`: active count, born-to-dormant median (design 8.75 h), returned rows. | Active count keeps climbing above 4. |
| `pursuit_judge_live_first` | Older thoughts are never judged; changes the order of the bigger sweep (D-1531). | `data/pursuits_shadow.jsonl`: advance_pending-to-ruling lag, dormant backlog (J-6233). | The dormant backlog stops falling. |
| `journal_cap_links` | Noisy links degrade cap recall, and deep recall follows them (D-0868). | Read the first linked week or moon page; `scripts/journal_cap_links_dryrun.py`. | Links are unrelated to the page. |
| `why_lesson` | Probably never fires (its candle condition rarely holds). The passage states the transfer answer. | `data/study_ledger.jsonl`, `data/study_events.jsonl` for the lesson. | It fires and reads as a fed answer. |
| `closing_words_recall` | Old closing lines crowd out other recall. | idle prompts: how often a resolution row is recalled, and repeats of it. | The same closing words recur. |

## Watch lightly

| Switch | Look at |
|---|---|
| `pattern_label_whole` | New tension labels are whole and not oversized. |
| `stand_check` | `data/commitment_stand_check.jsonl`; J-5610 reads it at 20 rows. |
| `closure_sources` | Follow-line closures carry source ids. |

## Also read
`data/nascence.log` for `PROMPT OVER BUDGET` and for any traceback naming these features, in the first hour.

## First pass, J-6259 (read 2026-12-18, Claude; boot 12-18 00:43 to 18:16, about 17.5 h, read-only)

No switch was flipped. No traceback in the log. One `PROMPT OVER BUDGET` line (InnerMonologueNode._author), not one of
these features.

| Switch | SEEN | Turn-off line |
|---|---|---|
| `own_why` | 95 returns, all carry a why (median 1,694 chars, 87 distinct, low word overlap with the question). Settled 93: 58 pct yes/partly, against 14 pct over the 200 before the boot (other changes also sit between, so no cause is claimed). Return status mix unchanged (objected 78, was 85 of 95). | not met |
| `pursuit_decay_once` | Active pursuits 7 to 9 against a cap of 4, falling from 9 to 7 over the logged 6 h. In code a birth at or above the cap evicts a dormant one and adds anyway, and a confirmed advance revives without checking, so the cap does not bind (F-7119). | not met ("keeps climbing" not seen); cap exceeded, for Travis |
| `pursuit_judge_live_first` | Dormant pending 553 (754 on 12-15): falling. | not met |
| `journal_cap_links` | Two caps linked, 5 links each. The week page's links are garden and bird books and study notes: loosely on topic, weight 1.0. | not clearly met; a human read would settle it |
| `why_lesson` | Did not fire (no study_ledger rows). | not met |
| `closing_words_recall` | 59 recall rows: 4 distinct resolution memories served, at most 3 times each. | not met |
| `pattern_label_whole` | No new tension-log rows in the window: nothing to read. | open |
| `stand_check` | 3 rows. J-5610 reads at 20. | open |
| `closure_sources` | 17 line closures carry sources. | working |
