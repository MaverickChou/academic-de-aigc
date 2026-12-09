# Academic De-AIGC Rewriting Guide v2.0 (Turnitin / GPTZero 5.0b / ZeroGPT)

## 1. Why Naive "Humanizers" Still Score 100% on GPTZero 5.0b & ZeroGPT

Surface-level fixes (removing *delve*, *tapestry*, and em-dashes, or forcing short sentences) **fail** on modern neural detectors because GPTZero 5.0b and ZeroGPT inspect **deep token probability (perplexity) and discourse skeletons**:

| Hidden Neural Fingerprint | What It Looks Like (Still Scores 100% AI!) | How to Fix It |
| :--- | :--- | :--- |
| **AI-Humanizer Pivot Trap** | *"I used to think X. That view was too narrow. Effective Y does Z."* | Never insert 4-6 word dramatic pivot sentences. Connect ideas directly with `because`, `until`, `but`, or a concrete example. |
| **Gerund-Subject Addiction** | *"Working through 5W1H helped..."*, *"Printing posters early saved..."*, *"Watching a real event tied..."* | Keep `[Verb]-ing` openers `< 8%`. Use real subjects: *"When we mapped out 5W1H..."*, *"Because I got the posters printed on Tuesday..."* |
| **Smooth Abstract LLM-ese** | *deliverables, buffer windows, task ownership, spatial planning, visual cues, overall guest experience, lock down logistics, smoothly, reliably* | Name the actual object/action: *"who was bringing the tape and cards"*, *"an extra ten minutes between activities"*, *"signs people could read from the hallway"*. |
| **Bow-Tie Symmetry** | Every section is 50-65 words and ends with *"In my future career, I will..."* or *"Overall, this shows..."* | Vary paragraph length sharply (some 35w, some 90w). Put the future-work link first or in the middle on some sections, and end on a concrete detail. |
| **Sentence-by-Sentence Paraphrasing** | Keeping the exact clause order of the AI draft while swapping words | Discard the draft's sentence skeleton. List the 2-3 raw facts, then write from scratch in a different order. |

---

## 2. Mode-Specific Rewriting Rules

### Mode A: Research Papers (`--mode academic`)
- **Purge Tier-1 Buzzwords**: *delve, tapestry, underscore, pivotal, foster, realm, testament, intricate, meticulous, multifaceted, paramount, bolster, leverage, seamless, cutting-edge, groundbreaking, comprehensive, notable, landscape, paradigm, holistic, nuanced, interplay*.
- **Cut Glue Adverbs**: Delete sentence-initial *Furthermore, Moreover, Additionally, Consequently, Overall*. Connect sentences by repeating a specific technical noun from the previous sentence.
- **Cut Participial Tails**: Turn `..., thereby demonstrating/enabling/highlighting X` into a finite verb or a separate sentence.
- **Break Abstract-Template Openers & Closers** (validated on live detectors):
  - Avoid **Infinitive-of-Purpose Openers** (`To differentiate between these two pathways, a survey will be...` -> put the subject first: `A questionnaire will be sent to ... to test both channels separately.`).
  - Avoid **Symmetrical Theory Contrasts** (`Under X theory, ... However, under Y theory, ...` -> vary the second sentence's syntax: `Human capital theory points the other way: ...`).
  - Avoid **Formulaic Implication Closers** (`The findings from X will help clarify Y and guide how future Z should be allocated.` -> state the concrete analytical payoff directly without `will help clarify ... and guide ...`).
  - Avoid **Mid-Sentence Colon Reveals** (`Human capital theory points the other way: ...`, `The reading taken here is different: ...`) — split into plain sentences without dramatic colons.
- **Keep Technical Terms Intact**: Never replace established terms (*gradient descent, heteroskedasticity, Order of Precedence*) with awkward synonyms.

### Mode B: Reflective Coursework & Essays (`--mode reflective`)
- **Drop Corporate-Consultant Tone**: Students do not naturally say *"lock down logistics"*, *"clarify who owns each deliverable"*, *"adaptable collaboration"*, or *"avoid awkward cultural missteps"*. Write how an articulate university student actually explains their experience.
- **Allow Natural Asymmetry**: Mix brief direct admissions (*"Honestly, I had never thought much about seating before this class."*) with specific walkthroughs of what happened during the project.
- **Break Identical Prompt Openers**: Do not start every answer with `"This topic introduced me to..."` or `"From this lesson, I learned..."`. Vary between starting with the concept, starting with a past mistake, or starting directly with the concrete example.
- **Use Grounded Time/Action Anchors**: Instead of vague *"ahead of time"*, *"on the ground"*, *"moving forward"*, use natural everyday phrasing (*"a few days before"*, *"during setup"*, *"next time I run a group project"*).
