---
name: academic-de-aigc
metadata:
  version: '1.8.0'
description: >-
  Edit English academic papers and reflective coursework in LaTeX, Markdown, DOCX
  or plain text. Use for academic polishing, author-voice revision, argument and terminology review, multi-draft comparison, cross-section consistency checks, revision history, econometrics review, private research records, de-AIGC requests
  and interpretation of GPTZero, ZeroGPT, Turnitin or third-party detector feedback. Also use for literature reviews,
  reference searches, DOI verification, evidence checks, APA 7 formatting and
  citation audits (文献检索、引用核查、参考文献). Preserve research evidence,
  citations, equations, formatting and the author's intended meaning.
---

# Academic editing and reference verification

## Editorial priorities

Respect the requested scope first. Preserve evidence, attribution and protected content. Check research logic, author conventions, argument flow and clarity in that order. Treat style counts as information only. Keep precise repetition, necessary conditions, natural lists, connective words, punctuation and appropriate passive voice. Do not insert cases, first-person pronouns or extra caveats to satisfy a style target.

For genre, terminology, argument, literature, limitations, decision tracing or substantive draft comparison, use [Editorial review and validation](references/editorial.md). Run scripts/editorial.py on local English TXT exports when useful. Review exclusions and evidence in context. Confirm which writing problem remains before another automatic pass. No reported percentage establishes a writing defect.

## Revision history and multi-report review

For ordered drafts, report stability, economic results, contribution review or a private dashboard, read [History](references/history.md). Use scripts/history.py for one or more TXT exports. Follow document, section, paragraph, sentence and clause locations back to the actual evidence. Inspect both cumulative and recent drift. Pause automatic edits for unresolved warnings, duplicate drafts or a score-only goal. Continue requested analysis. Generate HTML only when requested and keep it private because it embeds draft text.

For ZeroGPT, distinguish the displayed percentage from verified text coverage and classification confidence. Preserve unknowns. Use scripts/detector_report.py for manually transcribed records. Separate repeat scans from different drafts, estimates from native readings and vendor tests from independent research. Review genuine provenance before discussing possible false positives.

## Offline tools

For a multi-draft review, project index, author profile, assistance log or report comparison, read [Offline review](references/offline_review.md). Keep outputs private and create persistent profiles or logs only on request. Use manuscript.py review for document, paragraph and sentence locations and exact knowledge checks. Use its profile and record commands for approved samples and real actions. Use detector_report.py to validate transcribed report metadata before comparing results. Report missing evidence and avoid inferring scores for unseen material.

In verify, distinguish protected-token retention from manual review. Inspect delta.semantic_review even when the command succeeds. In review_candidates.py check distinct_alternatives and each block's semantic_review. State how many distinct alternatives were actually compared when reporting a selection. Restore an unsupported change. No minimum is required unless the user requests one.

## Manuscript review

Use [Manuscript review](references/manuscript_review.md) for author samples, project knowledge, field-specific editing, multiple drafts or a consistency audit. For full revisions use all applicable modules. Establish voice and discipline from supplied material, index claims and measures, identify paragraph roles, compare candidates for meaning, then trace the selected claims across sections and record the decision privately. Do not require samples or create a persistent profile by default.

For multiple UTF-8 text drafts, run `python scripts/review_candidates.py original.txt a.txt b.txt --keep "primary outcome"` when useful. Inspect all changed blocks, including those with no flags. Use `--selected 0 --reason "Original preserves the qualification" --out private/decision.json` to record a choice in an existing private folder. The first input is index 0. For recovery use the saved original, not the JSON.

## References and literature reviews

- For source discovery, validation, evidence tables or matching in-text citations with the reference list, read [Reference management](references/reference_management.md). Use the bundled Crossref and local citation scripts as appropriate.
- For APA 7 citations or formatting, read [APA 7](references/apa7.md). Honour any explicit institutional style requirements.
- Preserve existing citations in editing mode. For an authorised citation correction, document the evidence and change only verified fields. Keep unresolved issues visible. Do not infer support for a claim from metadata.
- Keep manuscripts, inventories, downloaded works and search outputs in the user's project. Never add them to this reusable skill.

## Evidence-led editing and detector reports

For academic voice or de-AIGC edits, consult [Editorial review](references/ai_patterns_and_rewriting_guide.md). For major revisions use [Examples](references/human_academic_style_anchors.md) selectively. For scores, screenshots or a stalled revision, read [Detector evidence](references/detector_evidence.md) first. Use scripts/report_scope.py for comparable local TXT excerpts. Its output describes the supplied files only.

Local counts describe writing and formatting patterns. Never optimise them as substitutes for an external detector, infer a writer's identity, or turn a score into a percentage of passages. Keep manuscripts local unless a specific transfer is explicitly authorised. Do not run external detection or translation loops by default.

## Editing principles

Use the smallest edit that solves a specific writing or research-logic problem. Ask what the author meant only when the supplied material leaves a consequential choice unresolved. A detector score is never a promised outcome.

For targeted edits or a supplied rewrite, follow [Compare and select](references/ai_patterns_and_rewriting_guide.md#compare-and-select). Build a small glossary from the source, compare distinct alternatives against the unchanged original in context, then check the merged paragraph against the source. Keep the original on a tie. Show alternatives only when requested. For analysis-only requests, leave the manuscript untouched.

## Non-Negotiable Constraints

1. **Zero Data Distortion**: Never alter, round, fabricate, or drop numbers, sample sizes, percentages, coefficients, $p$-values, or units.
2. **Zero Citation Loss**: Never drop or alter citation keys (`\cite{...}`, `(Author, Year)`, `[1, 2]`) or cross-references (`\ref{...}`, `Table 1`).
3. **Register Matching (`academic` vs. `reflective`)**:
   - **`academic` mode** (research papers, journal manuscripts, abstracts, rebuttals): Objective scholarly prose, no contractions, discipline-accurate terms, calibrated claim verbs (`prove` -> `indicate` / `show empirically`).
   - **`reflective` mode** (course reflections, learning journals, personal essays): Grounded first-person student voice; avoid corporate-consulting jargon and overly polished symmetry.
4. **Protected Sections**: Do not rewrite verbatim quotes, equations, tables, code blocks, or bibliography entries.

## Choose the scope before editing

- For a light polish, keep the author's order, vocabulary, pronouns and spelling convention wherever they work. Leave clear sentences alone. For reflective work, preserve first-person experience without inventing anecdotes.
- For a substantial rewrite, outline each paragraph's claim, evidence and qualification. Reorder only where the reasoning is hard to follow. Use the author's own notes, including notes in another language, to explain their decisions in plain English. Keep proposed explanations distinct from findings.
- Honour read-only requests. When editing files, preserve the original by default and save one clearly named revision. Respect an explicit request for in-place editing. Keep editorial notes outside the manuscript unless requested.
- Length alone never triggers translation, a complete rewrite or an external upload. Keep unpublished work local unless the user authorises a specific external service. If the user chooses to test personally, leave testing to them.

## Check the research before changing the prose

1. Read the requested sections and relevant supplied materials. Match variable names and abbreviations against the instrument, appendix, equations and hypotheses. Record unresolved conflicts for the author instead of deciding which design they used.
2. Check what each measure actually captures. Distinguish perceptions from recorded expenditure, intentions from observed behaviour and perceived opportunities from expectations. Preserve time windows, item counts, scale anchors, units and population boundaries. Explain why a setting was chosen without implying representative sampling.
3. Keep the abstract, questions, objectives and methods consistent about study status, measurement timing and analysis. Do not turn a planned survey into completed work. A single cross-sectional survey cannot establish the temporal order of a proposed mediation process.
4. Distinguish direct, indirect and total associations. Opposing indirect paths can offset one another. A non-significant overall estimate alone does not demonstrate cancellation or the absence of either path. Do not silently add controls, tests, sampling procedures or results.

## Edit and review

- Diagnose the problem locally. For example, replace "the programme reduced departures" with "participants reported a lower intention to leave" only if the measured outcome and comparison support that statement. If the evidence is missing, flag the issue.
- Use a concrete item or an author-supplied rationale when it clarifies why a choice matters. Avoid turning methods into a catalogue of item codes. Remove repeated explanations across sections while retaining details needed to read each section independently.
- Do not impose sentence-length quotas, punctuation bans, synonym substitutions or artificial errors. Skip blanket smoothing after local edits. Treat style guides and script warnings as prompts for review. They cannot establish authorship.
- Back-translation is optional for requested translation work. Check any translated passage against its source for technical meaning, polarity and tense. Preserve provenance and document metadata by default.

### Optional local checks

```bash
python scripts/aigc_audit.py audit "<input_file>" --mode academic
python scripts/aigc_audit.py verify "<original_file>" "<revised_file>" --mode academic --keep "term1,term2"
```

Use `--mode reflective` for reflective work. Inspect missing terms, citations, numbers, negations and large shifts in meaning manually. A passing script check does not establish semantic fidelity.

For DOCX, edit the relevant runs in a copy. Preserve inline emphasis, fields, hyperlinks, numbering and styles. Reopen the file and compare references, tables, equations and figures with the original. Check numbers in context, since matching counts can conceal swapped values. Inspect rendered pages when available and disclose any missing checks. Report meaningful changes and unresolved design conflicts separately.

## Respond to repeated detector feedback

- Read the scanner's own labels. For a panel showing whole-text class probabilities, report AI, Mixed and Human separately. Mixed or AI Polished does not specify a fraction of human-written words. A drop in AI with Human unchanged is no improvement on a Human target.
- Check which passage was scored, the version, word count and detector mode. A changed-text notice introduces uncertainty. Accept the user's confirmation about the scan instead of repeatedly requesting a rescan. Do not infer sentence-level causes from a document-level result.
- Compare equivalent excerpts. If useful and requested, export exactly the selected paragraphs from the saved revision as plain text. A score for an excerpt says nothing definitive about the entire paper.
- If repeated revisions leave the requested metric unchanged, stop cycling through surface rewrites. Explain what remains unverified. Keep the strongest accurate draft and offer a focused edit based on the author's own wording or a specific unresolved issue. Never claim that a change will meet a percentage threshold.
- Share only general lessons in public skill updates. Exclude manuscripts, screenshots, account information and identifying examples.

## Section revisions and local checks
Before editing, save an unchanged version in the project. Identify the authorised sections and freeze the rest. For each revised claim check its source, date, unit and scope. Distinguish calculations, examples and causal evidence. Only restructure passages where the user requests it or the evidence requires it. No minimum edit percentage. Preserve disclosure and genuine authorship.
For Word, retain cover, styles, TOC, SEQ/REF fields, notes, tables and references. Edit text runs around fields. Refresh the TOC locally and verify pages. Compare protected sections and table cells before replacing any deliverable.
For English review exports extract equivalent body text from both versions with unique heading lines. Run python scripts/revision_guard.py BEFORE AFTER NEW_DIRECTORY --lock "First protected heading" --limit 2000 --feedback "platform, version, scope, date, separate reported labels or untested". Omit --lock if no protected suffix. Check other locked ranges separately. Compare the split files against the source after newline normalisation. Keep snapshots, feedback and diffs private in the project.
Do not infer authorship or causes from highlighting. Stop repetitive surface changes when feedback stalls. Do not promise scores, automate prohibited services or submit work externally without permission.
