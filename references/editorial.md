# Editorial review and validation

Run from the skill directory with Python 3.9+. Input files are UTF-8 English plain text. Output is JSON on stdout and contains manuscript passages. Keep it private.

~~~sh
python scripts/editorial.py draft.txt --genre coursework --term "real income" --term "nominal income"
python scripts/editorial.py original.txt revised.txt final.txt --genre journal
python -m unittest discover -s tests
~~~

## 1. Select the genre

Use the assignment or venue supplied by the author first. Override automatic hints with --genre. The automatic check reads the opening 500 characters. An unknown result leaves conventions open.

| Mode | Editorial question |
|---|---|
| coursework | Does the argument answer the assignment within its length limit? |
| journal | Which evidence changes what readers know about the question? |
| literature | Which designs or populations explain disagreement? |
| thesis | Do the definitions survive across chapters? |
| policy | Who can act on the evidence and under what conditions? |
| reflection | Which choices and experiences did the author actually report? |

## 2. Check the selection

Use blank lines between paragraphs and separate headings. Inspect excluded kinds and one-based source lines. Titles, standalone hypotheses, keyword lines, headings, supported display blocks, bibliographies and a possible unfinished ending are separated. Confirm unnumbered headings, equations, wrapped lines and terminal fragments visually. Plain text loses formatting. For rich formats check the original styles and fields. Compare like sections even when excerpt lengths agree.

## 3. Verify recurring terms

Use --term once per technical expression. Counts are case insensitive with word boundaries, grouped by starting line. For each decline check definitions, abbreviations, units and pronoun references. Keep an exact repeated label when it identifies the same construct. Distinguish nominal from real quantities. Inspect substitutions even if the counts agree.

## 4. Trace the argument

Follow paragraph roles from question through evidence to interpretation. If an interpretation lacks an explicit link, inspect nearby paragraphs and tables. Distinguish examples from observed outcomes. Leave unsupported steps open. A cue can match several roles or none.

## 5. Compare literature

Inspect each cited claim in its original context. Treat agreement, disagreement, extension, measurement, population, identification and gap cues as hypotheses to verify. A shared citation or contrastive conjunction does not establish a relationship. Keep different samples and designs visible.

## 6. Map qualifications

Trace statistical, measurement, identification, external validity, alternative explanation and data limitations to the claims they qualify. Preserve a necessary local qualification even when another section repeats it. Remove redundant wording only when the affected claim keeps the same scope and strength.

## 7. Trace decisions

For each candidate decision read the supplied passage and cited evidence. Verify the choice, author rationale and consequence separately. A purpose word is only a cue. Do not supply a missing motive. Record missing evidence privately when requested.

## 8. Inspect substantive changes

Changes compare adjacent files in input order. Inspect section, role, citation, relationship, qualification and decision changes. A critical difference in numbers, terms, units, polarity or protected blocks requires verification. Confirm actual group, sign, denominator, timing and attribution even when the fields match. Use history.py for cumulative review. Two consecutive changes with no detected shift prompt confirmation of a remaining editorial objective. This heuristic cannot prove semantic equivalence.

## 9. Validate rules

Run the synthetic regression suite after changes. Check excluded lines, mixed headings, citations, threshold language, retained terms, changed estimates and repeated drafts. For additional author-approved samples record genre, section coverage and expected exclusions privately. Compare parser output against manual annotations. Do not derive style quotas from detector labels or publish private examples.

## 10. Apply the same policy everywhere

Information covers descriptive counts and cues. Review indicates contextual questions. Critical flags call for checking protected evidence before accepting edits. Unchanged originals remain valid candidates. Legacy ai_tells keys support existing integrations. These fields carry no authorship interpretation. Optional Ollama edits process single-line paragraphs with adjacent context and skip wrapped blocks. Only use a destination authorised for the material. Check the output against the source. For apply-text DOCX workflows supply one block per editable paragraph and verify the mapping before accepting the copy.
