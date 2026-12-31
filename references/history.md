# Offline revision history

Use Python 3.9+ in the skill root. Order drafts oldest first and use UTF-8 text exports. Compare equivalent selections. Review-only commands print JSON and never edit the inputs.

~~~sh
python scripts/history.py original.txt draft-a.txt draft-b.txt
python scripts/history.py original.txt draft-a.txt --report original.json --report scan.json --html ../private/history.html --out ../private/history.json
python scripts/detector_report.py first.json second.json third.json
~~~

Output folders must already exist. Choose new filenames. HTML contains the drafts, names, highlighted changes, labels and evidence. Keep it private. Expand each version for its details. HTML requires no script, server, network or external assets. JSON also includes sensitive metadata and excerpts of measurements. Do not archive project data in the skill.

## Five levels and research review

Read the document index, section names, paragraph numbers, sentence observations and proposed claim boundaries. Locations are one-based paragraph, sentence and clause numbers. Conjunctions and semicolons supply approximate boundaries. Check each proposition against its cited source and adjacent qualifications. Use the original for complex sentences and formula layout.

Contribution cues locate passages for further reading. Absence of a keyword is not evidence of a missing contribution. Ask what the result adds relative to prior studies, why the sample and measures fit the question, which specifications explain differences, and what uncertainty remains. Link each answer to an author-supplied source, design decision or result. Leave unsupported explanations open.

For economics, inspect the flagged changes against the relevant model and table. Check fixed-effect dimensions, coefficient signs, denominators, percent versus points, log transformations, p-values, standard errors and clustering. Distinguish mediation from moderation and gradual interactions from discrete thresholds. Verify bootstrap units, counts and intervals. Check whether the identification design supports causal claims. These lexical checks neither estimate models nor verify calculations.

## Retention and regression

Each version after the first has comparisons with the first and previous drafts. Baseline review catches cumulative drift. Inspect changes to values, supporting citations, economic terms, word windows, scope and lost qualification cues. Restore the best supported wording if a revision loses information.

- Jaccard uses sets of case-folded words. Five-word retention counts repeated contiguous sequences within blank-line paragraphs.
- Levenshtein counts Unicode character edits. Pairwise TF-IDF cosine uses word counts and smoothed inverse document frequency over the two drafts.
- Sentence, paragraph, citation and number retention measure exact multiset overlap relative to the earlier version. Missing denominators yield null. Numeric retention can be complete when units or groups change.
- None of these measures predicts a detector score or proves fidelity.

Stop automatic passes when stop_automatic_revision is true. Resolve flagged evidence, duplicated drafts or mismatched reports first. Use --goal score-only for a request without an editorial objective. Stop if there is no concrete writing issue even when no flag fired. Always allow read-only analysis and independent corrections requested by the author.

## Report evidence

Manually transcribe each report using the offline guide. Preserve displayed labels, character counts and highlighted passage locations if supplied. Use an explicit unknown for hidden versions. This intentionally limits comparisons. Never guess a model from an interface logo.

~~~json
{
  "provider": "ZeroGPT", "metric": "displayed percentage", "labels": {"AI GPT*": 100},
  "revision": "original.txt", "source": "native", "status": "confirmed",
  "date": "2026-01-02", "model": "unknown", "mode": "standard", "language": "en",
  "scope": "first 10000 characters", "coverage": "excerpt", "start": 0, "end": 10000,
  "checked_characters": 10000, "checked_words": 1500, "truncated": false,
  "evidence": "user screenshot"
}
~~~

- ZeroGPT uses displayed percentage. Do not assume the aggregation formula. GPTZero uses document classification with Human, Mixed and AI. Turnitin uses ai writing or similarity separately. Keep masked values as "*%". T-Checker uses displayed distribution. Third-party estimates are separate indirect records.
- Use zero-based character offsets with an exclusive end after UTF-8 BOM removal and newline normalisation. Supply sha256 for those exact UTF-8 bytes if available. Use the actual draft filename as revision. Local linkage is checked only when a hash is provided. Never claim a hash authenticates an external submission.
- Compare only consistent scopes. A twofold difference in checked word counts prompts review as a local precaution. Check smaller discrepancies manually too. Display counts count label ceilings across reports, not necessarily comparable runs. Repeat groups require matching hashes, metadata, word counts, labels and explicit excerpt offsets. Inspect indices (zero-based), mean, population SD and counts. Fewer than three observations are marked small. Treat sparse results as descriptive only.
- Set origin to declared_human only when supplied by the author. Inspect real drafts and writing history, report uncertainty and consider independent evidence. A high result alone cannot establish an error or misconduct. Never pool vendor benchmarks with results from different tasks or populations.
