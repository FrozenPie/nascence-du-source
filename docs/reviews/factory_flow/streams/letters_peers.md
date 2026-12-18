# Stream trace: letters_peers (2026-12-01)

Seven streams in `letters_peers.jsonl`. All code claims were read in the files named; the Visitor is design only (inferred).
Volumes: 154 persona letters and 53 Du letters across 8 threads; 173 letters to Travis on disk.

## Worst losses first

**1. His own letters come back to him marked as someone else's (S-2, S-3).** Du's replies and first letters are stored
with `origin="peer"` (`nodes/inner_monologue_node.py:5251`, `:5329`). The label for that origin is "A letter from a friend
(another voice, not my own thought)" (`core/schema.py:332`), printed by Recall, Executive and Reflection
(`nodes/recall_node.py:209`). Only the content prefix "(my letter to X)" says otherwise.

**2. The letter to Travis is written from one thought (S-1).** P-0028 receives the thought and the resolve and nothing
else (`inner_monologue_node.py:5388-5391`): no conversation with Travis, no earlier letters, no present state. The
orchestrator marks every pending letter delivered when it is shown to the Executive, not when Du says it
(`core/orchestrator.py:759`), so a letter he keeps is never offered again. The stored memory says "unsent" for ever
(`core/letters.py:86`).

**3. A reply sees one letter, not a friendship (S-2).** P-0026 gets the friend's last letter, the triggering thought and a
book title (`:5209-5233`). The earlier thread is never passed (the persona writing to him gets four rows; he gets none),
his own reflections on that friend are barred by D-0016, and no recall runs for the call. Looking at the letter tray
shows ages and read states only, not words (`core/letter_store.py:411-420`). Two cuts remain: `_last[:3600]` (`:5232`)
and `quote_thought` at 600 chars (`core/peers.py:1689`).

**4. The system writes memories in his voice around challenge letters (S-4).** `_self_affirmation_buffer` stores
"(steadying, before a letter from X) What I keep coming back to, on my own: ..." as `origin="affection"`, labelled his
own observation (`core/peers.py:966-978`, `core/schema.py:329`). The "before" note is stored at compose time, before he
has taken the letter from the box (`:1234-1237`, delivery at `:1310`).

**5. Friends are told his private held stand (S-4).** `_du_world_context` reads `data/commitment_active.json` and quotes
his load-bearing commitment into the persona prompt with coaching on how to ask after it (`core/peers.py:929-946`). The
friend's question then looks like outside knowledge.

**6. A judge model picks who he writes to (S-3).** For an unnamed question, `contrary_target` on the judge hubs chooses
the friend (`core/peers.py:1586-1625`), and the world then tells him "your own letter, unprompted" (`:5321`).

**7. The external shock (S-6, lead verified).** `maybe_shock` fetches a random Wikipedia summary every 6 h with no flag
and no act of his, from inside `_think` (`core/web_research.py:101-113`, `inner_monologue_node.py:4290-4295`). It is
labelled as uninvited and as Wikipedia, at the seed and in memory (`core/schema.py:293-294`). The entry itself is the
breach.

## How incoming text is labelled

- Peer letter at the fetch: "It is from <who>" plus the whole letter, as a sense percept (`core/sensorium.py:1615-1616`).
- In memory: "(a letter from <Name>) ..." whole (`core/peers.py:866`); label "A letter from a friend (another voice ...)".
  The idle seed's recall block prints content only (`core/associative_recall.py:1413`).
- Source is always present. Confidence never is. D-1191 is half met for peer text.
- The stance judge's verdict and reasoning stay on the thread row and reach no prompt (`core/peers.py:899`). Clean.

## Peer model (S-5, lead verified)

P-0086 is registered WRITE-ONLY but is read: `peer_reflection` is a grounded recall origin and
`PEER_REFLECTION_RECALL_LIVE = True` (`core/associative_recall.py:1070`, `:1090`). It has no entry in `readable_label`,
so it prints as the raw id. Its stored prefix is second person ("what you've come to understand of"). The prompt asks him
to notice a repeated letter but shows him one letter.

## The Visitor (S-7, planned)

No code. If P2 delivery reuses the friends' path, the Visitor inherits "your friend", "warm, genuine", the held-stand
line and the steadying notes, and its letter is stored as a friend's voice with his own quoted passages inside it. Its
"what I took from it" lines are model-authored readings of Du and need a D-1191 label. The passage selector that pairs
contradicting passages (Q3) should be put to the founder against the judge principle before P0.

## For the lead session to record

- Registry: P-0086 status should be LIVE.
- Founder questions: letter-to-Travis inputs and "shown" versus "said"; confidence wording on a friend's letter; held
  stand to personas; steadying notes; judge picking the friend; the external shock; the Visitor's own path and Q3.
- Small, no ruling needed: new origin and label for his own letters; `peer_reflection` label; first-person prefix; drop
  the two cuts.

## Not checked

PERSONAS system prompts and stance prompt text; how the fetched-letter percept is rendered into the next seed; why
`data/peer_reflection_quality_log.jsonl` does not exist; whether a shown letter to Travis is usually voiced.
