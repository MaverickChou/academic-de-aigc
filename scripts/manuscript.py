"""Read-only local manuscript checks with optional create-only JSON output."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .semantic_guard import CITE, sentences
else:
    from semantic_guard import CITE, sentences


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    text = path.read_text("utf-8-sig")
    if not text.strip():
        raise ValueError("Empty file: " + path.name)
    return text


def profile(paths, preferences):
    samples = []
    for path in paths:
        text = read(path)
        words = re.findall(r"[a-z]+", text.lower())
        counts = Counter(words)
        features = ("i", "we", "our", "analyse", "analyze", "colour", "color",
                    "behaviour", "behavior", "organisation", "organization")
        samples.append(dict(sha256=digest(path), words=len(words),
                            markers={w: counts[w] for w in features if counts[w]},
                            sentences=len(sentences(text))))
    if not isinstance(preferences, dict):
        raise ValueError("Preferences must be an object")
    return dict(samples=samples, status="sampled" if samples else "no_samples",
                confirmed_preferences=preferences)


def blocks(text):
    section = "(opening)"
    for block in re.split(r"\n[ \t]*\n+", text.strip()):
        first, _, rest = block.partition("\n")
        if re.match(r"^(?:#{1,6}\s+|\d+(?:\.\d+)*\.?\s+[A-Z])", first) or re.fullmatch(
                r"Abstract|Introduction|Methods|Methodology|Results|Discussion|Conclusion|References", first, re.I):
            section = first.lstrip("# ").strip()
            block = rest.strip()
        yield section, block


def analyse(text, knowledge):
    """Use short standalone headings and blank-line paragraphs in a TXT export."""
    sections = {}
    paragraphs = []
    for section, block in blocks(text):
        sections.setdefault(section, [])
        if not block:
            continue
        sections[section].append(block)
        items = []
        for i, line in enumerate(sentences(block), 1):
            items.append(dict(sentence=i, words=len(line.split()), citations=CITE.findall(line),
                              hypotheses=re.findall(r"\bH\d+[a-z]?\b", line),
                              comparisons=re.findall(r"(?:[<>]=?|[≤≥=])\s*[+\-−]?[\d.]+", line)))
        paragraphs.append(dict(section=section, paragraph=len(paragraphs)+1, sentences=items))
    if not isinstance(knowledge, list):
        raise ValueError("Knowledge must be a list")
    checks = {}
    for item in knowledge:
        if not isinstance(item, dict) or any(not isinstance(item.get(k), str) or not item[k].strip()
                                           for k in ("id", "source", "literal")):
            raise ValueError("Each entry needs id, source and literal")
        key = item["id"]
        targets = item.get("sections")
        if key in checks or not isinstance(targets, list) or not targets or not all(
                isinstance(t, str) and t.strip() for t in targets):
            raise ValueError("Use unique IDs and a nonempty list of sections")
        checks[key] = dict(source=item["source"], status={
            name: ("unseen" if name not in sections else
                   "present" if any(item["literal"] in p for p in sections[name]) else "check")
            for name in targets})
    return dict(document=dict(sections=list(sections), paragraph_count=len(paragraphs)),
                paragraphs=paragraphs, knowledge=checks)


def event(path, action, detail, previous=None):
    if not detail.strip():
        raise ValueError("Supply a factual note")
    return dict(recorded_utc=datetime.now(timezone.utc).isoformat(), file=path.name,
                sha256=digest(path), action=action, declared_note=detail,
                previous_record_sha256=digest(previous) if previous else None)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="task", required=True)
    voice = sub.add_parser("profile")
    voice.add_argument("--sample", type=Path, action="append", default=[])
    voice.add_argument("--preferences", type=Path)
    scan = sub.add_parser("review")
    scan.add_argument("file", type=Path)
    scan.add_argument("--knowledge", type=Path)
    log = sub.add_parser("record")
    log.add_argument("file", type=Path)
    log.add_argument("--action", choices=("author", "analysis", "source", "ai-edit", "review"), required=True)
    log.add_argument("--note", required=True)
    log.add_argument("--previous", type=Path)
    for command in (voice, scan, log):
        command.add_argument("--out", type=Path)
    args = cli.parse_args()
    try:
        if args.task == "review":
            result = analyse(read(args.file), json.loads(read(args.knowledge)) if args.knowledge else [])
            result["sha256"] = digest(args.file)
        elif args.task == "profile":
            result = profile(args.sample, json.loads(read(args.preferences)) if args.preferences else {})
        else:
            result = event(args.file, args.action, args.note, args.previous)
        payload = json.dumps(result, indent=2)
        if args.out:
            with args.out.open("x", encoding="utf8") as output:
                output.write(payload + "\n")
        else:
            print(payload)
    except (ValueError, OSError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
