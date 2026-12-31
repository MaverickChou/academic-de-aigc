# Manuscript review

Use only the modules relevant to the request. For a full review, prepare the source notes, compare local edits and check the assembled paper. For an audit, report concerns without writing a revision. Keep working notes private and ephemeral unless the user wants a reusable project record.

## 1. Author voice

Use only samples the author identifies as their own. Match language, genre and section. Observe spelling, pronouns, preferred technical terms, how the author introduces a comparison and where qualifications appear. Distinguish repeated preferences from a single example. Exclude quotations, co-authored passages of uncertain origin and machine rewrites from the sample. If no sample is available, retain the current draft's register and avoid inferring personal traits. Never copy distinctive sentences or introduce errors. A course or journal requirement takes priority over a preference.

## 2. Meaning review

For each altered claim compare who says what about which population, when, against which baseline, in which model and with what uncertainty. Verify direction, units, denominators, confidence intervals, negation, source and strength separately. A shift from "no evidence of a difference" to "no difference" needs correction. Compare paired values even if every number survives. A change from 3% to 5% in group A and the reverse in B can pass a document-wide count. Check the local context manually.

## 3. Project knowledge

Build a compact index from the supplied materials. For a short edit use only the entries it needs. For a reusable index keep a Markdown table in the user's private project when requested.

| ID | Definition and unit | Scope or comparison | Source locator | Linked claim or test | Status |
|---|---|---|---|---|---|
| M1 | Waiting time, minutes | Weekdays, clinic A | Methods, timing protocol | H1, Table 2 | Defined |
| H1 | Shorter waiting time | Follow-up vs baseline | Hypotheses, H1 | M1, Table 2 | Result unverified |

Index aliases, measures, hypotheses, equations, model controls, evidence and caveats. Link each result to a source location. Distinguish proposed, measured and inferred quantities. If a table conflicts with the prose, record both readings and flag the conflict. Recheck entries when source files change. Never store this index in the skill.

## 4. Candidate selection

Use the original as the baseline. For a genuine issue consider a minimal repair, a change in argument order or a shorter explanation as needed. Apply the existing Compare and select procedure. Reject any breach of protected material, meaning or scope before weighing clarity, coherence and voice. Keep the original on a tie. Inspect flagged diffs in context. With supplied TXT alternatives, use the optional local command in SKILL.md. It cannot select the winner. If all alternatives fail, restore the original and identify the remaining problem.

## 5. Paragraph role

Infer purpose from content even under unconventional headings. A single paragraph can serve two roles.

| Role | Question before editing |
|---|---|
| Abstract | Does each headline finding match the population, specification and caveat in Results? |
| Introduction | Does the motivating comparison lead to the actual research question? |
| Literature | Which source supports each proposition, and do study designs permit the comparison? |
| Methods | Could a reader reconstruct the measure, sampling and timing from the supplied details? |
| Results | Which estimate changes when the comparator, sample or controls change? |
| Discussion | Which explanations are plausible, and which did the analysis test? |
| Conclusion | Does the recommendation stay within the evidence and acknowledge limitations? |
| Reflection | Is the experience and interpretation the author's own? |

## 6. Across paragraphs

Trace question to hypothesis, measure, test, result, interpretation and abstract. Check that references to "this result" still resolve after reordering. Distinguish necessary recaps from repetition. Compare definitions and time windows across sections. Check that a subgroup finding has not become a population claim. For example, a weekday-only sample cannot establish a weekend effect. Flag missing links by location. When only an excerpt is available, mark the unseen links unverified. Respect all frozen boundaries.

## 7. Revision history and recovery

For file revisions use a new private directory per round. Keep the original format intact. For TXT exports use revision_guard.py and record the source, selected candidate, reason, unresolved risks and previous round alongside the diff. An optional review_candidates.py report records input hashes, change locations, flags and a supplied selection and reason. For each consequential decision record the relevant passage and rationale. Never add notes to the clean manuscript. Recovery means copying the verified prior snapshot to a fresh filename. A TXT snapshot can recover text only. For Word or TeX projects retain the original document and its dependencies. Check the restored file against its source hash before use.

## 8. Discipline

Use the stated field and actual study design. Combine relevant checks for interdisciplinary work. Ask only when a distinction affects the edit.

- Economics and policy. Check the identifying comparison, price basis, elasticity versus level changes, percentage points, fixed effects and causal assumptions. Separate moderation, mediation and discrete thresholds.
- Management and social science. Keep constructs distinct from survey indicators, intention from behaviour and individual responses from organisational outcomes.
- Computing. Bind each score to its dataset split, metric direction, baseline, model version and evaluation conditions. Do not transfer validation results to test data.
- Health and natural science. Preserve exposure or dose, comparator, timing, endpoint, absolute versus relative risk and experimental unit.
- Humanities and qualitative work. Preserve the distinction between quotation, participant account, interpretation and counterreading. Retain page locators and attribution.
- For other fields derive conventions from supplied examples, the methods and any explicit style guide. Leave uncertain terminology in place.
