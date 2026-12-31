"""Review ordered UTF-8 drafts. Optional offline HTML embeds private draft text."""
import argparse
import difflib
from html import escape
import json
from pathlib import Path
import re

if __package__:
    from .detector_report import review
    from .manuscript import read
    from .revision_analysis import history
else:
    from detector_report import review
    from manuscript import read
    from revision_analysis import history


CSS = """
*{box-sizing:border-box}body{margin:0;background:#f4f5f0;color:#172e32;font:16px/1.55 system-ui}
main{max-width:1160px;margin:auto;padding:5vw 4vw}header{border-top:5px solid #096757;padding-top:22px}
h1{font:normal clamp(32px,5vw,56px) Georgia;margin:12px 0}h2{font:normal 28px Georgia;margin:32px 0 12px}
small,th{font:600 12px system-ui;text-transform:uppercase;letter-spacing:1.2px;color:#37615c}
aside{background:#f9edcf;color:#684503;padding:14px 18px;border-left:4px solid #b37a21}
details,.box{background:white;border:1px solid #d4ded7;border-radius:10px;margin:12px 0;overflow:auto}
summary{cursor:pointer;font-weight:600;color:#096757;padding:16px}summary:hover{background:#e5f3ec}
table{border-collapse:collapse;width:100%;text-align:left;font-variant-numeric:tabular-nums}
td,th{padding:12px 16px;border-bottom:1px solid #e6eee9;vertical-align:top}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:24px;padding:18px}article{min-width:0}
pre,article,article section{white-space:pre-wrap;overflow-wrap:anywhere}article{font:17px/1.7 Georgia}
pre,section{padding:0 18px 12px}del{background:#fce0de}ins{background:#c7f3da;text-decoration:none}
@media(max-width:680px){.grid{grid-template-columns:1fr}main{padding:18px}td,th{padding:9px}}
"""


def diff(old, new):
    left, right = [], []
    a, b = (re.findall(r"\s+|\w+|[^\w\s]", t) for t in (old, new))
    for op, i, j, k, end in difflib.SequenceMatcher(None, a, b).get_opcodes():
        for dest, part, tag in ((left, a[i:j], "del"), (right, b[k:end], "ins")):
            safe = escape("".join(part))
            if safe:
                dest.append(safe if op == "equal" else f"<{tag}>{safe}</{tag}>")
    return '<div class="grid"><article>' + "".join(left) + '</article><article>' + "".join(right) + '</article></div>'


def table(headers, rows):
    return ('<div class="box"><table><thead><tr>' +
            "".join("<th>"+escape(h)+"</th>" for h in headers) + "</tr></thead><tbody>" +
            "".join("<tr>"+"".join("<td>"+escape(str(v))+"</td>" for v in row)+"</tr>"
                    for row in rows) + "</tbody></table></div>")


def page(data, texts):
    parts = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Revision history · Academic De-AIGC</title><style>'''+CSS+'''</style>
<main><header><small>Academic De-AIGC &nbsp; / &nbsp; 1.7.0 &nbsp; · &nbsp; Private</small>
<h1>Revision history</h1></header>''']
    if data["reasons"]:
        parts.append("<aside><b>Pause automatic revision</b> · " +
                     escape(", ".join(data["reasons"]).replace("_", " "))+"</aside>")
    parts.append("<p>Metrics compare each draft with the first. A dash means no baseline. "
                 "Changes require review in context. No authorship prediction.</p>")
    rows = []
    for v in data["versions"]:
        m = v.get("vs_first", {})
        rows.append([v["name"], v["words"]] + ["—" if m.get(k) is None else f"{m[k]:.1%}"
                    for k in ("jaccard", "five_word_retention", "sentences", "citations", "numbers")])
    parts.append(table(["Draft", "Words", "Jaccard", "5-grams", "Sentences", "Citations", "Numbers"], rows))
    parts.append("<h2>Inspect a draft</h2><p>Left shows the preceding version. Right shows the selected draft.</p>")
    for i, version in enumerate(data["versions"]):
        parts.append('<details name="drafts"'+(" open" if i == len(texts)-1 else "")+
                     "><summary>"+escape(version["name"])+"</summary>")
        if i:
            reg = version["regression"]
            flags = reg["flags"] + reg["economic_changes"] + reg["missing_cues"]
            parts.append("<section>Review · "+escape(", ".join(dict.fromkeys(flags)).replace("_", " ") or "No pattern changes flagged")+"</section>")
            parts.append(diff(texts[i-1], texts[i]))
        else:
            parts.append("<article><section>"+escape(texts[0])+"</section></article>")
        parts.append("<details><summary>Claims, contribution cues and measurements</summary><pre>"+
                     escape(json.dumps(version, ensure_ascii=False, indent=2))+"</pre></details></details>")
    if data["reports"]:
        r = data["reports"]
        parts.append("<h2>Reported scans</h2><p>Transcribed results only. A ceiling value cannot establish authorship.</p>")
        parts.append(table(["Revision", "Provider", "Labels", "Review"], [
            [x.get("revision","?"), x.get("provider","?"), json.dumps(x["labels"], ensure_ascii=False),
             ", ".join(c+n)] for x,c,n in zip(r["records"],r["concerns"],r["evidence_notes"])]))
        parts.append("<details><summary>Repeat groups and evidence</summary><pre>"+
                     escape(json.dumps(r, ensure_ascii=False, indent=2))+"</pre></details>")
    return "".join(parts)+"</main></html>"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("drafts", nargs="+", type=Path)
    cli.add_argument("--report", action="append", default=[], type=Path)
    cli.add_argument("--goal", choices=["editorial", "score-only"], default="editorial")
    cli.add_argument("--html", type=Path)
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    try:
        outputs = [p.resolve() for p in (args.html, args.out) if p]
        if len(outputs) != len(set(outputs)) or any(p.exists() or not p.parent.is_dir() for p in outputs):
            raise ValueError("Choose separate new output files in existing folders")
        reports = review([json.loads(read(p)) for p in args.report]) if args.report else None
        texts = [read(p) for p in args.drafts]
        data = history([p.name for p in args.drafts], texts, args.goal, reports)
        if args.html:
            with args.html.open("x", encoding="utf8") as f:
                f.write(page(data, texts))
        if args.out:
            with args.out.open("x", encoding="utf8") as f:
                json.dump(data, f, indent=2)
        elif not args.html:
            print(json.dumps(data, indent=2))
    except (OSError, ValueError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
