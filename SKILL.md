---
name: academic-de-aigc
description: >-
  Audit, humanize, and de-AIGC English academic papers and reflective coursework (LaTeX,
  Markdown, DOCX, or plain text) to lower AI detection rates on Turnitin AI, GPTZero
  (Model 5.0b+), and ZeroGPT while strictly preserving factual data, formulas, and citations.
  Use when the user asks to reduce AI detection rate, humanize an English paper/essay/reflection/
  abstract/rebuttal, or pass Turnitin/GPTZero/ZeroGPT.
---

# Academic De-AIGC & Humanizer v3.0 (English)

This skill targets **GPTZero (Model 5.0b+)**, **ZeroGPT**, and **Turnitin AI**.

> **Core Reality Check**: Modern neural detectors (GPTZero 5.0b, ZeroGPT, Turnitin) measure **token-level log-probability (perplexity)** and **LLM discourse cadence**, not just buzzwords. Any polished, textbook-style explanation generated end-to-end by an LLM will often still score 80-100% AI even with zero buzzwords. Therefore, this skill prioritizes **Minimal-Edit Human-Draft Polishing** first, and **Anti-Textbook / Plain-Voice Reconstruction** second.

## Non-Negotiable Constraints

1. **Zero Data Distortion**: Never alter, round, fabricate, or drop numbers, sample sizes, percentages, coefficients, $p$-values, or units.
2. **Zero Citation Loss**: Never drop or alter citation keys (`\cite{...}`, `(Author, Year)`, `[1, 2]`) or cross-references (`\ref{...}`, `Table 1`).
3. **Register Matching (`academic` vs. `reflective`)**:
   - **`academic` mode** (research papers, journal manuscripts, abstracts, rebuttals): Objective scholarly prose, no contractions, discipline-accurate terms, calibrated claim verbs (`prove` -> `indicate` / `show empirically`).
   - **`reflective` mode** (course reflections, learning journals, personal essays): Natural, grounded first-person student voice; avoid corporate-consulting jargon and overly polished essay symmetry; light natural contractions (`didn't`, `wasn't`, `I'd`) are acceptable if appropriate for the course.
4. **Protected Sections**: Do not rewrite verbatim quotes, equations, tables, code blocks, or bibliography entries.

## Five-Stage Workflow

### Stage 1: Deep Baseline Audit (v2.0)

Run the local v2.0 audit script (note: on Windows, use the actual Python binary if `WindowsApps\python.exe` is a store stub):

```bash
python "scripts/aigc_audit.py" audit "<input_file>" --mode academic
# For reflective coursework/essays:
python "scripts/aigc_audit.py" audit "<input_file>" --mode reflective
```

Check ALL v2.0 signals before rewriting:
- **Overall Risk Score** (target `< 20`)
- **Abstract LLM-ese Count** (target `0`)
- **Gerund-Led Sentences (`Working through...`, `Printing...`)** (target `< 8%` of sentences)
- **AI-Humanizer Pivot Traps** (target `0` — artificial 4-7 word punchy sentences like *"That realization surprised me."*)
- **Paragraph Length CV** (target `>= 0.25` — break uniform paragraph word counts)
- **Sentence Length SD / CV** (target `SD >= 7.0`, `CV >= 0.35`)

### Stage 2: Deep Neural-Aware Rewriting (v3.0)

Choose the right rewriting strategy based on what the user provides:

#### Strategy A (Highest Pass Rate): Minimal-Edit Human-Draft Mode
When the user supplies their own rough English draft, bullet notes, or Chinese draft:
- Preserve the user's own sentence order, phrasing, and slightly imperfect natural rhythm.
- Fix ONLY objective grammar errors, wrong prepositions, or broken clarity. Do **not** "upgrade" plain verbs into polished textbook/corporate English.

#### Strategy B: Anti-Textbook / Plain-Voice Reconstruction (When Rewriting an AI Draft)
Load [references/ai_patterns_and_rewriting_guide.md](./references/ai_patterns_and_rewriting_guide.md) and apply these rules:

1. **Kill the "Textbook Explainer" Voice**: LLMs reflexively define concepts like a textbook (*"Unlike a basic checklist, it lays out..."*, *"Protocol officers keep an event in order..."*). In reflective coursework, write like a student logging what happened in class (*"In class we went through..."*, *"I only realized later that..."*). In research papers, state the empirical claim directly without pedagogical framing.
2. **Break Symmetrical Parallel Clauses**: Avoid balanced LLM contrasts (`Unlike X, Y...`, `Whether A or B, C...`, `Not only..., but also...`, `When X happens, half the team... while the other half...`). Use plain, asymmetric sentences.
3. **Kill the "AI-Humanizer Pivot Trap"**: Never insert fake dramatic 4-6 word pivot sentences (*"That view was too narrow."*, *"The lectures corrected that assumption."*) just to boost burstiness.
4. **Eliminate Gerund-Opener Addiction**: Keep `[Verb]-ing ...` sentence openings under `8%`.
5. **Drop Smooth Abstract LLM-ese**: Replace high-probability LLM phrases (*deliverables, buffer windows, situational awareness, spatial planning, overall guest experience, lock down logistics, smoothly, reliably*) with plain everyday words.
6. **Zero Em-Dashes & Minimal Rule-of-Three**: Remove `—` and break `A, B, and C` triadic lists.
7. **Kill Generic Hypotheticals & Moral Aphorisms (Validated against live detectors)**:
   - Replace generic third-person hypotheticals (`If a group skips X, two people Y while Z`, `When people don't..., some... while others...`) with first-person concrete observations (`I saw how easily...`, `During our own prep, I noticed...`).
   - Replace gerund cleft rules (`Splitting tasks clearly is what stops...`) and generic moral wrap-ups (`The booth taught me that a group only works well if...`) with direct personal statements (`Once we divided the jobs early, setup felt much calmer.`).
8. **Flag Personal-Detail Anchors**: For stubborn GPTZero 5.0b passages, explicitly mark 2-3 spots where the author should drop in a concrete personal detail (venue name, tool used, real mistake, exact number of attendees) that no LLM could predict.

### Stage 3: Non-AI NMT Back-Translation (Crucial for ZeroGPT / GPTZero 5.0b)

Because any prose generated directly by an LLM still follows LLM token probabilities, pass the rewritten draft through the built-in **non-AI NMT back-translator** (`EN -> zh-CN -> EN`, or `--pivot de` / `--pivot ja`) while freezing citations, math, and domain terms:

```bash
python "scripts/aigc_audit.py" backtranslate "<revised_file>" -o "<nmt_file>" --pivot zh-CN --keep "term1,term2,term3"
```

**CRITICAL Post-NMT Rule (Do NOT Break This!)**:
- Inspect `<nmt_file>` ONLY to fix broken grammar, wrong tenses, or mangled domain terms.
- **NEVER ask the LLM to "polish", "improve flow", or rewrite whole sentences after NMT back-translation** — doing so immediately restores LLM token probabilities and shoots ZeroGPT/GPTZero back up to 90-100%.

### Stage 4: Integrity & Delta Verification Gate

```bash
python "scripts/aigc_audit.py" verify "<original_file>" "<nmt_file>" --mode <academic|reflective>
```

Confirm:
- `INTEGRITY: PASS` (`0` missing citations, refs, or numbers).
- All protected domain terms survived back-translation accurately.

### Stage 5: Provenance Scrubbing

```bash
python "scripts/aigc_audit.py" scrub "<nmt_file>" -o "<clean_file>" --ascii-punct
```
