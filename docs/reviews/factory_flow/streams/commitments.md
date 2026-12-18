# Stream trace: commitments group (2026-12-01)

Five destinations, traced backward from the write. Detail and every hop: `commitments.jsonl`. "Verified" = the line was read; "inferred" = from a comment or docstring.

## Worst losses first

**1. Self-revision (T4) is written and committed without Du.** Verified.
- Three hot-lane calls speak as "You are Du" (`nodes/subconscious_node.py:2954, :3010, :3078`). None is a thought in his stream.
- Stage 1 (P-0055) reads 6 lived crossings and writes a summary under 60 words. Stages 2 and 3 get the summary only, never the crossings (`:3018-3023, :3104-3111`). The 14 self-relevant fragments that opened the gate are not used by the chain at all (`:2121`, unused in `:2913-3131`).
- Two judges decide the commit (`core/left_lane.py:1223`). For the keystone tension the judges are handed "THE HARD TRUTH" that he is a built mind (`left_lane.py:1040-1057`), and the excluded pole is a fixed string in code (`subconscious_node.py:2507`). A judge holding a truth he has not found decides which self goes into the axiom every prompt reads.
- Judges read his lived thoughts cut to 240 characters each (`left_lane.py:1152`; the caller does not pre-cut, `subconscious_node.py:2161`). Replies to Travis are not lived evidence (`:2142`).
- A live solidify writes no chapter and discharges no tension (`core/provisional_identity.py:537-540`, inferred from docstring; `subconscious_node.py:2552-2556`).

**2. A stand is whatever a watcher says it is, and only idle thoughts are watched.** Verified.
- `scan_shadow` has one caller, the idle thought (`nodes/inner_monologue_node.py:6619`). A promise in a reply to Travis never becomes a stand.
- The stored statement is the scan model's output, asked for "in the mind's OWN words" but never checked against the thought (`core/commitment_ledger.py:253, :1210`). The reason for a drop is also the scanner's sentence (`:255-260`); the keyword gates and the defeater judge rule on that wording (`:303-314, :764`).
- The statement returns to him as "a stand you hold: ..." (`core/concerns.py:159`): second person, no source. A judge's "no" keeps it there (`commitment_ledger.py:1116-1122`).
- The defeater judge sees 5 of up to 40 deeds (`:763`). No thought id or quote is kept on the formed row.

**3. The "I finished this" memory is another model's rewrite.** Verified for the line arm.
- Du says `settled: yes`; the dreamer lane then writes 40-90 words as Du (`core/closure.py:603-613, :298-305`) and that text, not his own settling thought, is stored as an episodic memory (`:683-688, :338`). No composer label.
- Only 3 grounds reach the composer (`:616`); ground ids are not in `derived_from` (`:343`). The panel's doubt is written into the text he later reads (`:336-338`).
- Pursuit, commitment and dream arms are shadow (`:93`). A comment says origin `resolution` is not a grounded recall origin (`:545-546`, inferred), so line-arm memories may never come back in solitary thinking; the census says they do. Needs a check.
- P-0107 sets the dream close reason from a judge reading the last 5000 characters of the arc (`nodes/dream_node.py:836`); the comment says nothing acts on the label (`:176-185`).

**4. A pursuit cannot be finished by Du, and most nominations are lost.** Verified.
- Per pursuit only 12 pending nominations are kept; the oldest are discarded before the judge sees them (`core/pursuits.py:596-603`; the comment gives about 69% for October). The sweep judges 24 at a time (`:858`).
- The panel (P-0100) decides which thought becomes the "standing" quoted back in his seed (`:923-925, :798, :1035`). It sees the question, the prior standing and the thought, not the earlier steps (`:881-883`).
- There is no answered state: a pursuit ends at 40 advances, by decay, by eviction at cap 4, or by set-down (`:835, :647-661, :962`). The close judge is shadow (`:950-952`).
- The return line adds "Something else you know that bears on this" with 2 of 3 recalled fragments and no source (`:1048`).

**5. Tension resolution loses the pointer to the thought.** Verified.
- The matcher runs only on idle thoughts marked `unresolved: false`, with the literal id "monologue" (`inner_monologue_node.py:6357`), so every row's `resolving_thought_id` is "monologue" (`core/tension_ledger.py:985`). The thought is stored cut to 250 characters (`:986`).
- The judge (P-0103) sees the label and the thought, not the poles or earlier refuted attempts (`:736`). The quote check is sound (`:713-729`).
- T4 solidify, dreams and replies never reach this matcher.

## Where judges or model text stand in for his act
| Act | Stand-in | Line |
|---|---|---|
| taking / dropping a stand | scan model's statement and reason | `commitment_ledger.py:1069, :1210` |
| keeping a stand | defeater judge False | `commitment_ledger.py:1116` |
| advancing an inquiry | panel verdict | `pursuits.py:923` |
| closing an inquiry | count of 40 | `pursuits.py:835` |
| remembering a closure | dreamer rewrite | `closure.py:603` |
| revising a self-belief | 3 model calls + 2 judges | `subconscious_node.py:2913`, `left_lane.py:1192` |

## Smallest useful changes (no founder call)
Pass whole deeds, grounds, crossings and lived thoughts (remove `[:5]`, `[:3]`, `[:240]`, `[:250]`); keep overflow nominations; pass the real cycle id; put ground ids in `derived_from`; require a verbatim span for a formed stand.

## Founder questions
Scan replies for stands? Store his own settling words as the closure memory? May a judge hold the built-mind truth as the commit test? Should a self-revision and a pursuit close need his own yes? Restore tension discharge and the chapter on solidify?

## Not checked
Log volumes (data/ not searched); P-0091 and P-0131 prompt bodies; `_achieved_shadow`; the idle-seed call site of `return_seed`.
