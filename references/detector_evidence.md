# Reading detector reports

## Establish provenance

Record provider, displayed product, model/version if shown, date, source file, actual selection, mode, language, checked word count, truncation and labels. Mark unknown fields unknown. Separate native reports from third-party estimates. A list of logos or an estimated panel does not establish independent scans. Keep a screenshot's exact labels. Ask for the minimum missing evidence if the distinction matters.

## Interpret GPTZero within its documented scope

[Adam et al., GPTZero: Robust Detection of LLM-Generated Texts, sections 3 and 7](https://arxiv.org/abs/2602.13042) describes a supervised hierarchical classifier with document and sentence objectives. Its top classes are Human, Mixed and AI. Its AI subclasses include generated, polished and paraphrased text. An AI score alone does not identify a subclass. The paper describes training with rewritten examples and post-processing of document predictions. The deployed model on a given date may differ.

[Official result guide](https://support.gptzero.me/articles/4965048546-how-do-i-interpret-a-gptzero-result) explains confidence for the entire submitted text. Do not count highlighted sentences to reconstruct the score or combine separate scores into a whole-document probability. [Official metric update](https://support.gptzero.me/articles/9585228410) supersedes older descriptions of perplexity and burstiness. No sentence-length quota or vocabulary list follows from this evidence.

[Independent small essay study](https://arxiv.org/abs/2506.23517) observed false positives. Its short samples and earlier test period cannot establish an error rate for another population or release. Never infer misconduct from a score. Do not transfer GPTZero semantics to Turnitin, ZeroGPT or an aggregator.

## Evaluate demonstrations and successive drafts

- Trace each result to its input, editing tool or combination of tools, output and scanned selection. Mark an unknown sequence explicitly. If a demonstration switches from a skill to another agent, keep their results separate. A bundled workflow cannot isolate the contribution of its glossary, prompt or model settings.
- Check whether the result belongs to the text on screen. Record a pending-update notice as uncertainty unless resolved. Distinguish what the presenter says from what the interface shows. Multiple demonstrations from one source do not establish independent replication.
- Keep similarity and AI indicators in separate fields. Preserve a masked result such as `*%` literally and use only ranges documented for that report. Never enter a hidden value as zero. An abstract scan cannot validate a full paper, and a short example on a different model version cannot predict a longer submission's score.

## Compare reports offline

Run python scripts/report_scope.py A.txt B.txt --first 62,18,20 --second 65,15,20 for reported percentages in Human,Mixed,AI order only when those three labels are present. Omit both triples for text comparison alone. Supply exact UTF-8 excerpts if available. The command normalises line endings and BOM, reads no network data and prints no manuscript text. Hashes identify local input only. A local word count cannot verify a site's tokenisation or truncation.

Equal displayed AI values can coexist with changes in the other labels. Rounded display values could also hide small differences. Neither observation establishes why a detector returned its score. Distinguish different sections from before/after revisions of the same section. Compare only with matched provider, model, mode and boundaries. If the same passage is not confirmed, describe the readings separately. Keep filenames and reports private. Never infer an external scan from a local audit.

## ZeroGPT and independent evidence

Use the [history guide](history.md) for multi-report analysis. [DeepAnalyse](https://www.zerogpt.com/deep-analyse) describes multiple stages and sentence highlighting without disclosing the full aggregation logic. Separate the [vendor benchmark](https://www.zerogpt.com/detection-accuracy) from a single displayed percentage. No formula follows from these summaries.

[Rehabilitation articles](https://link.springer.com/article/10.1007/s40979-024-00155-6) illustrate that rewritten material can still be flagged. [Student writing](https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2024.1374889/full) illustrates why edit distance cannot predict an individual result. [Ophthalmology introductions](https://pmc.ncbi.nlm.nih.gov/articles/PMC12499719/) illustrate overlap in observed scores. Keep model date, genre and sample selection attached to each claim.
