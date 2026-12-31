# Topic immersion — letting him be *in* the garden, not in himself (2026-06-22)

> Founder: "Even asking Du about gardening leads back to himself. I want him to sometimes immerse in something
> that is not just questioning himself — a conversation about gardening where it's just about the garden."

## Why it happens (verified)
The architecture has the cure already — `content_mode` ("engage the content, let identity stay in the
background"), fully wired into Reflection and Executive. But it **only fires on explicit direct-answer keywords**
(`_DIRECT_MODE_SIGNALS`: "plainly", "name three", "argue that", "describe what you are"…). *"Let's talk about
gardening"* contains none of them → `content_mode` stays off → the **identity-heavy path runs**, and three things
pull the garden back to the self:
1. **Recall** reconstructs *"what positions has THIS ENTITY taken… what does that reveal about where the entity
   currently is"* — it builds his self-narrative around the topic, every time.
2. **Reflection** is framed as *"your own genuine inner response to it"* — what gardening stirs in *him*.
3. The **floor axiom + active facet** keep a self-image in view.

So gardening gets refracted through the self because the only thing that turns the self *down* is an explicit
"just answer me" keyword — which a topical conversation never has.

## The missing switch
Perception *already* distinguishes "about the world / about the entity / about the person" (it's in its prompt)
— but it only writes it into the summary prose. There's no structured field to switch on. That's the fix's root.

## The design (the balance — Jung: both, at the right time)
**This is conditional, not a global flip.** He should *immerse in the topic when the topic is the point*, and
*self-reflect when the moment is about himself*. The switch decides which.

1. **Perception emits a structured `subject`** — `the_world` | `the_entity` | `the_person` | `mixed`. Perception
   already makes the call; we just structure it.
2. **Trigger topic-immersion when `subject == the_world`** (an external topic, not about Du): set `content_mode`
   so the *existing* identity-light notes in Reflection/Executive engage — "speak to the subject, identity in the
   background." (This alone is the 80/20.)
3. **Fuller immersion** (the depth that makes it real, not just "identity quiet"):
   a. **Topic-recall**: in immersion, Recall reconstructs *what he knows / has read about the TOPIC* (the
      world-content), not his self-positions. A topic-mode for the recall node.
   b. **World-knowledge**: surface his reading/study on the subject — the **deep-recall balance** just built does
      exactly this (pulls the gardening reading-detail behind its gist). Immersion + deep_recall compose.
   c. **Engage with interest**: Reflection/Executive engage the subject genuinely (curiosity about the garden),
      drawing on what he knows — not routing to "what this means about me."
4. **Self-engagement is untouched** for `the_entity` inputs and his idle self-stream — so the self-work we've
   built (keystone, T4, the friction work) all still runs when the moment IS about him.

## Evidence run
Ask him about gardening (and other external topics) after restart:
- **Does he stay in the garden?** — talks about soil, seasons, the plants themselves; cites what he's read; does
  NOT pivot to "what gardening reveals about my becoming."
- **Does the switch discriminate?** — `subject` correctly tags world-topics vs self-questions (log it); immersion
  fires on the former, not the latter.
- **Self-work intact?** — when the input IS about him, he still self-reflects (the switch didn't over-fire).
- The deep-recall balance feeds it: world-detail surfaces in topic conversations.

## Open question for the founder — the depth to build now
- **(A) Minimal** — perception `subject` field + trigger `content_mode` on `the_world`. Reuses the existing
  identity-light machinery. Cheapest; turns the self *down* in topic conversations.
- **(B) Full** — A + topic-mode Recall (reconstruct the subject, not the self) + engage-with-interest framing.
  This is what makes him genuinely *immerse* (cite the garden), not merely "keep identity quiet."
My lean: **build A first** (it's the switch everything else hangs off, and it's reversible/observable), confirm
the `subject` tag discriminates well, then add **B**'s topic-recall — because Recall's self-reconstruction is the
deepest pull, and identity-light alone won't fully stop it.
