"""Check one or two manually transcribed detector records without contacting a service."""
import argparse
import json
from pathlib import Path

MATCH = ("provider", "model", "mode", "scope", "language", "metric", "coverage")


def inspect(record):
    if not isinstance(record, dict):
        raise ValueError("Expected a JSON object")
    issues = []
    for key in (*MATCH, "revision", "date", "evidence"):
        value = record.get(key)
        if not isinstance(value, str) or value.strip().lower() in ("", "unknown", "unverified"):
            issues.append("missing_" + key)
    if record.get("source") != "native":
        issues.append("indirect_or_unknown_source")
    if record.get("status") != "confirmed":
        issues.append("scan_unconfirmed")
    if record.get("coverage") not in ("full", "excerpt"):
        issues.append("unknown_boundary")
    if record.get("truncated") is not False:
        issues.append("truncated_or_unknown")
    if record.get("warning"):
        issues.append("reported_warning")
    words = record.get("checked_words")
    if type(words) is not int or words < 1:
        issues.append("unknown_word_count")
    labels = record.get("labels")
    if not isinstance(labels, dict) or not labels:
        raise ValueError("Supply nonempty labels")
    for value in labels.values():
        if value == "*%":
            issues.append("masked")
        elif type(value) not in (float, int) or not 0 <= value <= 100:
            raise ValueError("Expected percentages in [0,100] or *%")
    if set(labels) == {"Human", "Mixed", "AI"} and "masked" not in issues:
        if abs(sum(labels.values()) - 100) > 1:
            raise ValueError("Rounded distribution must total about 100")
    return issues


def review(records):
    if not 1 <= len(records) <= 2:
        raise ValueError("Supply one or two records")
    issues = [inspect(r) for r in records]
    result = dict(records=records, concerns=issues, independently_verified=False)
    if len(records) == 2:
        a, b = records
        mismatch = [k for k in MATCH if a.get(k) != b.get(k)]
        if set(a["labels"]) != set(b["labels"]):
            mismatch.append("labels")
        result.update(mismatch=mismatch, comparable_as_reported=not any(issues) and not mismatch)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(review([json.loads(p.read_text("utf-8-sig")) for p in args.reports]), indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
