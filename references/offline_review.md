# Offline review in v1.7.0

Run from the skill root with Python 3.9+ and UTF-8 text exports. Use blank lines between paragraphs. Keep inputs and reports in the private project. Manuscript and candidate commands use stdout unless --out names a new file in an existing directory. For read-only tasks skip persistent records.

## Voice and provenance

~~~sh
python scripts/manuscript.py profile --sample essay.txt --preferences preferences.json
python scripts/manuscript.py record draft.txt --action ai-edit --note "Edited the abstract" --out event.json
python scripts/manuscript.py record results.txt --action analysis --note "Checked estimates" --previous event.json --out next.json
~~~

Repeat --sample only for examples the author identifies as their own. Put confirmed preferences in a JSON object such as {"language":"British English","discipline":"Economics"}. Selected pronoun and spelling counts are observations, separate from preferences. With no samples the status is no_samples. Do not infer identity.

Record real actions only with permission to retain them. Actions include author, analysis, source, ai-edit and review. UTC records the time of entry. Hashes can be compared with retained originals and preceding records. They cannot authenticate past events or authorship. Never invent missing history. Keep source snapshots for recovery.

## Document, paragraph and sentence review

~~~sh
python scripts/manuscript.py review paper.txt --knowledge facts.json
~~~

Use standalone Markdown, numbered or common English headings. Inspect numbered lists for mistaken headings. Check sentence boundaries near abbreviations and equations. Review citations in context. Use a JSON list of exact strings in named sections. Add rows for hypotheses, equations, model definitions, findings and limitations.

~~~json
[
  {"id":"measure","source":"Methods, item 2","literal":"waiting time","sections":["Methods","Results"]},
  {"id":"estimate","source":"Table 2, row A","literal":"4.5 minutes","sections":["Abstract","Results"]}
]
~~~

Copy section names including numbering from the report. Matching is case sensitive. Present means the string occurred, check means missing in a recognised section, unseen means the section was not located. Verify interpretation and source support independently.

## Meaning and candidate selection

~~~sh
python scripts/aigc_audit.py verify original.txt candidate.txt --json
python scripts/review_candidates.py original.txt a.txt b.txt --min-distinct 2
~~~

Read delta.semantic_review and each changed block's semantic_review alongside protected-token checks. Flags cover comparisons, explicit groups, units, scope, selected intervals, hypotheses, delimited TeX equations, polarity and claim words. Word windows around preserved numbers and citations can reveal reassignment. Nearby edits may be harmless and distant changes may go undetected. Inspect the actual difference. The optional minimum counts distinct alternatives after BOM and newline normalisation. It cannot determine independence or quality.

## Detector records

Transcribe a supplied screenshot locally into JSON. Leave unknowns absent. Record exact labels and retain warnings in a warning field. Separate document classification, sentence highlights and similarity. Use native only for the provider's own report. An estimated panel belongs to its actual source. Use confirmed only when the result can be tied to the text, including user confirmation. Preserve pending updates as pending when unresolved.

~~~json
{
  "provider":"GPTZero","model":"example-version","mode":"standard","language":"en",
  "metric":"document classification","revision":"A","date":"2026-01-02",
  "source":"native","evidence":"user screenshot","status":"confirmed",
  "scope":"abstract only","coverage":"excerpt","checked_words":190,
  "truncated":false,"labels":{"AI":35,"Human":45,"Mixed":20}
}
~~~

~~~sh
python scripts/detector_report.py a.json b.json
~~~

For three or more records and provider-specific fields see [History](history.md). One report returns concerns. Two also compare provider, model, mode, language, metric, scope, coverage and label names. Use coverage full or excerpt. Give the same scope only to matched boundaries. A matched excerpt supports only an excerpt comparison. Truncation, a warning, missing provenance or masked values block automatic comparison. Enter percentages as numbers from 0 to 100 or the string "*%". This offline tool cannot authenticate reports. Use report_scope.py for local excerpt hashes.
