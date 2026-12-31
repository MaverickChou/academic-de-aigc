"""Classify English text-export lines. Preserve source locations and exclusions."""
import re

SECTIONS = {
    "abstract", "introduction", "background", "literature review", "methods",
    "methodology", "data and methods", "results", "discussion", "conclusion",
    "conclusions", "limitations", "results and discussion", "hypotheses",
    "references", "bibliography", "works cited", "appendix", "research design",
    "data", "findings", "method", "materials and methods", "literature review and research hypothesis",
    "executive summary", "policy recommendations",
}
END = re.compile(r"""[.!?][\s"'’”)\]]*$""")
NUMBERED = re.compile(r"^\d+(?:\.\d+)*\.?\s+[A-Z]")
HYP = re.compile(r"^(?:H\d+[a-z]?|Hypothesis\s+\d+)\b", re.I)


def short_heading(line):
    tokens = line.split()
    return (2 <= len(tokens) <= 10 and line[0].isupper() and line[-1].isalpha()
            and all(t[0].isupper() or t in {"a", "an", "and", "the", "for", "to", "in",
                                             "of", "on", "or", "with", "from", "between"}
                    for t in tokens))


def heading(line):
    return (line.startswith("#") or line.casefold().rstrip(":") in SECTIONS
            or (NUMBERED.match(line) and not line.endswith(".")))


def parse(text):
    lines = text.splitlines()
    active = [(n, s.strip()) for n, s in enumerate(lines, 1) if s.strip()]
    rows = []
    section = "body"
    fence = None
    for i, (n, s) in enumerate(active):
        label = s.lstrip("# ").rstrip(":")
        plain = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", label).casefold()
        if fence:
            kind = "protected"
            if s.endswith(fence):
                fence = None
        elif section in {"references", "bibliography", "works cited"}:
            kind = "reference"
        elif s.startswith("\\begin{"):
            kind = "protected"
            end = s.split("}", 1)[0].replace("\\begin", "\\end") + "}"
            if end not in s:
                fence = end
        elif s.startswith(("~~~", "```", "$$", "\\[")):
            kind = "protected"
            delimiter = "\\]" if s.startswith("\\[") else s[:2] if s.startswith("$$") else s[:3]
            if not s[len(delimiter):].endswith(delimiter):
                fence = delimiter
        elif s.startswith(("|", ">", "$", "\\begin{")) or re.match(
                r"^(?:Table|Figure)\s+\d+[.:]|^[\wβγ_{}]+\s*=", s):
            kind = "protected"
        elif HYP.match(s):
            kind = "hypothesis"
        elif re.match(r"^key\s*words?\s*[:—]", s, re.I):
            kind = "keywords"
        elif i == 0 and len(active) > 1 and plain not in SECTIONS and (
                re.match(r"^(?:#+\s*)?(?:1\.?\s+)?Abstract\b", active[1][1], re.I)
                or s.startswith("# ") or (not END.search(s) and heading(active[1][1]))):
            kind = "title"
        elif heading(s) or (short_heading(s) and i+1 < len(active)
                            and active[i+1][0] > n+1 and (not i or active[i-1][0] < n-1)):
            section, kind = plain, "heading"
        elif i == len(active)-1 and not END.search(s):
            kind = "possible_fragment"
        else:
            kind = "prose"
        if kind == "prose" and rows and rows[-1]["kind"] == kind and rows[-1]["end"] == n-1:
            rows[-1]["text"] += " " + s
            rows[-1]["end"] = n
        else:
            rows.append(dict(line=n, end=n, kind=kind, section=section, text=s))
    if rows and rows[-1]["kind"] == "possible_fragment" and len(rows) > 1:
        # A wrapped paragraph can end midway through a sentence.
        prev = rows[-2]
        if prev["kind"] == "prose" and prev["end"] + 1 == rows[-1]["line"] and not END.search(prev["text"]):
            prev["kind"] = "possible_fragment"
    return rows


def body(rows):
    return [r for r in rows if r["kind"] == "prose"]
