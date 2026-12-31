"""Compare UTF-8 drafts locally. Flags require human review, never a score."""
import argparse
import difflib
import hashlib
import json
import re
from pathlib import Path


PATTERNS = {
    "values": r"[+\-−]?\d+(?:[.,]\d+)*(?:\s?%|\s+percentage points?|\s+points?)?",
    "references": r"\\(?:cite\w*|ref)\{[^}]+\}|\[[\d, –-]+\]|\([^()]*\b(?:19|20)\d{2}[a-z]?[^()]*\)|\b(?:table|figure|H)\s*\d+\b",
    "uncertainty": r"\b(?:no|not|never|without|may|might|could|insignificant|significant|inconclusive|unlikely)\b",
    "claim": r"\b(?:caus\w*|associat\w*|correlat\w*|attribut\w*|mediat\w*|moderat\w*|threshold\w*|lead[s]? to|led to|effect[s]?)\b",
    "direction": r"\b(?:positive|negative|increas\w*|decreas\w*|higher|lower|rise|fall|rose|fell)\b",
}


def observe(text, terms):
    signals = {key: re.findall(pattern, text, re.I) for key, pattern in PATTERNS.items()}
    signals["terms"] = [text.count(t) for t in terms]
    return signals


def compare(before, after, terms):
    a, b = [re.split(r"\n[ \t]*\n+", s.strip()) for s in (before, after)]
    changes = []
    for op, i, j, k, end in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        left, right = (observe("\n\n".join(block), terms) for block in (a[i:j], b[k:end]))
        changes.append({"operation": op, "before": list(range(i+1, j+1)),
                        "after": list(range(k+1, end+1)),
                        "review": [key for key in left if left[key] != right[key]]})
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="Original, then alternatives")
    parser.add_argument("--keep", action="append", default=[], help="Exact substring, repeatable")
    parser.add_argument("--selected", type=int, help="Human choice, 0 for original")
    parser.add_argument("--reason", help="Private rationale for the choice")
    parser.add_argument("--out", type=Path, help="New private JSON file, defaults to stdout")
    args = parser.parse_args()
    if len(args.files) < 2 or any(not term.strip() for term in args.keep):
        parser.error("Supply the original and at least one alternative. Terms must be nonempty.")
    if (args.selected is not None) != (args.reason is not None) or (
        args.selected is not None and (not 0 <= args.selected < len(args.files) or not args.reason.strip())
    ):
        parser.error("Provide a valid --selected index and a nonempty --reason together.")
    report = {"files": [], "selected": args.selected, "reason": args.reason}
    seen = {}
    for index, path in enumerate(args.files):
        raw = path.read_bytes()
        text = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
        if not text.strip():
            parser.error("Empty input at index %d" % index)
        if index == 0:
            source = text
        report["files"].append({
            "index": index, "file": path.name, "sha256": hashlib.sha256(raw).hexdigest(),
            "duplicate_of": seen.get(text), "changes": compare(source, text, args.keep)
        })
        seen.setdefault(text, index)
    payload = json.dumps(report, indent=2, ensure_ascii=True)
    if args.out:
        with args.out.open("x", encoding="utf-8") as handle:
            handle.write(payload + "\n")
    else:
        print(payload)


if __name__ == "__main__":
    main()
