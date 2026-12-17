# Reference management

## Search and select

1. Identify the research question, constructs, population, design, outcomes and original hypotheses. Respect an explicit discussion-only or offline request. Preserve the original hypotheses even if results are known.
2. Build searches from synonyms and spelling variants. Search competing explanations, null findings and contradictions. Combine foundational theory, scale development, recent reviews and relevant empirical work. Apply user-specified dates, databases or quotas only. Record search dates, queries, sources, screening decisions and limitations when reproducibility matters.
3. Verify bibliographic identity against the version of record and DOI registry. Compare full title, author list and order, journal or publisher, dates, volume, issue, pages or article number and DOI. Distinguish online-first, final issue, preprint, translated edition and correction. Prefer the version actually consulted. Keep meaningful differences visible. Never invent a missing DOI. For a book or report without one, use publisher or library records and edition identifiers.
4. Check notices on the publisher site and Crossmark where available. Review both incoming and outgoing updates. A retraction, withdrawal or expression of concern needs explicit handling. Avoid using retracted findings as support. Read corrections before citing. Empty registry results cannot establish a clean status. Check indexing claims with the relevant official source list, ISSN, collection and coverage year. Leave unconfirmed rankings or indexing unspecified.
5. Use lawful full text, institutional access or an authorised repository. For each substantive claim check the actual population, measures, design, direction, uncertainty and limitations. Distinguish association from causation and absence of evidence from evidence of no effect. Read cited originals where possible. Use explicit secondary citation when necessary. Synthesise by research question and explain conflicting results in context.

## Evidence ledger

Assign evidence per claim. Use A for checked metadata plus a relevant passage in the original work, B for checked metadata plus an abstract explicitly supporting the limited claim, C for verified metadata only and D for unresolved identity or conflict. Only A supports direct quotations or details beyond the abstract. B permits a bounded paraphrase. C and D stay out of substantive claims. Record adverse notices separately regardless of grade.

Suggested fields: citation key, claim, source version, DOI or stable link, verification date, evidence grade, page/section/table, short paraphrase, context, limitations, notice status and action. Distinguish unavailable access from an unsuccessful search. Keep evidence notes separate from publishable prose.

## Utilities

Run with Python 3.9+ from the skill directory. Standard library only. Outputs are JSON on stdout. Store any reports in the project. The online commands send only the chosen query or DOI to Crossref. Do not include unpublished passages or identifying information in queries. Use local checks when external disclosure is restricted.

```sh
python scripts/reference_check.py search "workplace learning job mobility" --limit 5
python scripts/reference_check.py verify 10.1038/171737a0 --first-author Watson --year 1953
python scripts/reference_check.py batch "/path/to/sources.csv"
python scripts/citation_check.py "/path/to/inventory.json"
```

Search results are candidates. Verify accepts optional --title, --first-author (surname or group), --year and --source. Batch takes UTF-8 CSV with header doi,title,first_author,year,source. Only doi is required. For each duplicate DOI inspect all supplied rows. Check dates manually where registry and issue years differ. Review notice_count and notices (up to 20), updates and relations. A failed lookup or missing notice check remains unresolved. Check other registries such as DataCite when appropriate.

For the offline audit, extract the manuscript's narrative and parenthetical citations, including captions, tables and notes. Independently inventory reference entries. Use exact stable keys on both sides, including year suffixes. Resolve ambiguous author mappings by hand. Exclude legitimate in-text-only sources such as personal communications. Example schema with fictional keys:

```json
{"citations":["sample-a","sample-a","sample-b"],"references":[{"id":"sample-a","title":"Example title"},{"id":"unused"}]}
```

This flags sample-b as missing and unused as uncited. Optional doi and title enable duplicate detection. The utility checks a prepared inventory, not raw manuscript prose. Confirm every flag against the original, especially translations, versions and same-title publications. Never merge records solely on title similarity. Recheck both directions after edits and report coverage, discrepancies and outstanding checks.

[Crossref API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) · [Update records](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/) · [Crossmark](https://www.crossref.org/services/crossmark/)
