---
name: academic-de-aigc
description: >-
  Audit, humanize, and de-AIGC English academic papers and reflective coursework (LaTeX,
  Markdown, DOCX, or plain text) to lower AI detection rates on Turnitin AI and GPTZero
  (Model 5.0b+) while strictly preserving factual data, formulas, and citations. Use when
  the user asks to reduce AI detection rate, humanize an English paper/essay/reflection/
  abstract/rebuttal, or pass Turnitin/GPTZero.
---

# Academic De-AIGC & Humanizer (English)

This skill targets **GPTZero (Model 5.0b+)** and **Turnitin AI**.

> **Core Reality Check**: Modern neural detectors measure **token-level log-probability (perplexity)** and **LLM discourse cadence**, not just buzzwords. The local `audit` command outputs a **Heuristic Style-Signal Score (proxy only — NOT an official GPTZero/Turnitin percentage)**. To break LLM probability trajectories reliably, combine concrete rewriting with **non-AI NMT back-translation** and **minimal word-only post-editing**.

## Non-Negotiable Constraints

1. **Zero Data Distortion**: Never alter, round, fabricate, or drop numbers, sample sizes, percentages, coefficients, $p$-values, or units.
2. **Zero Citation Loss**: Never drop or alter citation keys (`\cite{...}`, `(Author, Year)`, `[1, 2]`) or cross-references (`\ref{...}`, `Table 1`).
3. **Register Matching (`academic` vs. `reflective`)**:
   - **`academic` mode** (research papers, journal manuscripts, abstracts, rebuttals): Objective scholarly prose, no contractions, discipline-accurate terms, calibrated claim verbs (`prove` -> `indicate` / `show empirically`).
   - **`reflective` mode** (course reflections, learning journals, personal essays): Grounded first-person student voice; avoid corporate-consulting jargon and overly polished symmetry.
4. **Protected Sections**: Do not rewrite verbatim quotes, equations, tables, code blocks, or bibliography entries.

## Length & Genre Routing (Based on GPTZero 5.0 / arXiv:2602.13042)

GPTZero Model 5.0b uses a hierarchical multi-task classifier (`Human`, `Mixed`, `Pure AI`, `AI-Polished`, `AI-Paraphrased`) trained with multi-tiered automated red teaming (**Paraphraser Shield**). Route your workflow by document length:

- **Short Abstracts / Dense Academic Paragraphs (`< 300` words)**:
  - **Do NOT default to NMT back-translation**: short, jargon-dense abstracts leave too little statistical baseline, and minor NMT phrasing artifacts can trigger `Possible AI Paraphrasing`.
  - Use **Strategy A (Minimal-Edit)** on human notes, or write clean, direct academic prose without LLM rhetorical symmetry (`The reading taken here is different:`, `To differentiate...`, `..., providing practical evidence...`), and evaluate inside the **full manuscript context** rather than in isolation.
- **Long-Form Coursework, Reflections & Paper Bodies (`>= 500` words)**:
  - Run the full 5-stage workflow below, including **non-AI NMT back-translation** (Stage 3) and **Surgical Re-NMT** for any remaining flagged sentences.
- **Anti-`AI-Polished` Rule**: Never "upgrade" grammatically valid human sentences into slicker academic prose — Model 5.0b explicitly flags over-polished text as `AI-Polished`.

## Five-Stage Workflow

### Stage 1: Baseline Heuristic Audit

```bash
python scripts/aigc_audit.py audit "<input_file>" --mode academic
# For reflective coursework/essays:
python scripts/aigc_audit.py audit "<input_file>" --mode reflective
```

Review the proxy metrics before editing:
- **Heuristic Signal Score** (target `< 20`)
- **Abstract LLM-ese Count** (target `0`)
- **Gerund-Led Sentences (`Working through...`, `Printing...`)** (target `< 8%`)
- **AI-Humanizer Pivot Traps** (target `0`)
- **Paragraph Length CV** (target `>= 0.25`) & **Sentence SD / CV** (`SD >= 7.0`, `CV >= 0.35`)

### Stage 2: Human-Like Asymmetric Drafting (Fact-Card Method)

Choose Strategy A when the user provides their own rough draft/notes, or Strategy B when rewriting an AI draft:

- **Strategy A (Minimal-Edit Human-Draft Mode)**: Preserve the user's own word order and phrasing; fix only objective grammar/clarity issues. Never "upgrade" plain verbs into corporate or textbook English.
- **Strategy B (Fact-Card Deconstruction + Human Style Anchor)**: Load [references/human_academic_style_anchors.md](./references/human_academic_style_anchors.md) and [references/ai_patterns_and_rewriting_guide.md](./references/ai_patterns_and_rewriting_guide.md):
  1. **Deconstruct to Raw Fact Cards**: Strip the AI draft into bare bullet facts (numbers, citations, institutional details, variables). Discard 100% of the draft's transitions, topic bridges, and rhetorical contrasts.
  2. **Draft Asymmetric Blocks**: Re-order and write each block independently with varied roles (e.g., lead with concrete case data instead of a universal maxim; synthesize 2-3 citations in one sentence; use natural academic `We` / `Our` for the research design). Never keep the original 1-to-1 sentence skeleton.
  3. **Zero Global Smoothing**: Do NOT run a final "improve flow/transitions" pass after stitching blocks together.
  4. **Eliminate All LLM Tells**: Zero em-dashes (`—`), zero AI-pivot traps, zero infinitive-purpose openers (`To differentiate...`), zero mid-sentence colon reveals (`X points the other way:`), zero academic bridge clichés (`In this context`, `In practice, however`, `provides a well-suited empirical setting`), and `< 8%` gerund-led sentences.
  5. **Optional User Style Anchor**: If the user provides a pre-2022 journal sample or their own past writing, mirror its exact voice, verb simplicity, and sentence cadence.

### Stage 3: Pluggable Non-AI NMT Back-Translation (Long-Form `>= 500` Words)

Pass the asymmetrically drafted text through the built-in non-AI NMT back-translator while automatically freezing citations, math, and `;`-separated `--keep` domain terms:

```bash
# Academic papers: use --pivot de (German, cleaner academic syntax & lower red-team overlap than zh-CN)
# or multi-hop --pivot ja,de for stronger perturbation
python scripts/aigc_audit.py backtranslate "<revised_file>" -o "<nmt_file>" \
  --provider auto --mode academic --pivot auto --keep "term1;term2;Author, 2024"

# Reflective essays: --mode reflective --pivot auto defaults to zh-CN
```

**CRITICAL Post-NMT Rule**:
- Inspect `<nmt_file>` ONLY to fix broken grammar, wrong tenses, or literal NMT mistranslations.
- **NEVER ask the LLM to "polish" or rewrite whole sentences after NMT back-translation**, or LLM token probabilities will immediately return.
- **Surgical Re-NMT Rule (Follow-up Passes)**: If a detector still flags 1-3 specific sentences after the first pass, rewrite ONLY those sentences and **run those newly written sentences through `backtranslate` again** before splicing them back into the green text. Never splice raw LLM-written sentences directly into an NMT-washed paragraph.

### Stage 4: Integrity & Semantic Guardrails Gate

```bash
python scripts/aigc_audit.py verify "<original_file>" "<nmt_file>" --mode <academic|reflective> --keep "term1,term2"
```

Confirm:
- `INTEGRITY: PASS` (`0` missing citations, refs, numbers, or `--keep` terms).
- Review any semantic warnings (negation polarity shifts, low content-word cosine `< 0.45`, or length drift `> 35%`).

### Stage 5: Provenance Scrubbing (and Optional DOCX Writeback)

```bash
python scripts/aigc_audit.py scrub "<nmt_file>" -o "<clean_file>" --ascii-punct

# Optional: write revised plain-text paragraphs back into a formatted .docx template (requires python-docx)
python scripts/aigc_audit.py docx-apply "<template.docx>" "<clean_file>" -o "<final.docx>"
```
