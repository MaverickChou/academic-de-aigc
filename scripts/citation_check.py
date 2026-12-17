"""Audit explicit citation keys in UTF-8 JSON. Does not guess authors from prose."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from reference_check import doi, normal

def audit(data):
    citations = data["citations"]
    refs = data["references"]
    if not isinstance(citations,list) or not isinstance(refs,list):
        raise ValueError("Expected arrays for citations and references")
    if not all(isinstance(r,dict) for r in refs):
        raise ValueError("Invalid reference")
    keys = [r.get("id") for r in refs]
    if not all(isinstance(k,str) and k.strip() for k in citations+keys):
        raise ValueError("Every key must be a nonempty string")
    by_doi, by_title = defaultdict(list), defaultdict(list)
    invalid = []
    for r in refs:
        if r.get("doi"):
            try:
                by_doi[doi(r["doi"])].append(r["id"])
            except ValueError:
                invalid.append(r["id"])
        title = normal(r.get("title",""))
        if title:
            by_title[title].append(r["id"])
    return {"missing_references":sorted(set(citations)-set(keys)),
            "uncited_references":sorted(set(keys)-set(citations)),
            "duplicate_ids":[k for k,n in Counter(keys).items() if n>1],
            "duplicate_dois":[v for v in by_doi.values() if len(v)>1],
            "similar_titles":[v for v in by_title.values() if len(v)>1],
            "invalid_doi_format":invalid}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        with open(p.parse_args().inventory,encoding="utf-8-sig") as source:
            print(json.dumps(audit(json.load(source)),indent=2,ensure_ascii=False))
    except (OSError,KeyError,ValueError,TypeError) as err:
        sys.exit("Check inventory. "+str(err))
