# Pre-2022 Human Academic Style Anchors

Modern neural detectors (e.g., GPTZero Model 5.0b, `arXiv:2602.13042`) recognize the "average LLM academic voice" produced by GPT-4, Claude, and Gemini. Use these concrete, pre-2022 human scholarly conventions to break out of the default LLM distribution.

## 1. How Real Human Empirical Papers Differ from LLM Drafts

| Dimension | Default LLM Academic Prose (Flagged) | Authentic Pre-2022 Human Academic Prose |
| :--- | :--- | :--- |
| **Opening** | Abstract universal maxim (*"Organisations facing a retention problem reach first for training."*) | Open directly with the empirical puzzle, institutional fact, or specific number (*"In 2026, China Post budgeted roughly RMB 302.95 million for staff training..."*). |
| **Literature Review** | Neat 1-sentence-per-paper parade (*"Author A (2023) found X. Author B (2025) found Y. Jointly these studies point to..."*) | Group 2-3 studies by mechanism or contrast inside a single analytical sentence; drop meta-summary wrap-up sentences (*"Jointly these studies..."*). |
| **Voice** | Rigid impersonal third-person throughout (*"This study estimates..."*, *"The model is kept deliberately simple."*) | Natural academic first-person (`We examine...`, `Our survey covers...`, `We treat...`) mixed with direct passive where standard. |
| **Paragraph Shape** | Every paragraph is 4-5 sentences with a topic sentence, elaboration, and wrap-up | Asymmetric blocks: a 2-sentence institutional paragraph followed by a dense 6-sentence empirical synthesis, ending on a concrete fact or citation rather than a moral bow-tie. |
| **Rhetorical Cadence** | Antithetical triads (*"A makes it look helpful, B makes it look harmful, and neither leaves zero"*), semicolon mirrors, colon reveals | Plain, direct linear statements without symmetrical showmanship. |

## 2. Fact-Card Deconstruction Method (Mandatory Before Drafting)

Never paraphrase an AI draft sentence-by-sentence. Instead:
1. **Strip to Raw Fact Cards**: Extract ONLY numbers, citations, institutional facts, and variable relationships into bare bullet points. Discard 100% of the draft's transitions, framing sentences, and rhetorical contrasts.
2. **Assign Asymmetric Block Roles**:
   - **Block A (Case/Data First)**: Open directly with the concrete setting and numbers (e.g., China Post's budget and turnover puzzle), 2-3 sentences.
   - **Block B (Theoretical Tension)**: Explain the two competing theories plainly without symmetrical `Under X... However, under Y...` mirrors.
   - **Block C (Synthesized Empirical Gaps)**: Combine prior studies directly by contrast rather than summarizing one paper per sentence.
   - **Block D (Direct `We` Research Design)**: State the sample, variables, and mediators plainly in first-person plural (`We survey...`, `Our model treats...`).
3. **Zero Global Smoothing**: Once blocks are drafted, stitch them directly — do NOT run a global "improve transitions and flow" pass, which re-injects LLM uniformity.

## 3. Custom User Style Reference (`--style-ref`)

If the user supplies 300-500 words of their own past writing (or a pre-2022 paper from their target journal):
- Match its average sentence length, use of `We` vs. third-person, parenthetical style, and citation density.
- Prefer its plain verb choices over elevated LLM synonyms.
