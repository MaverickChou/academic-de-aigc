"""Offline, read-only editorial review of English TXT drafts."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

if __package__:
    from .document_structure import parse, body
    from .semantic_guard import CITE, NUMBER, sentences
else:
    from document_structure import parse, body
    from semantic_guard import CITE, NUMBER, sentences

GENRES = {
    "coursework": "Check the assignment question, evidence and space available.",
    "journal": "Check contribution, identification and uncertainty.",
    "literature": "Check competing accounts, designs and evidence gaps.",
    "thesis": "Trace definitions and claims across chapters.",
    "policy": "Check intended recipients, feasibility and generalisation.",
    "reflection": "Verify personal actions and decisions with the author.",
    "unknown": "Confirm the intended audience before imposing conventions.",
}
ROLES = {
    "motivation": r"aim|objective|purpose|question|motivated",
    "theory": r"theor\w+|predicts?|mechanism",
    "evidence": r"estimate\w*|found|observed|table|reported|results?",
    "alternative": r"instead|alternative|alternatively|competing",
    "interpretation": r"suggest\w*|implies|interpret\w*",
    "example": r"for example|for instance|illustrat\w*",
    "decision": r"(?:we|i|this study)\s+(?:chose|use[ds]?|selected|include[ds]?|exclude[ds]?|adopt\w*|restrict\w*)",
    "prediction": r"hypothes\w*|expect\w*",
}
LINKS = {
    "agreement": r"consistent with|agree\w*|similarly",
    "disagreement": r"in contrast|however|disagree\w*|contradict\w*",
    "extension": r"extend\w*|build\w* on",
    "measurement": r"proxy|measure\w*|index|indicator\w*",
    "population": r"sample\w*|population\w*|cohort\w*",
    "identification": r"identification|instrumental variables?|fixed effects",
    "gap": r"few studies|unclear|unexplored|little evidence",
}
LIMITS = {
    "statistical": r"confidence intervals?|insignificant|imprecise|standard errors?",
    "measurement": r"proxy|measurement error|misclassif\w*",
    "identification": r"confound\w*|causal\w*|endogen\w*|reverse caus\w*",
    "external": r"generali[sz]\w*|external validity|representative",
    "alternative": r"alternatively|may reflect|could reflect",
    "data": r"missing|imput\w*|interpolat\w*|unavailable",
}


def cues(text, rules):
    return [key for key, pattern in rules.items()
            if re.search(r"\b(?:" + pattern + r")\b", text, re.I)]


def genre(text):
    for name, pattern in [
        ("reflection", "reflective journal|personal reflection"),
        ("thesis", "dissertation|thesis|chapter 1"),
        ("policy", "policy brief|policy memo"),
        ("coursework", "coursework|course report|assignment"),
        ("literature", "systematic review|scoping review|meta-analysis"),
        ("journal", "journal article|submitted to")]:
        if cues(text, {name: pattern}):
            return name
    return "unknown"


def review(text, mode="auto", terms=()):
    rows = parse(text)
    selected = genre(text[:500]) if mode == "auto" else mode
    findings, checks, decisions = [], [], []
    for r in body(rows):
        s, line = r["text"], r["line"]
        cites = CITE.findall(s)
        roles = cues(s, ROLES)
        if cites:
            roles.append("literature")
        limits = cues(s, LIMITS)
        if limits:
            roles.append("qualification")
        findings.append(dict(line=line, section=r["section"], roles=roles,
                             citations=cites, relation_cues=cues(s, LINKS) if cites else [],
                             qualification_cues=limits))
        if "interpretation" in roles and "evidence" not in roles and not cites:
            checks.append([line, "Locate supporting evidence here or in nearby paragraphs."])
        if len(cites) > 1 and not cues(s, LINKS):
            checks.append([line, "Check how the cited studies relate."])
        for sentence in sentences(s):
            if cues(sentence, {"decision": ROLES["decision"]}):
                explicit = bool(re.search(r"\b(because|since|to|given|due to)\b", sentence, re.I))
                decisions.append(dict(line=line, passage=sentence, rationale_cue=explicit,
                                      sources=CITE.findall(sentence)))
                if not explicit:
                    checks.append([line, "Check the author's rationale in context."])
    for prev, curr in zip(findings, findings[1:]):
        if prev["section"] != curr["section"]:
            continue
        if prev["citations"] and curr["citations"] and not curr["relation_cues"]:
            checks.append([curr["line"], "Compare populations, measures and findings with the preceding study."])
        if prev["qualification_cues"] and prev["qualification_cues"] == curr["qualification_cues"]:
            checks.append([curr["line"], "Check whether the repeated limitation qualifies a different claim."])
    glossary = {}
    for term in terms:
        rx = re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)", re.I)
        glossary[term] = {r["line"]: len(rx.findall(r["text"])) for r in body(rows)
                          if rx.search(r["text"])}
    excluded = [{k: r[k] for k in ("line", "end", "kind")} for r in rows if r["kind"] != "prose"]
    return dict(genre=selected, focus=GENRES[selected], excluded=excluded,
                paragraphs=findings, decisions=decisions, terms=glossary,
                review=checks, critical=[], information="Lexical cues require human interpretation.")


def delta(old, new, before, after):
    changed = []
    for key in ("section", "roles", "citations", "relation_cues", "qualification_cues"):
        if [p[key] for p in before["paragraphs"]] != [p[key] for p in after["paragraphs"]]:
            changed.append(key)
    if [d["passage"] for d in before["decisions"]] != [d["passage"] for d in after["decisions"]]:
        changed.append("decision_wording")
    critical = []
    for name, rx in (("units_or_polarity", re.compile(r"%|\b(?:per|points?|percent|not|no|never|may|might|could|negative|positive|causal|insignificant|significant)\b", re.I)),
                     ("numbers", re.compile(NUMBER)), ("citations", CITE)):
        if Counter(rx.findall(old)) != Counter(rx.findall(new)):
            critical.append(name)
    for term, hits in before["terms"].items():
        if sum(hits.values()) > sum(after["terms"][term].values()):
            critical.append("check_term " + term)
    def protected(text):
        return [r["text"] for r in parse(text) if r["kind"] in {"hypothesis", "protected", "reference"}]
    if protected(old) != protected(new):
        critical.append("protected_blocks")
    def layout(text):
        return [(r["kind"], r["section"]) for r in parse(text)]
    if layout(old) != layout(new):
        changed.append("structure")
    return dict(changed_cues=changed, critical=critical, identical=old == new,
                review_objective=old != new and not changed and not critical)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--genre", choices=["auto", *GENRES], default="auto")
    parser.add_argument("--term", action="append", default=[])
    args = parser.parse_args()
    drafts = [p.read_text(encoding="utf-8-sig") for p in args.files]
    reports = [review(t, args.genre, args.term) for t in drafts]
    changes = [delta(drafts[i-1], drafts[i], reports[i-1], reports[i]) for i in range(1, len(drafts))]
    print(json.dumps(dict(files=[p.name for p in args.files], reports=reports, changes=changes,
                          pause_for_objective=len(changes) >= 2 and
                          all(c["review_objective"] for c in changes[-2:])), indent=2))


if __name__ == "__main__":
    main()
