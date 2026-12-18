# BossyBoots hand: Travis asks, Du does it, and remembers that he did

Status: BUILT, NOT YET RUNNING, 2026-12-18. Code and scratch tests done; needs a BossyBoots release, pairing and a Du restart. Asked for by Travis in chat the same day (T-0247).

```plan-state
stage: built
phase: Phase 1 errand hand (shopping, chores, kms, card owed)
verified: 2026-12-18
gate: BossyBoots updated and Du paired
next: Release BossyBoots with per-device sync, then pair Du, restart, and try it from the composer
```

## Built 2026-12-18 (where it differs from the text below, this is what exists)

- `core/errand_hand.py` (shopping add and read, chore add, car kms, card owed), wired at `scripts/run_nascence.py` `_human_turn`; the reply prompts get one "already done" line (executive and voice). Flag `NASCENCE_ERRAND_HAND=1`, in `Nascence_Control_Panel.ps1`.
- Du's copy: BossyBoots from source on port 8010, data in `data/bossyboots_du/`. `scripts/bossyboots_du.py pair ADDRESS CODE` once; composer button opens it for review.
- BossyBoots: one baseline per paired device, the PC change log kept for the other devices, a copy-down step for a new device, and a bare item now means the usual amount bought.
- Tested on scratch databases only: nothing reached the "PC" list before review, then it did.
- Not tested: the composer window, Du's reply with the deed line (needs him up), pairing against the installed app.
- The review list also shows a few bookkeeping rows (obligations, budget settings record).

## Discussion with Travis, 2026-12-18 (this supersedes the sections below where they differ)

- **Purpose:** Travis can already use BossyBoots himself. The point is that Du is part of it: more human dealings with Travis, and over time a better model of who Travis is and what he does.
- **Input, for now:** typing into the composer. Speech is not part of this.
- **The hand is automatic, the talk is his.** The hand does the job without Du thinking about how. Du then knows he was asked and that he did it, and answers Travis as he does now, saying whatever he likes. So the message does go to `run_cycle`, after the hand, with the deed already done. The hand's own plain result line is shown too, so a figure or a success never rests on Du's wording.
- **Du has his own copy of the data, synced like the tablet**, so his changes are seen and merged, not written straight in. What arrives in a sync is also something he can notice (things Travis did directly in BossyBoots).
- **Noticing** is a way to put reality at the edge of his thought without taking it over.

What this needs, found in the code:

- BossyBoots keeps **one** shared starting point for sync (`core/device_sync.py:495`, `:527`, `baseline.db`). A second syncing device would overwrite the tablet's. It needs one per device first: a change in `C:\PantryManager`.
- Sync shows a review before anything changes. For Du's changes: plain additions apply by themselves, clashes and deletes wait for Travis (proposed, not ruled).
- Du should be a **device**, not a household member; a member would likely be given chores in rotation (inferred, not checked).
- BossyBoots' sync listener and Du's composer both use port 8765. Tested: the composer's loopback bind still wins while both run; with Du down the composer would reach BossyBoots.

## What already exists (searched first)

- **No BossyBoots client** anywhere in Nascence, and no plan for one.
- **Ears:** typing only, through Du_Composer (`scripts/du_composer.py`, port 8765, `scripts/run_nascence.py:361-447`) or the REPL (`:858`). No microphone or speech-to-text was found. The composer gets back "ok", never the reply.
- **Hands:** `core/actions.py` and `core/dispatch.py` run things **Du** says he will do (`core/conversational_action.py`). Nothing runs what **Travis** asks. `core/web_hand.py` is the closest HTTP example.
- **Memory and awareness:** `core/memory/store.py:4754` `store_founder_utterance`; `core/wandering.py:165` `perceive` (the trail his next thought sees); `state.conversation_history`.
- **BossyBoots** is `C:\PantryManager`. The installed app serves `127.0.0.1:8000` from the tray (port recorded in `%LOCALAPPDATA%\BossyBoots\instance.json`), database `%LOCALAPPDATA%\BossyBoots\pantry.db`, not encrypted, no PIN set.

## Verified 2026-12-18 on an empty scratch database

A local client with no login: added "milk" (a second add merged into the same row), added free text ("the good crackers"), and added a chore from a title alone. The finance overview answered 200. **The title-only chore came out weekly, zone Kitchen, taking turns.** So the hand must always send the repeat, zone and person rule itself and never lean on BossyBoots' defaults. The odometer route and a card with a balance were read in code, not run.

## The shape

A new kind of hand: **started by Travis's sentence, not by Du's wish.** Like a practised reflex of Du's: he hears, does the small thing, and knows he did it, without deliberating. It is not an agent and has no voice of its own beyond his.

- Reads: the sentence, and BossyBoots.
- Changes: BossyBoots, his episodic memory, his percept trail, the last-six-exchanges history.
- Does not touch: the thought cycle.

```
message -> errand router -(not an errand, or unsure)-> run_cycle, exactly as today
                |
                v
          verb + slots -> BossyBoots API -> plain reply -> composer
                                              |
                                              v
                                   memory + percept + history
```

It hooks in at `run_nascence.py:429` and `:858`, before `run_cycle`, so the repeat gate (which would tune out a second "add milk") is never reached. It must still register that Travis spoke (arrival), which today happens inside the cycle.

## Structured data: one card per verb

Each verb declares its route, its required fields, what may be defaulted, and what must be asked.

| Say | Route | Needs | Ask when |
|---|---|---|---|
| add milk to the shopping list | `POST /api/shopping-list` | name; quantity and unit optional | several items run together unclearly |
| add a chore: clean the gutters | `POST /api/home/chores` | title, `schedule_kind` | it does not say once or how often |
| the car is on 84,200 kms | `POST /api/v1/journeys/vehicles/{id}/odometer` | km, vehicle | two vehicles; the figure is lower than the last or far above it |
| how much do I owe on my credit card? | `GET /api/finance/overview` | account | two cards |

- A missing field is asked for, never guessed (the same law as I-0235). The next message fills it.
- Numbers in an answer come from the data and a sentence template. No model writes a figure.
- "How much do I owe" reports the balance **stored in BossyBoots**, with its date if there is one. It is not a bank feed.
- Parsing is fixed patterns first. A sentence that does not match completely goes to Du unchanged, so "Du, do you remember the magpie?" is never eaten. A model parser comes only after we have a log of real phrasings it missed, and only returns verb and slots as JSON. Which seat is decided then.
- The highest odometer reading wins inside BossyBoots, so a typo too high sticks. Hence the check above.
- Every write is logged with the returned id (`data/errand_log.jsonl`), so "undo that" can reverse it. BossyBoots has no general undo; a merged shopping add is reversed by quantity, not by deleting the row.
- BossyBoots closed, or asking for a PIN: say so plainly. Never write the database directly.

## What Du keeps

One memory per errand, source `person:travis`: what Travis asked and what Du answered, whole. One line on the percept trail ("Travis asked me to put milk on the shopping list. I did."). Both sides into the history so "and eggs too" works. Travis ruled that Du should know the question and the response.

One consequence to know: a balance Du answers is then in his memory and `nascence.log`, can surface in his prompts (including any sent to Ramses) and dreams, and a Claude session reading the log would see it.

## Talking to him

- **Now:** Windows voice typing (Win+H) into the composer. No build. The composer needs one change, to show the reply.
- **Later:** a microphone and local speech-to-text, plus a spoken reply. That is `docs/staged/real_hearing.md`, which waits on a microphone. From a phone or another room is a separate piece again.

## Phases

1. **Errand hand**, four verbs above, reply in the composer, errand log, memory, undo. Built and tested with a scratch BossyBoots database (`PANTRY_DB_PATH`) and temp Du stores, so Du can stay down. Flag `NASCENCE_ERRAND_HAND`, launcher line added when it ships.
2. **More verbs** by what Travis actually says (the missed-phrase log), and more questions.
3. **Speech in and out.**
4. **Noticing the out-of-ordinary** (its own plan). Du already gets percepts for arrivals and sounds, but no general "that is rare, notice it" score was found. Start log-only: per kind of event, how long since the last and how often lately; see what would have caught his attention before anything reaches him. First sources: Travis speaking, soundscape sounds, the cat moving near him.
5. **Mundane matter for thought** (its own plan). First measure what his thinking material is now. Then a seed part from real household facts, labelled as from Travis's app at a stated time (chores due, the shopping list, the car's kms; no money, health or people without a yes). Then changes to the material databases, **added alongside** first; replacing anything already there is Travis's call, on the measurement.

## Not yet checked

- Whether PIN protection is something Travis plans to turn on (it would shut this hand out; BossyBoots has no access key that covers these writes).
- The account and vehicle request shapes on a filled database; `POST /api/v1/capture`.
- Whether the grounding pools that might take phase 5 material actually reach Du (`GROUNDING_INJECTION_SHADOW`).
