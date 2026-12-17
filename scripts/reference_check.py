"""Search Crossref and check DOI metadata. Python 3.9+, standard library."""
import argparse
import csv
import json
import re
import sys
import time
import unicodedata
from datetime import datetime, timezone
from urllib.parse import quote, urlencode, unquote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API = "https://api.crossref.org/works"

def doi(value):
    value = re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", value.strip(), flags=re.I)
    value = unquote(value).casefold()
    if not re.fullmatch(r"10\.\d{4,9}/\S+", value):
        raise ValueError("Invalid DOI format. Supply only the identifier or DOI URL.")
    return value

def normal(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s).casefold() if c.isalnum())

def fetch(path="", **params):
    url = API + path + ("?" + urlencode(params) if params else "")
    for attempt in range(3):
        try:
            req = Request(url, headers={"User-Agent": "AcademicReferenceCheck/1.0"})
            with urlopen(req, timeout=20) as r:
                return json.load(r)["message"]
        except HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise
            wait = e.headers.get("Retry-After", "")
            if wait.isdigit() and int(wait) > 30:
                raise
            time.sleep(int(wait) if wait.isdigit() else 2 ** (attempt + 1))

def record(w):
    def first(k):
        return (w.get(k) or [""])[0]
    authors = w.get("author") or []
    dates = {k: w[k]["date-parts"][0] for k in ("published", "published-print", "published-online", "issued")
             if (w.get(k) or {}).get("date-parts")}
    fields = {k: w.get(k) for k in ("type", "publisher", "volume", "issue", "page", "article-number", "ISSN", "URL")}
    return dict(fields, doi=w.get("DOI", "").casefold(), title=first("title"), source=first("container-title"),
                authors=authors, dates=dates, updates=w.get("update-to", []), relations=w.get("relation", {}),
                checked_utc=datetime.now(timezone.utc).isoformat(), evidence="metadata only")

def compare(row, rec):
    actual = (rec["authors"] or [{}])[0]
    values = {"title":rec["title"], "first_author":actual.get("family") or actual.get("name",""),
              "source":rec["source"], "year":str((rec["dates"].get("published") or rec["dates"].get("issued") or [""])[0])}
    checked = [k for k in values if row.get(k)]
    differences = [k for k in checked if not normal(values[k]) or normal(row[k]) != normal(values[k])]
    if rec["doi"] != doi(row["doi"]):
        differences.append("doi")
    return {"compared":checked, "review_fields":differences,
            "status":"review" if differences or rec["updates"] else ("matched_supplied_fields" if checked else "doi_found")}

def verify(row):
    key = doi(row["doi"])
    rec = record(fetch("/" + quote(key, safe="/")))
    result = {**rec, **compare(row,rec)}
    try:
        notices = fetch(filter="updates:"+key, rows=20)
        result["notices"] = [record(w) for w in notices["items"]]
        result["notice_count"] = notices["total-results"]
        if result["notice_count"]:
            result["status"] = "review"
    except (OSError, ValueError, KeyError) as error:
        result.update(notice_check_error=str(error),status="review")
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, choices=range(1,51), default=5)
    v = sub.add_parser("verify")
    v.add_argument("doi")
    for field in ("title","year","first-author","source"):
        v.add_argument("--"+field)
    sub.add_parser("batch").add_argument("csv")
    a = p.parse_args()
    if a.command == "search":
        data = fetch(**{"query.bibliographic":a.query, "rows":a.limit})
        return {"candidates":[record(w) for w in data["items"]]}
    if a.command == "verify":
        return verify(vars(a))
    results, seen = [], {}
    with open(a.csv, encoding="utf-8-sig", newline="") as fp:
        reader = csv.DictReader(fp)
        if "doi" not in (reader.fieldnames or []):
            raise ValueError("Expected CSV column doi")
        for n,row in enumerate(reader,2):
            try:
                key = doi(row["doi"] or "")
                if key in seen:
                    item = {"status":"duplicate_doi","first_row":seen[key]}
                else:
                    seen[key] = n
                    item = verify(row)
                    time.sleep(1)
            except (ValueError, OSError, KeyError) as err:
                item = {"status":"unresolved","reason":str(err)}
            results.append({"row":n,**item})
    return results

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (OSError, ValueError, KeyError) as exc:
        sys.exit("Unresolved. Check Crossref coverage, identifier or connection. "+str(exc))
