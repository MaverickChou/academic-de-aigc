"""Compare ordered TXT drafts and flag changes that merit editorial review."""
from collections import Counter
from copy import deepcopy
import hashlib
import math
import re

if __package__:
    from .editorial import review as inspect_draft, delta
    from .semantic_guard import CITE, NUMBER, sentences
    from .review_candidates import compare
    from .manuscript import analyse, blocks
else:
    from editorial import review as inspect_draft, delta
    from semantic_guard import CITE, NUMBER, sentences
    from review_candidates import compare
    from manuscript import analyse, blocks

ECON = {
    "fixed_effects": r"\b(?:province|firm|country|time|year|individual|two-way|fixed) effects?\b|\b\w+ fixed effects?\b",
    "coefficient": r"\b(?:coefficient|estimate|beta)s?\b|β",
    "p_value": r"\bp\s*(?:[<>=≤≥]=?)\s*" + NUMBER,
    "errors": r"\b(?:robust|cluster\w*|standard errors?)\b",
    "mechanism": r"\b(?:mediat\w*|moderat\w*|interact\w*|thresholds?|indirect|direct)\b",
    "resampling": r"\b(?:bootstrap\w*|resampl\w*|confidence intervals?|CI)\b",
    "scale": r"\b(?:log\w*|ln|points?|percent|elasticit\w*|levels?)\b|%",
    "identification": r"\b(?:endogen\w*|instrumental|caus\w*|associat\w*|correlat\w*)\b",
}
CUES = {
    "sample_choice": r"\b(sample|period|dataset|selected|excluded)\b",
    "measure_choice": r"\b(proxy|measure|outcome|indicator|variable)s?\b",
    "comparison": r"\b(baseline|compared|specification|control|relative|model)s?\b",
    "limitations": r"\b(limitations?|caveats?|cannot|uncertain|bias|restricted)\b",
    "interpretation": r"\b(explain|suggest|interpret|imply|implies|because|may|might)\w*\b",
}


def words(text):
    return re.findall(r"\w+(?:['’-]\w+)*", text.casefold())


def grams(text):
    counts = Counter()
    for p in re.split(r"\n\s*\n", text):
        w = words(p)
        counts.update(zip(*(w[i:] for i in range(5))))
    return counts


def retention(old, new):
    a, b = Counter(old), Counter(new)
    return sum((a & b).values()) / sum(a.values()) if a else None


def distance(a, b):
    """Bit-parallel Levenshtein distance in Unicode code points."""
    if len(a) > len(b):
        a, b = b, a
    if not a:
        return len(b)
    masks = {}
    for i, char in enumerate(a):
        masks[char] = masks.get(char, 0) | (1 << i)
    score = len(a)
    last = 1 << (score - 1)
    positive, negative = -1, 0
    for char in b:
        hits = masks.get(char, 0) | negative
        diagonal = (((hits & positive) + positive) ^ positive) | hits
        up = negative | ~(diagonal | positive)
        down = positive & diagonal
        score += bool(up & last) - bool(down & last)
        up = (up << 1) | 1
        positive = (down << 1) | ~(diagonal | up)
        negative = up & diagonal
    return score


def metrics(old, new):
    x, y = Counter(words(old)), Counter(words(new))
    union = x.keys() | y.keys()
    def vector(counts):
        return {w: n * (1 if w in x and w in y else 1 + math.log(1.5))
                for w, n in counts.items()}
    a, b = vector(x), vector(y)
    norm = math.sqrt(sum(i*i for i in a.values()) * sum(i*i for i in b.values()))
    paras = lambda t: re.split(r"\n\s*\n", t.strip())
    return dict(jaccard=len(x.keys() & y.keys()) / len(union) if union else None,
                five_word_retention=retention(grams(old), grams(new)),
                levenshtein=distance(old, new),
                tfidf_cosine=sum(v*b.get(k, 0) for k, v in a.items()) / norm if norm else None,
                sentences=retention(sentences(old), sentences(new)),
                paragraphs=retention(paras(old), paras(new)),
                citations=retention(CITE.findall(old), CITE.findall(new)),
                numbers=retention(re.findall(NUMBER, old), re.findall(NUMBER, new)))


def signals(clause, patterns):
    return {k: re.findall(pattern, clause, re.I) for k, pattern in patterns.items()
            if re.search(pattern, clause, re.I)}


def outline(text):
    summary = analyse(text, [])
    rows = []
    cues = {k: [] for k in CUES}
    for paragraph, raw in zip(summary["paragraphs"], (b for _, b in blocks(text) if b)):
        for i, sent in enumerate(sentences(raw), 1):
            parts = re.split(r";\s*|\s+(?:whereas|while|but|although)\s+", sent)
            for j, clause in enumerate(parts, 1):
                loc = [paragraph["paragraph"], i, j]
                for key in signals(clause, CUES):
                    cues[key].append(loc)
                rows.append(dict(location=loc, section=paragraph["section"],
                                 citations=CITE.findall(clause), values=re.findall(NUMBER, clause),
                                 economics=signals(clause, ECON)))
    return dict(document=summary["document"], paragraphs=summary["paragraphs"],
                claims=rows, contribution_prompts=cues)


def regression(old, new):
    changes = compare(old, new, [])
    flags = sorted({f for c in changes for f in c["review"] + c["semantic_review"]})
    before, after = signals(old, ECON), signals(new, ECON)
    econ = [k for k in ECON if before.get(k) != after.get(k)]
    lost = [k for k, pattern in CUES.items() if re.search(pattern, old, re.I)
            and not re.search(pattern, new, re.I)]
    return dict(changed_blocks=len(changes), flags=flags, economic_changes=econ,
                missing_cues=lost, changes=changes, needs_review=bool(flags or econ or lost))


def history(names, texts, goal="editorial", reports=None):
    if not texts or len(names) != len(texts) or any(not t.strip() for t in texts):
        raise ValueError("Supply named, nonempty drafts")
    versions = []
    for i, text in enumerate(texts):
        item = dict(name=names[i], words=len(text.split()),
                    normalised_sha256=hashlib.sha256(text.encode()).hexdigest(), outline=outline(text))
        current = inspect_draft(text)
        if i:
            item["editorial_change"] = delta(texts[i-1], text, previous, current)
            item.update(vs_first=metrics(texts[0], text), vs_previous=metrics(texts[i-1], text),
                        regression=regression(texts[i-1], text), baseline_review=regression(texts[0], text))
        previous = current
        versions.append(item)
    reasons = []
    if len(versions) >= 3 and all(v["editorial_change"]["review_objective"] for v in versions[-2:]):
        reasons.append("confirm_unresolved_writing_issue")
    if len(versions) > 1 and versions[-1]["editorial_change"]["critical"]:
        reasons.append("check_protected_content")
    if goal == "score-only":
        reasons.append("no_editorial_objective")
    if len(versions) > 1:
        latest = versions[-1]
        if latest["regression"]["needs_review"] or latest["baseline_review"]["needs_review"]:
            reasons.append("resolve_evidence_flags")
        if texts[-1] in texts[:-1]:
            reasons.append("repeated_draft")
    if reports:
        reports = deepcopy(reports)
        for record, notes in zip(reports["records"], reports["evidence_notes"]):
            if not isinstance(record.get("sha256"), str):
                continue
            candidates = [t for name, t in zip(names, texts) if name == record.get("revision")]
            if len(candidates) != 1:
                notes.append("draft_not_uniquely_linked")
                continue
            text = candidates[0]
            if record.get("coverage") == "excerpt":
                start, end = record.get("start"), record.get("end")
                if type(start) != int or type(end) != int or not 0 <= start < end <= len(text):
                    notes.append("unverified_excerpt")
                    continue
                text = text[start:end]
            if hashlib.sha256(text.encode()).hexdigest() != record["sha256"].lower():
                notes.append("local_hash_mismatch")
        if any(set(n) & {"draft_not_uniquely_linked", "unverified_excerpt", "local_hash_mismatch"}
               for n in reports["evidence_notes"]):
            reasons.append("verify_report_link")
    if reports and (any(reports["concerns"]) or any(
            not row["comparable_as_reported"] for row in reports.get("vs_first", []))):
        reasons.append("reports_not_comparable")
    return dict(versions=versions, reports=reports, stop_automatic_revision=bool(reasons), reasons=reasons)
