"""Check one or more manually transcribed detector records without contacting a service."""
import argparse
import json
import re
import statistics
from collections import defaultdict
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
    provider = str(record.get("provider")).strip().casefold()
    metric = str(record.get("metric")).strip().casefold()
    if provider == "zerogpt" and (metric != "displayed percentage" or set(labels) != {"AI GPT*"}):
        issues.append("unknown_zerogpt_semantics")
    if provider == "gptzero" and (metric not in ("classification", "document classification")
                                  or set(labels) != {"Human", "Mixed", "AI"}):
        issues.append("check_gptzero_labels")
    if provider == "turnitin" and metric not in ("ai writing", "similarity"):
        issues.append("check_turnitin_metric")
    if provider == "t-checker" and metric != "displayed distribution":
        issues.append("separate_third_party_estimates")
    if "start" in record or "end" in record:
        start, end = record.get("start"), record.get("end")
        if type(start) is not int or type(end) is not int or not 0 <= start < end:
            issues.append("invalid_boundary")
        elif record.get("checked_characters", end-start) != end-start:
            issues.append("character_count_mismatch")
    if record.get("coverage") == "excerpt" and str(record.get("scope","")).lower().strip() in (
            "excerpt", "partial", "selection") and "start" not in record:
        issues.append("unspecified_selection")
    if "sha256" in record and (not isinstance(record["sha256"], str) or
                                not re.fullmatch(r"[a-fA-F0-9]{64}", record["sha256"])):
        issues.append("invalid_hash")
    return issues


def compare(a, b, concerns):
    mismatch = [k for k in (*MATCH, "start", "end") if a.get(k) != b.get(k)]
    if set(a["labels"]) != set(b["labels"]):
        mismatch.append("labels")
    sizes = [x.get("checked_words") for x in (a, b)]
    if all(type(n) is int and n > 0 for n in sizes) and max(sizes) >= 2 * min(sizes):
        mismatch.append("large_length_difference")
    return dict(mismatch=mismatch, comparable_as_reported=not any(concerns) and not mismatch)


def evidence(r):
    notes = []
    if r.get("coverage") == "excerpt":
        notes.append("excerpt_only")
        if "start" not in r:
            notes.append("boundaries_not_verified")
    if any(value == 100 for value in r["labels"].values()):
        notes.append("display_ceiling")
    if r.get("origin") == "declared_human":
        notes.append("check_drafts_and_source_history")
    if not r.get("sha256"):
        notes.append("repeatability_unknown")
    if str(r.get("provider")).strip().casefold() == "zerogpt":
        notes.append("aggregation_unknown")
    return notes


def repeats(records, issues):
    groups = defaultdict(list)
    for i, (r, problems) in enumerate(zip(records, issues)):
        if problems or not r.get("sha256") or (r["coverage"] == "excerpt" and "start" not in r):
            continue
        for label, value in r["labels"].items():
            key = (r["sha256"].lower(), *(r[k] for k in MATCH), r.get("start"), r.get("end"),
                   r["checked_words"], tuple(sorted(r["labels"])), label)
            groups[key].append((i, value))
    for key, entries in groups.items():
        if len(entries) < 2:
            continue
        values = [v for _, v in entries]
        yield dict(indices=[i for i, _ in entries], label=key[-1], count=len(values),
                   mean=statistics.mean(values), population_sd=statistics.pstdev(values),
                   at_100=values.count(100), small_sample=len(values) < 3)


def review(records):
    if not records:
        raise ValueError("Supply at least one record")
    issues = [inspect(r) for r in records]
    result = dict(records=records, concerns=issues, independently_verified=False,
                  evidence_notes=[evidence(r) for r in records], repeat_groups=list(repeats(records, issues)))
    if len(records) >= 2:
        result["vs_first"] = [compare(records[0], r, [issues[0], issues[i]])
                              for i, r in enumerate(records[1:], 1)]
    if len(records) == 2:
        result.update(result["vs_first"][0])
    ceilings = defaultdict(list)
    for i, r in enumerate(records):
        for label, value in r["labels"].items():
            if value == 100:
                ceilings[(str(r.get("provider")), str(r.get("metric")), label)].append(i)
    result["display_counts"] = [dict(provider=p, metric=m, label=l, indices=ids, at_100=len(ids))
                                for (p, m, l), ids in ceilings.items()]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(review([json.loads(p.read_text("utf-8-sig")) for p in args.reports]), indent=2))
    except (ValueError, OSError) as error:
        parser.error(str(error))
