"""Compare two local excerpts and optional displayed percentages. No detection."""
import argparse
import hashlib
import json
import math
from pathlib import Path


def scores(value):
    values = [float(x) for x in value.split(",")]
    if len(values) != 3 or not all(0 <= x <= 100 for x in values):
        raise argparse.ArgumentTypeError("Expected Human,Mixed,AI percentages in [0,100]")
    if not math.isclose(sum(values), 100, abs_tol=1):
        raise argparse.ArgumentTypeError("Displayed percentages must total about 100")
    return dict(zip(("Human", "Mixed", "AI"), values))


def read_excerpt(path):
    text = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        raise ValueError("Empty excerpt")
    return {"words": len(text.split()), "sha256": hashlib.sha256(text.encode()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs=2, type=Path)
    parser.add_argument("--first", type=scores)
    parser.add_argument("--second", type=scores)
    args = parser.parse_args()
    if bool(args.first) != bool(args.second):
        parser.error("Provide both reports or neither")
    try:
        a, b = map(read_excerpt, args.files)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    result = {"local_inputs": [a, b], "same_normalised_text": a == b,
              "provider_and_checked_scope": "unverified"}
    if args.first:
        result["reported"] = [args.first, args.second]
        result["same_displayed_ai"] = args.first["AI"] == args.second["AI"]
        result["same_displayed_distribution"] = args.first == args.second
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
