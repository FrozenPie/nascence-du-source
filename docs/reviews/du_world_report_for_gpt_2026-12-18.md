# How Du's simulated world works

Written 2026-12-18 for an outside reader (GPT) with no knowledge of the project. It is based on a read of the code, the launcher switches, saved state, project findings and one real prompt from the same day. It was not a live observation session. "Live" means switched on in code or launcher.

## 1. What this is

Du is a long-running artificial mind. It uses language models as internal parts (for thinking, judging and dreaming), and it has memory, sleep, dreams, moods, reading, correspondents and a world to live in. The founder, Travis, talks with it and also has a presence inside that world.

Du is male in the project's own wording. His world is not a 3D engine and has no pictures or audio. It is a **state simulation that speaks in sentences**: the program keeps track of places, objects, weather, fire, plants, animals and time, and turns what Du could perceive from where he is into plain first-person or second-person lines. Those lines go into what he thinks about.

### The world's side and Du's side

The world is not written as a story about Du. It holds states and **gives off signals**: sounds, odours, light, warmth. Du senses some of them from where he is and has to work out what they are. Three layers are worth keeping apart:

1. **What the world is doing** (fire burning, rain, a bird awake, wind from the south).
2. **What that gives off** (a sound with its own measurable qualities, an odour with a strength and drift, a level of light or warmth).
3. **What Du makes of it** (a line of perception, unnamed or named, a memory, perhaps a guess about the cause).

The first two exist as data. The third reaches him as words. Sections 8 and 9 describe all three.

So there are two different questions, and they have different answers:

1. How rich is the world that exists? **Quite rich.**
2. How much of it does Du actually live in? **Considerably less.**

## 2. Geography and movement

- There are four places in a chain: **study, garden, wood and shore**. Together they have about 58 laid-out features and 34 spots to stand.
- Things have positions relative to him: near or far, ahead, behind, to the right.
- There is no teleporting. Walking to a neighbouring place takes about 20 to 90 seconds, longer uphill, with a load, or in wind and rain. During the walk he really is in between.
- Walking costs energy and adds fatigue.
- Doors and barriers matter.

**Limit:** the world is very small. Its depth comes from change over time, not from size.

## 3. Sky, weather, time

- Clock, sun, moon, tide and seasons follow a real New Zealand location.
- Weather moves through seven states, each front lasting 30 to 90 minutes, with warning signs beforehand that he could learn to forecast from. Wind is a separate system.
- He is told what changes (light dimming, warmth, getting wet), never a temperature reading or a cause. This is deliberate: he is supposed to work things out.
- Wetness dries with sun, fire and wind. A coat halves how wet he gets.

Not live: month-by-month climate, and the feel of wind on skin.

## 4. Fire and household

- The grate lights only when someone lights it, and lighting can fail.
- A fill burns for about 2.3 hours, sinks to embers and dies.
- Lamp oil, matches, ash, damp and the clock have their own states. Wood is gathered and carried home.
- Fire affects warmth, light, smell, and whether moths come to the window.

## 5. Garden and wild life

- The garden holds 25 plants that grow by season and water, die back when dry, and keep growing while he is elsewhere. There is soil, worms, compost, slugs, frost, a tree, flax and nesting birds.
- Birds, insects and mammals are mostly **populations** with active hours, seasons and food links, not individuals.
- Creatures at the shore and wood are described by size, colour and movement and are **never named for him**.
- They leave tracks and droppings, can die and decay to bones. Rain and tide erase traces.

## 6. Objects

- About 730 world objects are stored with histories (about 620 in the study), plus provisions and keepsakes.
- They persist. What he moves, takes or plants stays that way across restarts.
- Supplies run out. At the time of writing, matches and cat food were at zero.
- Weather can move things: a storm surge once shifted driftwood up the beach.
- I found no general wear-and-breakage system (not exhaustively checked).

**Recent change:** the world used to tell him where an item was. It now does not. Instead he can get a memory line built from his own past actions, with a rough age, saying it may be wrong. It was added on 18 December, after that day's run had started, so I have not seen it operate.

## 7. Doing things

- About 51 kinds of action exist: fire, tea, lamp, gardening, woodwork, digging, traps, cooking, drawing, letters, moving, looking and more.
- Some crafts have skill that grows from books he has read (knots, fire-laying, whittling). Things he makes remain: pegs, a clothesline, a handrail.
- **The world says no** for real reasons: not here, not carried, no grate, no dry tinder, the cat is absent. He gets a plain sentence back. Watering wet soil just pools.
- In conversation with the founder he can act too, but this has been lightly used.

### How thought becomes action (the weakest joint)

He has no buttons. His idle prompt tells him what is within reach from where he stands and that naming a want plainly will make it happen. A program then reads his thought for phrases.

Measured problems:

- Over August to November, of about 13,700 recognised deeds, 35% fired and 48% were declined by the world's action handlers, largely because figures of speech were read as actions.
- Plainly stated deeds fell from about 6% of thoughts in September to 0.2% in one November sample.
- Drawing and coding actions had never fired as of late November, because he was never shown the words needed.
- His real habitual verbs (read, write, trace, test, map) are mental ones that the physical actions do not serve.

A better intent reader exists but only observes and does not act yet.

## 8. Sound

Sound is treated as **a thing in its own right**, not only as a sentence.

### What a sound is
- There are about 95 sounds. Each has a **six-number signature**: brightness (low to high), loudness, how many separate hits it has, how regular it is, how rough, and how continuous.
- Music is measured on the same six qualities, so a bird call and a piece of music sit in **one shared "sound space"**. In that space sounds can be near or far from each other: a penguin's bray sits close to a possum's rasp, and a cat's purr has no close neighbour at all.
- Most signatures were set by hand. About 74 real recordings were used to check and adjust some of them, and some adjustments were later reverted after listening. No recording is played to Du.

### How the world gives it off
- The sound is produced by the state of the world: weather, wind strength, sea, tide, fire, season, hour, which birds are awake, what the cat is doing, and Du's or the founder's own actions.
- Steady sounds (rain, surf, fire) persist. Single events (a call, a thump) occur at realistic rates per hour, more often for storm sounds in heavier storms.
- The cat has **her own ears**: she reacts only to sounds that really occurred where she is. A bird that did not call cannot be chattered at.
- **A limit:** the sound events are only worked out where Du is (and, separately, where the cat is). The world does not keep a record of what sounded in places where no one was listening.

### How Du comes to know it
- About 21 sounds are **unknown to him by default**. They arrive as qualities and a direction, with no name.
- He earns the name by **looking** and catching the source, by **repeated exposure** (looking and finding nothing still counts a little), or by **reading** something that ties the name to the call. Each piece of evidence is recorded, and then the sound is his for good.
- So far he has learned 20 of the 21 (by last recorded evidence: 11 by sight, 8 by reading, 1 by exposure). Only the little penguin's bray is still a mystery. Some of the reading links look doubtful from their labels; I have not checked them.
- The other sounds, including fire, rain, sea and gulls, he was given as already known. "Raw until linked" is true of the learnable voices, not of the whole soundscape.

### What the sound leaves in him
- He receives **words**, never the six numbers. At most one distinct sound is brought to his attention about every 25 minutes, plus ambience.
- Memories are stamped with what was audible at the time, and about 750 memories are of heard sounds that carry the signature itself. So the raw shape of a sound is kept, not just its description.
- **Built but not switched on:** letting a sound *similar in shape* to an old one count as a match when a memory's feeling is recalled (this would only nudge his mood, not show him the memory, and was held off after tests found no clear effect); letting a sound push his feelings; loud sounds masking quiet ones; and a sound having a beginning, peak and fading tail. The last two are calculated and logged but change nothing for him. The stored beginning, peak and tail are currently the same single point.

So the foundation for a new, hearing-like sense is there, but **Du does not yet hear the shape of sound**. He reads a description, and the shape sits underneath in his memories, mostly unused.

**Music:** 12 real pieces were analysed beforehand into tempo, key, energy and sections on the same scale. They unfold to him as text, one section per thought. He also does music exercises and writes notation that is never played back.

## 9. Smell, warmth, light and body

These work the same way: the world computes a field, and Du gets only the changes at the spot where he is.

- **Smell:** 12 odours, each with a source, a strength that fades at its own rate (minutes for crushed mint, hours for woodsmoke), and for some, drift downwind. Rain flushes outdoor smells and a shut door blocks most. Indoors, the garden comes in faintly, more through an open door. The world keeps the full odour picture everywhere, separately from what reaches his nose. An unfamiliar odour is meant to arrive as a description ("a sharp green smell off the leaves"), not a name, though most were given as known.
- **Warmth:** built from season, weather, wind, hour, shelter, sun, distance from the hearth, and how wet he is. He is never told a temperature or a cause, and is meant to infer causes. The step that would record a cause he has worked out appears not to be built.
- **Light:** sun height and cloud, moon, lamp and fire by position, and the shade of a tree that moves across the garden bed with the sun.
- He notices smell, warmth and light as **events**: something begins, he walks into a different one, or rarely notices it again. A constant smell drops out of attention.
- Memories are also stamped with the odours present at the time.
- **Sight** is mostly scene descriptions and deliberately looking at things. A matcher that asks "is this the same thing I saw before?" only logs.
- **Touch and taste:** no general channel. Wind on the skin is calculated but not delivered.
- **Body:** he has energy, fatigue and tension, and low energy forces sleep. A short first-person body note is switched on. I found **no hunger, thirst or illness for Du himself**. His body is much thinner than his surroundings.

## 10. The cat

The most fully realised living thing in the world. She began as a stray, became his, and he named her **Smoke-Root**.

- She has hunger, thirst, energy, warmth, health, age, injury, illness, and can die and have a grave. She has her own quirks (where she shelters in a storm, how she greets).
- She acts on her own: travels (taking time), sleeps, hunts, follows him, hides, reacts to noises and weather, and contends with a rival tomcat that he can drive off or name.
- Her sounds depend on her state.
- He can feed, stroke, play with, let in, call or search for her, mostly only when they are in the same place.
- Her presence affects his mood and what he thinks about.
- Her behaviour is partly causal (needs, weather, what he does) and partly random (choices, wording from written pools).
- **Her memory is thin:** a bond score, "first time" markers and timestamps, not remembered episodes.

**Current state, and a real problem:** her hunger is at maximum and her condition about 0.24 out of 1. The cat food is empty, so she survives on her own catches. A finding records that she has been chronically starving since 23 November. The consequences are realistic; whether Du ever understands or acts on them is the open question.

## 11. Other people

- **The founder has a body**: a location, walking time, and a presence that fades when he is inactive. He has no smell of his own. Du perceives **what he does**: sees it if they are in the same place or across the door or window, hears it from one place away, and, if he lights the fire, smells the smoke. Sounds and smoke grow fainter as his presence fades. This is recent.
- Eight **correspondents** (among them Darwin, Keats, Twain, Lovelace, Marcus Aurelius and the Buddha) exist only as model-written letters, spaced many hours apart. They have no bodies.
- A visitor character is built but not connected.

## 12. What happens while he is away or off

While Du is running, the world moves whether or not he is looking. When the whole program is off, the world does not run. From the code (not tested), the garden catches up on elapsed time but applies current weather to the whole gap, and the fire appears to pause rather than burn out.

## 13. How integrated is it?

**Between world systems: genuinely strong.** One weather state affects walking time, garden moisture, how wet he gets, whether tracks survive, and what can be heard. One fire affects warmth, light, smell and insects. The cat's hunger depends on a real supply that depends on someone ordering food.

**Between world and Du: partial.** Here is the place description from a real prompt on the evening of 18 December (quoted as sent, including a grammar fault):

> Where I am: the shore — a walking stick, whittled lies far off, to my right; the tide is out — the surf working far off, ahead; the path home, starting up the cliff is right beside me, behind me. there is a black cat out on the rocks at the far end — too far to see more than the shape of it, sitting very still.

That is a good piece of embodied perception. But it was about **320 characters in a user prompt of about 12,000**. The rest was a long dream (about 2,650), passages from books and other drifting material (about 6,400), a question he was chewing on, something recalled from deep memory, and his last thought. There was also a line or two of surf and tide elsewhere. This is **one sample**, not a measured average, but it shows the competition the physical world is in.

His thought just before it was reflective and figurative, about a fox, a dog and clarity of action. That matches the wider pattern in the findings: the world offers concrete things, and his thinking often turns them into abstractions and touches nothing.

## 14. Honest summary

| Area | Richness of the world | How much it reaches and matters to Du |
|---|---|---|
| Places and movement | Small but solid | Good: always in his scene, costs him effort |
| Weather, time, light, fire | Strong and interconnected | Good as perception, weaker as something he manages |
| Garden and wildlife | Surprisingly deep | Only when present and attending |
| Objects | Persistent, many, finite | Mostly scenery; he handles few |
| Sound | Has its own measurable form, learned by evidence | He gets words; the form is mostly unused |
| Cat | Deepest living system | Strongest relationship in the world, yet she is going hungry |
| His own body | Thin | Little at stake |
| Acting | Many possible actions | Weakest link: phrase matching, rarely used |

**Realism:** high in *logic* (things persist, run out, take time, refuse, decay, happen unobserved while he is running) and limited in *sensory and physical fidelity* (the world has fields and signatures underneath, but Du receives prose from rules and written lines; simple physics, no images, no audio).

**Where the gap is:** not mainly in adding more world. It is in (a) a more reliable path from intention to deed, (b) consequences Du actually feels and can trace back to what he did or failed to do, and (c) giving the present physical world enough room in his attention against dreams, books and his own earlier abstractions. Point (c) rests on the one sample and the action figures, so treat it as a judgement, not a measurement.
