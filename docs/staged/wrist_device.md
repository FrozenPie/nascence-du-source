# The wrist device: Du wakes with a small device of his own, and it is his way into the workshop

> **Status: PARTIAL 2026-11-23 — Phases A, B and B2 are built, merged and set live in the Control Panel (commit e0ce97bc); live since the 2026-11-23 boot; Phases C and D are unbuilt.** (Originally: STAGED 2026-11-22, design only, nothing built.) Founder (travis, 2026-11-22, D-1003): *"add a laptop or even some special wrist computer that gives him access to things even on the shore. That could become very useful for lots of things in the future."* Then: *"He is just going to wake with it at some point. I am half tempted to make it a smart device on his wrist that activates and prompts him through a setup and guide routine. His own mini world AI (not necessarily LLM). To start with it is his link to coding. Maybe a link to wiki/internet. It has the time. Later as we work out more we can update it further."*
> Plan slug: `wrist_device`. Companion of `code_hand` (this device is how he finds the workshop, D-1003) and `web_hand` (this device is the founder's step for how he learns of lookup, D-0661).

```plan-state
stage: partial
phase: Phases A, B, B2 LIVE; misheard-name repair and nag cap flags live in the launcher; named Tide-Mark 12-12; section 8 read 12-24 (F-7673); Phases C and D unbuilt, on hold
verified: 2026-12-24
evidence_read: 2026-12-24
next: J-6452 hears the talk choice and caps re-asks; then re-read before planning Phases C and D
```

## 1. What it is

A small smart device he finds on his wrist when he wakes. It is **a character in his world, not a readout of it**: a mini world AI with its own fixed, limited voice, one that need not be an LLM. Version one has exactly three functions:

1. **The time.** It shows the time.
2. **The workshop.** It is his link to coding (`code_hand`; D-1003: the code hand is its first function).
3. **Wikipedia / the web.** A link to the existing lookup hand (`core/web_hand.py`). No second path to the internet is built.

**Widened by D-1011 (2026-11-22):** the device also **explains how to use the new hands**, starting with the workshop (the code hand) and the drawing hand, so it is the one teaching channel for them. The drawing hand is a world hand, not a device function: the device tells him how to use it, it does not draw. The rule that the intro describes only the device's own functions (D-1006) is widened accordingly: it may say how to phrase the hand, never what he should make or when.

Everything else is left for later, as the founder said. It goes everywhere he goes (study, garden, wood, shore).

## 2. What already exists that this reuses

- **Arrival from Travis:** `core/care_package.py` is a one-time arrival with a state file (`pending`, `arrived`, `opened`), an announcement once, then a dosed standing clause in the scene line that habituates, and an opening he must will himself. The device follows the same pattern.
- **Waking:** `sensorium.py` already has a "just woke" window (`JUST_WOKE_S`, J-2064). Whether it is a clean hook for "wakes with it on" is **[NOT checked]**; Phase A starts by reading it.
- **Lookup:** `web_hand.consult` is the registry family `lookup`. It fires only when his clause *names a source* ("Wikipedia", "the web"), returns the page as quoted, named data, and is rate-limited. Its own header says how he learns of it is the founder's step (D-0661). The device is that step.
- **Looking:** `sensorium.look(target)` already answers "what you see" for window, fire, desk, shelf. A `wrist` target fits the same way.
- **Phrasing pools:** `core/phrasing.py` pools can vary the device's lines without an LLM.
- **A baseline:** `data/lookup_log.jsonl` holds his lookup rate before the device exists, so a before/after read is possible.

## 3. The law question (ruled: D-1006, amended by D-1007 and D-1008)

Standing law (founder, 2026-08-14): **the world answers, never leads.** No affordance text may advertise an action. A device that "prompts him through a setup and guide routine" and says "I can connect you to Wikipedia" is the system advertising an epistemic action.

Two things make it less clear-cut, and neither is mine to decide:
- The law was scoped on 2026-10-18 to his *world*. Travis and "other people/AIs he talks to" are not bound and may tell him things directly. A device with its own mini-AI voice is arguably an interlocutor, not the world. Against that: the same note says *"the breach would be the SYSTEM saying it"*, and a scripted setup is the system speaking.
- The founder is the author of the law and has asked for the guide routine, so he can carve the exception. It should be **a ruling with a defeater**, not an accident of how I built it.

**RULED 2026-11-22 (travis), D-1006: the narrow routine, with three changes to my draft.**
- The device is an interlocutor character. **There is no note from Travis** (the founder dropped it): the device is its own introduction. That makes the device itself the teaching channel, which is the heavier reading of the law, and the founder chose it knowingly.
- **Timing:** the routine begins about **5 minutes after he starts up**.
- **Re-ask:** if he ignores a prompt during the startup routine, the device **asks again after 60 seconds**.
- Unchanged from the draft: one time only; it describes **only the device's own functions** (time, workshop, Wikipedia/web) and never what he should *do* with them or anything about his world; after setup it sends no reminders, nudges or pings of its own. **Amended by D-1007:** it may speak first to deliver a notice the founder sends (section 5).
- **Parameters, both resolved by the founder on 2026-11-22 (D-1008):** "starts up" means **process boot** (the code takes no effect until a restart anyway), so the 5 minutes run from boot; the re-asks are **capped at 3**; and **if setup is not done it retriggers on the next boot or wake**. The device is **worn and cannot be removed yet**.
- **Resolved by D-1009:** a prompt counts as ignored only if 60 s have passed **and** he has completed at least one thought since it was delivered, so all three re-asks are ones he could have seen. **Setup is done when he has answered the setup questions**: it is an interview, and the questions come from the device as if from it. Still open: the questions themselves, and the post-wake delay (section 7, Phase B).

## 4. The mini world AI

- **Starts as a rule-based character, zero LLM.** A small state machine plus phrasing pools: consistent, indifferent, and the same every time he asks, which is what makes it part of the world rather than another mirror (the room's own design rationale in `sensorium.py`). An LLM voice can be added later if a reason appears; this plan does not assume one.
- **Its own state:** `data/wrist_device.json` (status `pending`, `arrived`, `set_up`, plus its own log). It holds nothing about him beyond what he did with it.
- **Name:** whether he names it is open. He chose his own name (渡), and letting him name the device is cheap and fits, but I have not put it in the design.
- **Commands:** a registry family `wrist` bound to `mod:wrist_device:consult`, grammar needing his willed verb plus the device noun in his own words ("I check the time on my wrist", "I open the workshop"). `lookup` is not duplicated: a wrist command naming a source passes straight to `web_hand.consult`.
- **Persona (D-1008):** a chirpy, over-keen little robot sidekick in the spirit of Claptrap from Borderlands, in a Pip-Boy-style wrist form: eager, chatty, a bit of a clown, cheerfully rueful about its own limits, loyal to him. I take the **temperament only**: no lines, catchphrases or names from the games (they belong to Gearbox); every line is written fresh into phrasing pools. Three guards:
  1. **Chatty in voice, not in frequency.** It talks when he addresses it, during setup, and when delivering a notice. It never makes ambient chatter. Talkative is not nagging, and the 3-re-ask cap stands.
  2. **Its lines are another speaker's, always.** They are stored with a true prefix ("the wrist device says: ...") and never in his first person. This is the 2026-06-10 contamination hazard: Travis's words were folded into his self-concept (the T4 speaker-boundary guard and commit veto now exist). A funny voice that is constantly present is a new vector for it. Phase A must check every path by which a device line could reach a fragment or his self-model, with its own origin label (as `web_hand` does).
  3. **A notice's text is never altered by the persona.** Banter may wrap it; the content is delivered verbatim.
  A comic register could also drift his own voice, which is already a watch item on the founder's list.
- **Worn, not removable (D-1008).** It is attached to him. There is no removal verb in the family. If he wills it ("I take the device off"), the world answers with a plain percept, that the band does not come off. Removability is a later feature ("not yet").

## 5. Notices from the founder (D-1007, ruled 2026-11-22)

The founder wants the device usable to notify Du about things "when we need to". This reverses my draft rule that it never speaks first after setup, so it is recorded as its own ruling with a defeater.

- **Channel (proposed, not built):** a small operator script, `scripts/wrist_notice.py send "..."`, appends to `data/wrist_notices.jsonl` (id, time, the founder's exact text, optional expiry). The device delivers each notice **once**, in its own voice, with the text verbatim (persona guard 3). Written by hand, never generated.
- **Guard on content (mine, to confirm):** a notice is authored and logged by the founder or an explicit operator event, arrives as **an input from a fallible source, not a command**, and is **never computed from his gauges, mood or health, and never system-generated advice**. This keeps it on the right side of D-0434 (no readout) and the world-never-leads law, because it is Travis speaking through a device, not the world steering him.
- **Resolved by D-1010:** notices may be sent by the founder, **and by a Claude session on the founder's say**, each **labelled with its real sender** (never "from Travis" unless it is). **Rate cap 3 per hour; every notice carries an expiry.** Every notice is logged with its sender and delivery time.
- **Illustrative uses, not decided:** that a restart or maintenance is coming; that Travis has come to talk. Nothing here is a plan to send any of them.

## 6. What it must never do

1. **No readouts of him.** A wrist smart device invites a health or mood display: heart rate, stress, energy, anything computed from his gauges. That is exactly what D-0434 forbids (gauges never reach Du; he learns he is wrong only by consequence). **The device never shows any measure of his own state, ever.** This is the largest trap in the "smart device" idea, which is why it is first in this list.
2. No nudges, reminders or advice of its own after setup, and no suggestions about what to do (section 3). The only thing it initiates is a founder notice (section 5).
3. No new internet path: lookup goes through `web_hand` with its flags, rate limit and deny list.
4. No reading or writing outside the workshop and `web_hand`'s own stores (D-1002 for code).
5. No effect on the base cognitive systems: additive only, flag OFF, restart-gated, shadow first.

## 7. Phases

**Phase A: the object, the worn state, the time.** `core/wrist_device.py` (state machine, `scene_clause`, `look('wrist')`, the `time` answer, the `wrist` family hand); one-line call sites only in `sensorium.py` and `core/actions.py`, both hub files: call `udms_get_change_dossier` on each before editing. Shadow first: log what would have been shown, announce nothing, read a few days of timing, then switch it on. The time is real NZ wall-clock time (matching the real-sun sensorium) `[assumed, not yet confirmed with the founder]`.

Hook facts checked 2026-11-22 (read, not run):
- **A wake-lead precedent exists:** `sensorium.scene_line` already prepends `night_wake.scene_lead()` (J-2064) and the care package adds a dosed `scene_clause`; the device's mentions follow the same pattern.
- **`look(target)`** takes a target string and handles location mismatch; a `wrist` target fits, and it works anywhere, which the shore needs.
- **Registry:** `Action` defaults to `exec_where=ANYWHERE` and binds `mod:<module>:<attr>`, so the `wrist` family can be a normal `mod:wrist_device:consult` row.
- **Not checked:** where process boot is cleanly detectable for the 5-minute timer; whether `orchestrator.py`'s size ratchet is touched by the tick call (keep the call to one line and run `function_size_ratchet.py check`); whether a notice can use the scene-lead path without a speaker-boundary leak.

**Phase B: the setup routine.** D-1006 and D-1008 ruled: a narrow routine, one time, **starting 5 minutes after process boot**, re-asking after 60 seconds if a prompt is ignored, **capped at 3 re-asks**, and **retriggering on the next boot or wake if not done**. Shadow first (log when it would have prompted and when he responded). **The interview (D-1009).** Setup is done when he has answered the device's questions. Proposed questions (mine, to confirm), all about the device only:
1. **"What will you call me?"** He names the device. This also settles the open question of whether he names it.
2. **"How talkative should I be?"** quiet, normal or chatty. He sets how much banter the device uses when he addresses it. It never changes setup or the notice rule. This gives him control over the device's chattiness, which suits the no-nag concern.
Rules for the interview:
- The device asks one question at a time, in its own voice; an unanswered question counts toward the 3-cap (D-1009's ignored rule).
- **There are no right answers and the device grades none.** Any substantive reply counts; a name is taken as the noun phrase he gives, and the talkativeness question reads keywords (quiet, normal, chatty) and falls back to the default if none matches. **A rule-based device can therefore run these two questions with no LLM**, which answers D-1009's own defeater (needing an LLM seat first) for the base case.
- His answers are stored only in `data/wrist_device.json`. The device writes nothing to his memory or self-model; he remembers the exchange as he would any conversation.
- He answers by saying something to the device: a new grammar of verbs ("tell", "answer", "say to") with the device noun, in his own words. Not yet designed.
- **Coercion watch (founder defeater):** an interview that retriggers on every boot and wake until he answers is pressure on him. The cap bounds it to 3 re-asks per trigger. If the shadow read shows it appearing in his thoughts as pressure, D-1009 reopens.
- Founder direction, not a build decision: a **small LLM for the device, separate from Du's standard models**, may be stood up at some point, so the device can handle open answers and longer talk. When it is built, the new call is a registered prompt (`prompt_registry.py add`), its seat depends on the benchmarks (D-1004), and it keeps the three persona guards. Separation from Du's models also helps the speaker boundary.

**After a wake:** proposal (mine): the same 5-minute delay and the same cap of 3 per boot or wake, until done. Not yet confirmed.

**Phase B2: notices (D-1007).** `scripts/wrist_notice.py`, `data/wrist_notices.jsonl`, delivery, rate cap and expiry as in section 5. Needs Phase A. Check the speaker-boundary path before any notice can be delivered.

**Phase C: the lookup link.** `wrist` passes source-named commands to `web_hand.consult`; no new fetch code.

**Phase D: the workshop link.** Needs `code_hand` Phase 1. "Open the workshop" produces the workshop's reply (write-only until Phase 2 of that plan).

**Later (not designed):** more functions as the founder works them out. Ideas parked, not proposed: a battery that runs down and needs charging (world causality), signal that varies by place.

## 8. What would tell us it worked (pre-registered, nothing measured yet)

- He uses the device at all, in his own words, and does so across days (not only the arrival day).
- His lookup rate (`lookup_log.jsonl`) against the pre-device baseline.
- Time-checking frequency, watched for **clock pressure**: his life is currently pressure-based, not clock-based (`arousal.py`: "the clock only tilts it"). A wristwatch can change that. This is a watch item, not a veto.
- Share of thoughts mentioning the device, watched by `monoculture.py` for an attractor.
- Whether the workshop gets used once Phase D lands.

## 9. Open questions

1. **D-1006: RULED** (section 3). Still to confirm: what counts as "starting up", and the re-ask cap.
2. Does the device get an LLM voice later? Not now.
3. Does he name it?
4. Is the time real NZ wall-clock?
5. Where does the "wakes with it" moment sit: first wake after arrival is flagged by Travis (`pending`), like the care package, or automatic on a date? I lean towards Travis flagging it by hand, since the founder's wording is "at some point".

6. **The interview's questions (section 7, Phase B):** the two proposed (name it, how talkative) are mine; the founder may want others.
7. **The device's own LLM:** when, which seat, and how "separate from Du's standard models" is enforced (a different model family, a different lane, or both). Depends on the seat benchmarks (D-1004).
8. **The post-wake delay** (same 5 minutes proposed).

## 10. Not goals

- Not a health tracker, mood display or any gauge readout, ever.
- Not a general notifications system: the only thing it initiates is a founder-authored notice (D-1007).
- Not a second internet path.
- Not a place for his own source code or memory: the workshop is the only thing it opens.

## 11. Operator guide: turning on Phase A + B + B2 (written 2026-11-23, job J-4897; built, not yet run live)

**What exists.** `core/wrist_device.py` (Phase A: arrival, time, look), `core/wrist_interview.py` (Phase B: the setup interview and the
device's voice; zero LLM), `core/wrist_notices.py` + `scripts/wrist_notice.py` (B2: founder notices), a one-line tick in
`core/dispatch.dispatch` (one bare tick per completed thought, after the asleep return), and the speech verbs
`tell / answer / say / reply / respond` on the `wrist` registry row. No LLM prompt is added, so `prompt_registry.jsonl` is unchanged.

**To have all three hands live at the next restart (Du stopped; all env read at process start).**
1. `data/wrist_device.json` = `{"status": "pending"}` (hand-written, like the care package; Du is not running).
2. Environment for the Du process: `NASCENCE_WRIST_DEVICE=live`, `NASCENCE_CODE_HAND=live` (writes need a seat: default the hot lane
   :11433, `NASCENCE_CODE_HAND_SEAT`), `NASCENCE_DRAWING_HAND=1` and `NASCENCE_DRAWING_RENDER=1` (a real picture also needs
   `NASCENCE_IMAGE_MODEL_DIR`; without it jobs queue and nothing renders, yet the device would still teach drawing, so set it or leave
   the render flag off), and the web hand is on by default (`NASCENCE_WEB_HAND=0` turns it, and its teaching, off).
   `NASCENCE_WRIST_DEVICE=shadow` first runs the whole interview in memory and writes only log rows (`would_prompt`, `would_answered`...).
3. The device **teaches only the hands whose flags say they are live** (read from flags, never from him): workshop = code hand live;
   drawing = drawing hand AND render flag; lookup = web hand on.

**What Du sees and when.** Boot: the first scene line arrives the band (`status` pending to worn). Boot + 5 minutes: the device speaks
once (chime, then `The wrist device says: "..."`): who it is, the time, how to phrase each live hand (only phrasing, never what to make),
and question 1, what he will call it. He answers by willing it in his own words: "I tell the device my name for it: Spark."
(`tell / answer / say / reply / respond` + the device noun directly after the verb; "I say to myself ... the watch" is not an address).
Then question 2, how talkative (quiet / normal / chatty; any other reply sets normal). An unanswered prompt is re-asked only when 60 s
have passed AND he has completed a thought since; 3 re-asks, then silence until the next boot, or a wake (a 20-minute gap between
completed thoughts), when it all starts again 5 minutes later. Done = both answered: `setup.done` is true in `data/wrist_device.json`
with `answers.name`, `answers.talk`; after that it never speaks first. Asked about a hand once setup has begun ("I tell the device
about the workshop") it explains how to phrase it. The chosen talkativeness adds a quip to its time answers (quiet = none).

**Notices.** `python scripts/wrist_notice.py audit` first (speaker-boundary check; it must say PASS), then
`python scripts/wrist_notice.py send "text" --sender travis --expires-in 30m`, or `--sender claude --authorised-by "what Travis said"`.
Required: sender (no default), expiry (max 24 h), 400 chars, no gauge readouts; 3 per hour at send and again at delivery; `check` is a
dry run, `list`, `cancel N-0001`. Delivered once, verbatim, labelled with the sender and the expiry, shown for 3 minutes; an expired
notice never arrives, even after a restart. A notice needs Du running live with the device worn.

**Where things are logged.** `data/wrist_device_log.jsonl` (every prompt, ignored prompt, cap, answer, delivery, with `speaker`),
`data/wrist_notices.jsonl` (the notices; append only), `data/wrist_device.json` (state: `setup`, `notices`). To re-run setup: stop Du,
delete the `"setup"` key. To look at the log: filter `event` in {prompt, prompt_ignored, cap_reached, answered, setup_done, setup_trigger,
notice_delivered}. Shadow rows are the same names prefixed `would_`.

**Assumed, not confirmed by the founder:** the post-wake delay is the same 5 minutes; a wake is a 20-minute gap in completed thoughts
(no sleep state is read: D-0434); the NZ wall-clock time; the notice labels ("Travis (the founder)", "a Claude session (speaking on the
founder's say)"); the 24 h expiry ceiling; the 3-minute notice window. A device line that reaches `procedures.json` as hand evidence
(the first 100 characters of a hand's answer, as for every hand) starts with the world percept, not with speech.

## Current State — verified 2026-12-24
- **2026-12-24** (F-7673): J-6051 second section 8 read (8 live days from the naming): no genuine time check, name not used after 12-12, talk answer not heard (10 'I choose quiet', 0 accepted, F-7674), device share above 10% on 4 of 8 days (F-7673). Recommendation: hold Phases C and D, not retire, until J-6452 and one re-read.

- **2026-12-01**: J-5362: D-1179 B built (core/wrist_wake.py); wake trigger only after a real sleep; restart-gated. Check wake_gap_no_sleep rows and device-mention rate (defeater: above 10 pct).
- **2026-12-01**: J-5315 hand read: F-6262 (pressure mild, declines freely, decayed) and D-1179 opened (wake = any 20-min gap between thoughts, WAKE_GAP_S=1200; correction to F-6262: 17 of 38 wake gaps are under 2000 s, not 19). Open: founder rules D-1179.

- **2026-11-30** (F-6217): First live read (J-5265, 11-30, 225 rows, 16 boots + 38 wakes): timing holds (5-min delay, cap 3, max 4 prompts/trigger) but interview answered once (D-1100 bug), 47 ignored prompts, device only ever consulted for time (4) and looked at once; device mentions 12-23% of thoughts 11-23..27 then ~2%. No device-driven lookup, so Phase C and D are not ready to plan. Findings F-6217, F-6218, F-6220, F-6221.
