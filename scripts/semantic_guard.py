"""Local comparisons of explicit English claims. Flags are prompts for review."""
import re
from collections import Counter

CITE = re.compile(r"\([^()\n]*?\b(?:19|20)\d{2}[a-z]?[^()\n]*\)|\\cite\w*\{[^}]+\}|\[\d+(?:[ ,–-]+\d+)*\]")
NUMBER = r"[+\-−]?(?:\d+(?:[.,]\d+)*|\.\d+)"
RULES = {
    "comparison": r"<=|>=|!=|[<>=≤≥≠≈]|\\(?:leq?|geq?|ne[q]?)\b",
    "groups": r"\b(?:group|arm|cohort|model|sample|treatment|class|region)\s+[a-z0-9_-]+",
    "units": r"%|\b(?:percentage points?|percent|points?|kg|mg|g|km|hours?|days?|years?|usd|eur|yuan|per capita|per resident)\b",
    "hypotheses": r"\bH\d+[a-z]?\b",
    "scope": r"\b(?:local|regional|national|provincial|global|urban|rural|annual|monthly|baseline|adjusted|unadjusted)\b",
    "interval": r"(?:CI|confidence interval)\s*[:=]?\s*[\[(]?[^;\n]{0,10}?" + NUMBER + r"\s*(?:,|to|–)\s*" + NUMBER,
    "formula": r"\$[^$\n]+\$|\\\(.+?\\\)|\\\[.+?\\\]|\\begin\{equation\*?\}.+?\\end\{equation\*?\}",
    "polarity": r"\b(?:not|never|no|significant|insignificant|non-significant|supported|rejected|unchanged)\b",
    "interpretation": r"\b(?:caus\w*|associat\w*|mediat\w*|moderat\w*|correlat\w*|positive|negative|higher|lower|increased|decreased|may|might|could)\b",
}


def sentences(text):
    return re.split(r"(?<!et al\.)(?<!\b[A-Z]\.)(?<=[.!?])\s+(?=[A-Z])|\n{2,}", text.strip())


def links(text, pattern):
    pairs = []
    for sentence in sentences(text):
        for clause in re.split(r";|\bwhereas\b|\bwhile\b", sentence):
            for match in pattern.finditer(clause):
                left = re.findall(r"\w+", clause[:match.start()].casefold())[-5:]
                right = re.findall(r"\w+", clause[match.end():].casefold())[:3]
                pairs.append((match.group(), tuple(left), tuple(right)))
    return Counter(pairs)


def risks(old, new):
    flags = []
    for name, pattern in RULES.items():
        options = re.S if name == "formula" else re.I
        if re.findall(pattern, old, options) != re.findall(pattern, new, options):
            flags.append(name)
    for name, pattern in (("citation_context", CITE), ("value_context", re.compile(NUMBER))):
        if Counter(pattern.findall(old)) == Counter(pattern.findall(new)) and links(old, pattern) != links(new, pattern):
            flags.append(name)
    return flags
