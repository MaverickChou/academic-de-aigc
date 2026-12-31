# Reading detector reports

## Establish provenance

Record provider, displayed product, model/version if shown, date, source file, actual selection, mode, language, checked word count, truncation and labels. Mark unknown fields unknown. Separate native reports from third-party estimates. A list of logos or an estimated panel does not establish independent scans. Keep a screenshot's exact labels. Ask for the minimum missing evidence if the distinction matters.

## Interpret GPTZero within its documented scope

[Adam et al., GPTZero: Robust Detection of LLM-Generated Texts, sections 3 and 7](https://arxiv.org/abs/2602.13042) describes a supervised hierarchical classifier with document and sentence objectives. Its top classes are Human, Mixed and AI. Its AI subclasses include generated, polished and paraphrased text. An AI score alone does not identify a subclass. The paper describes training with rewritten examples and post-processing of document predictions. The deployed model on a given date may differ.

[Official result guide](https://support.gptzero.me/articles/4965048546-how-do-i-interpret-a-gptzero-result) explains confidence for the entire submitted text. Do not count highlighted sentences to reconstruct the score or combine separate scores into a whole-document probability. [Official metric update](https://support.gptzero.me/articles/9585228410) supersedes older descriptions of perplexity and burstiness. No sentence-length quota or vocabulary list follows from this evidence.

[Independent small essay study](https://arxiv.org/abs/2506.23517) observed false positives. Its short samples and earlier test period cannot establish an error rate for another population or release. Never infer misconduct from a score. Do not transfer GPTZero semantics to Turnitin, ZeroGPT or an aggregator.

## Compare reports offline

Run python scripts/report_scope.py A.txt B.txt --first 62,18,20 --second 65,15,20 for reported percentages in Human,Mixed,AI order only when those three labels are present. Omit both triples for text comparison alone. Supply exact UTF-8 excerpts if available. The command normalises line endings and BOM, reads no network data and prints no manuscript text. Hashes identify local input only. A local word count cannot verify a site's tokenisation or truncation.

Equal displayed AI values can coexist with changes in the other labels. Rounded display values could also hide small differences. Neither observation establishes why a detector returned its score. Distinguish different sections from before/after revisions of the same section. Compare only with matched provider, model, mode and boundaries. If the same passage is not confirmed, describe the readings separately. Keep filenames and reports private. Never infer an external scan from a local audit.
