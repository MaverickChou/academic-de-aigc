#!/usr/bin/env python3
"""
Academic De-AIGC Audit, Verification, and Provenance Scrubbing Tool (v2.0).
Targets Turnitin AI, GPTZero (Model 5.0b+), and ZeroGPT.
Zero third-party dependencies (Python 3 standard library only).

v2.0 Additions (Deep Neural-Detector Proxies):
  - Gerund/Participial Sentence-Opener Addiction detector (e.g., "Working through...", "Printing...")
  - "AI-Humanizer Pivot Trap" detector (artificial 3-7w punchy pivot sentences like "That view was too narrow.")
  - High-Probability Abstract LLM-ese / Corporate-Academic Phrase detector
  - Paragraph-Length Symmetry detector (flags unnaturally uniform paragraph lengths)
  - Bow-Tie / Future-Moral Closing Repetition detector
  - Mode flag: --mode academic (default) | reflective

Subcommands:
  audit  <file> [--mode academic|reflective] [--top N] [--json]
  verify <original_file> <revised_file> [--mode academic|reflective] [--json]
  scrub  <input_file> [-o <output_file>] [--ascii-punct]
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# ---------------------------------------------------------------------------
# Pattern Libraries (v2.0)
# ---------------------------------------------------------------------------

TIER1_BUZZWORDS = [
    r"\bdelv(?:e|es|ed|ing)\b",
    r"\btapestry\b",
    r"\bunderscor(?:e|es|ed|ing)\b",
    r"\bpivotal\b",
    r"\bfoster(?:s|ed|ing)?\b",
    r"\brealm\b",
    r"\btestament\b",
    r"\bintricate\b",
    r"\bmeticulous(?:ly)?\b",
    r"\bmultifaceted\b",
    r"\bparamount\b",
    r"\bbolster(?:s|ed|ing)?\b",
    r"\bleverag(?:e|es|ed|ing)\b",
    r"\bseamless(?:ly)?\b",
    r"\bcutting[- ]edge\b",
    r"\bgroundbreaking\b",
    r"\bcomprehensive(?:ly)?\b",
    r"\bnotable\b",
    r"\bnotably\b",
    r"\bbeacon\b",
    r"\bembark(?:s|ed|ing)?\b",
    r"\blandscape\b",
    r"\bparadigm(?:s)?\b",
    r"\binterplay\b",
    r"\bnuanced\b",
    r"\bholistic(?:ally)?\b",
    r"\btransformative\b",
    r"\bunprecedented\b",
    r"\bcatalyst\b",
    r"\bsynerg(?:y|ies|istic)\b",
    r"\bmyriad\b",
    r"\bplethora\b",
    r"\bcommendable\b",
    r"\bindispensable\b",
    r"\belucidat(?:e|es|ed|ing)\b",
    r"\bfacilitat(?:e|es|ed|ing)\b",
    r"\boverarching\b",
]

# Smooth high-probability LLM-ese that GPTZero 5.0b & ZeroGPT flag even without Tier-1 buzzwords
ABSTRACT_LLM_ESE = [
    r"\bthrough the lens of\b",
    r"\bthe biggest shift in my thinking\b",
    r"\bwhat caught my attention was\b",
    r"\bmoving forward\b",
    r"\bshape the (?:visitor|guest|user|overall) experience\b",
    r"\boverall (?:guest|visitor|user) experience\b",
    r"\bon-site (?:execution|teamwork|coordination)\b",
    r"\bbehind-the-scenes (?:job|work|effort)\b",
    r"\btask ownership\b",
    r"\block down logistics\b",
    r"\bdeliverables?\b",
    r"\bbuffer (?:periods|windows)\b",
    r"\bsituational awareness\b",
    r"\bspatial planning\b",
    r"\bcultural (?:missteps|misunderstandings)\b",
    r"\bvisual (?:communication|cues|preparation|presentation)\b",
    r"\badaptable collaboration\b",
    r"\bflexible teamwork\b",
    r"\bmade a noticeable difference\b",
    r"\bgoes well beyond\b",
    r"\bquietly (?:communicates|signals|handling|resolving)\b",
    r"\bsignal(?:s|ing)? (?:carelessness|hierarchy|respect)\b",
    r"\bin future workplace projects\b",
    r"\blater in my career\b",
    r"\bdo real work on the ground\b",
    r"\bactual execution\b",
    r"\bclassroom (?:concepts|theory)\b",
    r"\bproper etiquette\b",
    r"\bsocial etiquette\b",
    r"\bavoidable mistakes\b",
    r"\bunnecessary tension\b",
    r"\bsmoothly\b",
    r"\breliably\b",
    r"\bconstantly read the room\b",
]

CLICHE_PHRASES = [
    r"\bit is worth noting that\b",
    r"\bit is important to note that\b",
    r"\bit should be noted that\b",
    r"\bin recent years\b",
    r"\ba growing body of literature\b",
    r"\bhas garnered (?:significant|considerable|increasing|widespread) attention\b",
    r"\bhas gained (?:significant|considerable|increasing|widespread) attention\b",
    r"\bplays? a (?:crucial|pivotal|vital|key|central|critical) role\b",
    r"\bpav(?:e|es|ed|ing) the way for\b",
    r"\bsheds? light on\b",
    r"\ba testament to\b",
    r"\bin the realm of\b",
    r"\bat the forefront of\b",
    r"\bnot only .{1,80}? but also\b",
    r"\bserves? as a (?:crucial|vital|key|powerful|robust)?\b",
    r"\bhighlights? the (?:importance|significance|need|potential) of\b",
    r"\bunderscores? the (?:importance|significance|need|potential) of\b",
    r"\bin today'?s (?:rapidly evolving|modern|digital)\b",
    r"\bthis (?:study|paper|work) aims to\b",
    r"\bbridg(?:e|es|ing) the gap\b",
    r"\bholds? (?:great|significant|immense) promise\b",
    r"\bopens? new avenues for\b",
    r"\bfurther research is needed to\b",
]

TRANSITION_OPENERS = [
    "furthermore",
    "moreover",
    "additionally",
    "consequently",
    "nevertheless",
    "nonetheless",
    "subsequently",
    "ultimately",
    "overall",
    "in conclusion",
    "in summary",
    "taken together",
    "collectively",
    "interestingly",
    "importantly",
    "notably",
    "significantly",
    "remarkably",
    "crucially",
    "accordingly",
    "hence",
    "thus",
]

SUMMARY_CLOSERS_RE = re.compile(
    r"^(?:overall|in summary|in conclusion|taken together|collectively|thus|therefore|consequently|"
    r"moving forward|in future workplace|later in my career|for future workplace|"
    r"these findings (?:highlight|underscore|demonstrate|confirm|suggest)|"
    r"this (?:highlights|underscores|demonstrates|confirms) the (?:importance|significance|efficacy|potential))\b",
    re.IGNORECASE,
)

# Artificial short punchy pivot sentences that LLMs generate when asked to "vary sentence length"
AI_PIVOT_TRAP_RE = re.compile(
    r"^(?:that (?:realization|view|insight|assumption|shift|approach|lesson)\b|"
    r"the lectures? (?:corrected|changed|showed)\b|"
    r"it goes (?:well )?beyond\b|"
    r"this (?:changed|shifted|corrected|proved)\b)",
    re.IGNORECASE,
)

# Gerund / participial sentence opener: "Working through...", "Printing the..."
GERUND_OPENER_RE = re.compile(r"^[A-Z][a-z]{2,}ing\b")
GERUND_FALSE_POSITIVES = {"During", "Nothing", "Something", "Everything", "Anything", "Morning", "Evening", "Spring", "Building", "Meeting", "Seating", "Planning", "Timing", "Marketing", "Engineering"}

PARTICIPIAL_TAIL_RE = re.compile(
    r",\s+(?:thereby\s+)?(?:demonstrating|highlighting|underscoring|enabling|ensuring|fostering|"
    r"facilitating|improving|enhancing|revealing|indicating|suggesting|confirming|yielding|"
    r"leading to|resulting in|contributing to|allowing for|giving\s+\w+\s+a)\b",
    re.IGNORECASE,
)

RULE_OF_THREE_RE = re.compile(
    r"\b[a-zA-Z][a-zA-Z0-9-]{2,}(?:\s+[a-zA-Z0-9-]{2,}){0,2},\s+"
    r"[a-zA-Z][a-zA-Z0-9-]{2,}(?:\s+[a-zA-Z0-9-]{2,}){0,2},\s+and\s+"
    r"[a-zA-Z][a-zA-Z0-9-]{2,}(?:\s+[a-zA-Z0-9-]{2,}){0,2}\b"
)

INVISIBLE_CHARS: Dict[str, str] = {
    "\u200b": "ZERO_WIDTH_SPACE",
    "\u200c": "ZERO_WIDTH_NON_JOINER",
    "\u200d": "ZERO_WIDTH_JOINER",
    "\ufeff": "BOM_ZERO_WIDTH_NO_BREAK",
    "\u00ad": "SOFT_HYPHEN",
    "\u00a0": "NO_BREAK_SPACE",
    "\u202f": "NARROW_NO_BREAK_SPACE",
    "\u2009": "THIN_SPACE",
    "\u2060": "WORD_JOINER",
}

ABBREVIATIONS = {
    "e.g.", "i.e.", "et al.", "etc.", "vs.", "fig.", "figs.", "eq.", "eqs.",
    "sec.", "tab.", "dr.", "prof.", "mr.", "mrs.", "ms.", "st.", "no.", "vol.",
    "pp.", "al.", "cf.", "approx.", "ref.", "refs.",
}

# ---------------------------------------------------------------------------
# File Loading & Preprocessing
# ---------------------------------------------------------------------------

def read_document(path: Path) -> Tuple[str, str]:
    ext = path.suffix.lower()
    if ext == ".docx":
        return extract_docx_text(path), ext
    return path.read_text(encoding="utf-8", errors="replace"), ext


def extract_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path, "r") as zf:
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: List[str] = []
    for p in root.findall(".//w:p", ns):
        texts = [t.text for t in p.findall(".//w:t", ns) if t.text]
        line = "".join(texts).strip()
        if line:
            paragraphs.append(line)
    return "\n\n".join(paragraphs)


def strip_latex_to_prose(text: str) -> str:
    text = re.sub(r"(?<![\\\d])%.*", "", text)
    m = re.search(r"\\begin\{document\}", text)
    if m:
        text = text[m.end():]
    text = re.sub(r"\\end\{document\}.*", "", text, flags=re.DOTALL)

    non_prose_envs = [
        "equation", "equation*", "align", "align*", "gather", "gather*",
        "eqnarray", "eqnarray*", "table", "table*", "tabular", "figure",
        "figure*", "thebibliography", "verbatim", "lstlisting", "minted",
        "algorithm", "algorithmic", "tikzpicture",
    ]
    for env in non_prose_envs:
        pattern = r"\\begin\{" + re.escape(env) + r"\}.*?\\end\{" + re.escape(env) + r"\}"
        text = re.sub(pattern, "\n\n", text, flags=re.DOTALL)

    text = re.sub(r"\\\[.*?\\\]", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.DOTALL)
    text = re.sub(r"\$[^$\n]+\$", " MATH ", text)
    text = re.sub(r"\\(?:cite[a-z]*|ref|eqref|autoref|cref)\*?(?:\[[^\]]*\])*\{[^}]*\}", " REF ", text)
    text = re.sub(r"\\(?:sub)*section\*?(?:\[[^\]]*\])?\{[^}]*\}", "\n\n", text)
    text = re.sub(r"\\(?:label|bibliography|bibliographystyle|usepackage|documentclass|maketitle|caption)\*?\{[^}]*\}", " ", text)
    for _ in range(3):
        text = re.sub(r"\\(?:textbf|textit|emph|underline|texttt|textrm|text)\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", text)
    text = text.replace("{", "").replace("}", "")
    return text


def strip_markdown_to_prose(text: str) -> str:
    text = re.sub(r"```.*?```", "\n\n", text, flags=re.DOTALL)
    text = re.sub(r"^#{1,6}\s+.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"`[^`]+`", " CODE ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_~]{1,3}", "", text)
    return text


def to_prose(raw_text: str, ext: str) -> str:
    if ext == ".tex":
        return strip_latex_to_prose(raw_text)
    if ext == ".md":
        return strip_markdown_to_prose(raw_text)
    return raw_text


# ---------------------------------------------------------------------------
# Sentence & Paragraph Splitting
# ---------------------------------------------------------------------------

def split_paragraphs(prose: str) -> List[str]:
    blocks = re.split(r"\n\s*\n+", prose)
    result = []
    for b in blocks:
        # Drop short heading lines inside a block (e.g., "Topic 1: ...", "What you learned...")
        lines = [ln.strip() for ln in b.splitlines() if ln.strip()]
        body_lines = [ln for ln in lines if len(ln.split()) >= 12 or ln.endswith((".", "!", "?"))]
        cleaned = re.sub(r"\s+", " ", " ".join(body_lines)).strip()
        if len(cleaned.split()) >= 15:
            result.append(cleaned)
    return result


def split_sentences(text: str) -> List[str]:
    protected = text
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", protected)
    for abbr in ABBREVIATIONS:
        escaped = re.escape(abbr)
        protected = re.sub(
            rf"\b{escaped}",
            lambda m: m.group(0).replace(".", "<DOT>"),
            protected,
            flags=re.IGNORECASE,
        )
    protected = re.sub(r"\b([A-Z])\.(?=\s+[A-Z])", r"\1<DOT>", protected)

    raw_sents = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\[\"'“])", protected)
    sents = []
    for s in raw_sents:
        restored = s.replace("<DOT>", ".").strip()
        if len(restored.split()) >= 3:
            sents.append(restored)
    return sents


# ---------------------------------------------------------------------------
# Core Audit Engine (v2.0)
# ---------------------------------------------------------------------------

def scan_invisible_chars(raw_text: str) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for ch, name in INVISIBLE_CHARS.items():
        c = raw_text.count(ch)
        if c > 0:
            counts[name] = c
    return counts


def is_gerund_opener(sent: str) -> bool:
    s = sent.lstrip("\"'“([ ")
    m = GERUND_OPENER_RE.match(s)
    if not m:
        return False
    return m.group(0) not in GERUND_FALSE_POSITIVES


def audit_paragraph(para: str, idx: int) -> Dict[str, Any]:
    sents = split_sentences(para)
    words = para.split()
    wc = len(words)
    sent_lens = [len(s.split()) for s in sents] or [wc]

    mean_len = statistics.mean(sent_lens)
    sd_len = statistics.stdev(sent_lens) if len(sent_lens) > 1 else 0.0
    cv_len = (sd_len / mean_len) if mean_len > 0 else 0.0

    buzz_hits: List[str] = []
    for pat in TIER1_BUZZWORDS:
        buzz_hits.extend(re.findall(pat, para, flags=re.IGNORECASE))

    llm_ese_hits: List[str] = []
    for pat in ABSTRACT_LLM_ESE:
        llm_ese_hits.extend(re.findall(pat, para, flags=re.IGNORECASE))

    cliche_hits: List[str] = []
    for pat in CLICHE_PHRASES:
        cliche_hits.extend(re.findall(pat, para, flags=re.IGNORECASE))

    trans_openers: List[str] = []
    gerund_openers: List[str] = []
    pivot_traps: List[str] = []
    for s in sents:
        low = s.lstrip("\"'“([ ").lower()
        for opener in TRANSITION_OPENERS:
            if low.startswith(opener + ",") or low.startswith(opener + " "):
                trans_openers.append(opener)
                break
        if is_gerund_opener(s):
            gerund_openers.append(s.split()[0])
        if len(s.split()) <= 8 and AI_PIVOT_TRAP_RE.search(s.strip()):
            pivot_traps.append(s.strip())

    part_tails = PARTICIPIAL_TAIL_RE.findall(para)
    rule_of_three = RULE_OF_THREE_RE.findall(para)
    em_dashes = para.count("—") + para.count("---")
    summary_closer = bool(sents and SUMMARY_CLOSERS_RE.search(sents[-1].strip()))
    flat_ratio = sum(1 for n in sent_lens if 16 <= n <= 25) / len(sent_lens)

    score = 0.0
    reasons: List[str] = []

    if buzz_hits:
        score += min(30.0, len(buzz_hits) * 8.0)
        reasons.append(f"Tier-1 buzzwords ({len(buzz_hits)}): {', '.join(sorted(set(w.lower() for w in buzz_hits))[:4])}")
    if llm_ese_hits:
        score += min(35.0, len(llm_ese_hits) * 10.0)
        reasons.append(f"Abstract LLM-ese ({len(llm_ese_hits)}): {', '.join(sorted(set(w.lower() for w in llm_ese_hits))[:3])}")
    if cliche_hits:
        score += min(25.0, len(cliche_hits) * 12.0)
        reasons.append(f"Cliche phrases ({len(cliche_hits)})")
    if gerund_openers:
        score += min(20.0, len(gerund_openers) * 9.0)
        reasons.append(f"Gerund-led sentences ({len(gerund_openers)}/{len(sents)}): {', '.join(gerund_openers[:3])}")
    if pivot_traps:
        score += min(18.0, len(pivot_traps) * 12.0)
        reasons.append(f"AI-humanizer pivot trap ({len(pivot_traps)})")
    if len(trans_openers) >= 2 or (len(sents) >= 2 and len(trans_openers) / len(sents) >= 0.35):
        score += min(20.0, len(trans_openers) * 7.0)
        reasons.append(f"Transition openers ({len(trans_openers)}/{len(sents)})")
    if part_tails:
        score += min(15.0, len(part_tails) * 7.0)
        reasons.append(f"Participial tails ({len(part_tails)})")
    if summary_closer:
        score += 12.0
        reasons.append("Formulaic summary/future wrap-up")
    if len(sents) >= 3 and sd_len < 5.5:
        score += 15.0
        reasons.append(f"Low burstiness (SD={sd_len:.1f}, CV={cv_len:.2f})")
    if em_dashes >= 1:
        score += min(12.0, em_dashes * 6.0)
        reasons.append(f"Em-dashes ({em_dashes})")
    if len(rule_of_three) >= 1:
        score += min(12.0, len(rule_of_three) * 6.0)
        reasons.append(f"Rule-of-three ({len(rule_of_three)})")

    score = min(100.0, round(score, 1))
    excerpt = para[:105] + ("..." if len(para) > 105 else "")

    return {
        "index": idx,
        "word_count": wc,
        "sentence_count": len(sents),
        "mean_sent_len": round(mean_len, 2),
        "sd_sent_len": round(sd_len, 2),
        "cv_sent_len": round(cv_len, 3),
        "flat_zone_ratio": round(flat_ratio, 3),
        "buzzwords": [w.lower() for w in buzz_hits],
        "llm_ese": [w.lower() for w in llm_ese_hits],
        "cliches": [c.lower() for c in cliche_hits],
        "gerund_openers": gerund_openers,
        "pivot_traps": pivot_traps,
        "transition_openers": trans_openers,
        "participial_tails": len(part_tails),
        "rule_of_three": len(rule_of_three),
        "em_dashes": em_dashes,
        "summary_closer": summary_closer,
        "risk_score": score,
        "reasons": reasons,
        "excerpt": excerpt,
    }


def analyze_document(raw_text: str, ext: str, mode: str = "academic") -> Dict[str, Any]:
    prose = to_prose(raw_text, ext)
    paragraphs = split_paragraphs(prose)
    all_sents: List[str] = []
    for p in paragraphs:
        all_sents.extend(split_sentences(p))

    if not all_sents and prose.strip():
        all_sents = split_sentences(prose)
        paragraphs = [prose.strip()] if prose.strip() else []

    sent_lens = [len(s.split()) for s in all_sents]
    total_words = sum(sent_lens)
    total_sents = len(sent_lens)

    mean_len = statistics.mean(sent_lens) if sent_lens else 0.0
    sd_len = statistics.stdev(sent_lens) if len(sent_lens) > 1 else 0.0
    cv_len = (sd_len / mean_len) if mean_len > 0 else 0.0
    min_len = min(sent_lens) if sent_lens else 0
    max_len = max(sent_lens) if sent_lens else 0

    flat_ratio = (sum(1 for n in sent_lens if 16 <= n <= 25) / total_sents) if total_sents else 0.0
    short_ratio = (sum(1 for n in sent_lens if n <= 12) / total_sents) if total_sents else 0.0
    long_ratio = (sum(1 for n in sent_lens if n >= 26) / total_sents) if total_sents else 0.0

    max_flat_streak = 0
    cur_streak = 0
    for n in sent_lens:
        if 16 <= n <= 25:
            cur_streak += 1
            max_flat_streak = max(max_flat_streak, cur_streak)
        else:
            cur_streak = 0

    para_reports = [audit_paragraph(p, i + 1) for i, p in enumerate(paragraphs)]

    # Paragraph length symmetry check (uniform paragraph sizes = strong AI signal)
    para_wcs = [pr["word_count"] for pr in para_reports]
    para_wc_cv = (statistics.stdev(para_wcs) / statistics.mean(para_wcs)) if len(para_wcs) >= 3 and statistics.mean(para_wcs) > 0 else 0.35

    all_buzz = [w for pr in para_reports for w in pr["buzzwords"]]
    all_llm_ese = [w for pr in para_reports for w in pr["llm_ese"]]
    all_cliches = [c for pr in para_reports for c in pr["cliches"]]
    all_gerunds = [g for pr in para_reports for g in pr["gerund_openers"]]
    all_pivots = [p for pr in para_reports for p in pr["pivot_traps"]]
    all_trans = [t for pr in para_reports for t in pr["transition_openers"]]
    total_part_tails = sum(pr["participial_tails"] for pr in para_reports)
    total_rule3 = sum(pr["rule_of_three"] for pr in para_reports)
    total_em_dashes = sum(pr["em_dashes"] for pr in para_reports)
    total_summary_closers = sum(1 for pr in para_reports if pr["summary_closer"])
    invisible = scan_invisible_chars(raw_text)

    k_words = max(total_words / 1000.0, 0.25)
    gerund_pct = (len(all_gerunds) / total_sents * 100.0) if total_sents else 0.0
    trans_ratio = (len(all_trans) / total_sents) if total_sents else 0.0

    # 1. Burstiness & Symmetry Risk (GPTZero / Turnitin)
    burst_risk = 0.0
    if total_sents >= 3:
        if sd_len < 4.5:
            burst_risk += 40
        elif sd_len < 6.0:
            burst_risk += 25
        elif sd_len < 7.0:
            burst_risk += 12
        if cv_len < 0.28:
            burst_risk += 22
        elif cv_len < 0.35:
            burst_risk += 10
        if flat_ratio > 0.50:
            burst_risk += 18
        elif flat_ratio > 0.40:
            burst_risk += 8
        if len(para_wcs) >= 4 and para_wc_cv < 0.20:
            burst_risk += 20  # Unnaturally uniform paragraph sizes
        elif len(para_wcs) >= 4 and para_wc_cv < 0.26:
            burst_risk += 10
    burst_risk = min(100.0, burst_risk)

    # 2. Lexical & Abstract LLM-ese Risk (ZeroGPT / GPTZero 5.0b)
    lex_risk = min(
        100.0,
        (len(all_buzz) / k_words) * 6.0
        + (len(all_cliches) / k_words) * 10.0
        + (len(all_llm_ese) / k_words) * 5.5,
    )

    # 3. Deep Syntactic & Template Risk (GPTZero 5.0b / Turnitin)
    summary_ratio = (total_summary_closers / len(para_reports)) if para_reports else 0.0
    struct_risk = min(
        100.0,
        trans_ratio * 120.0
        + max(0.0, gerund_pct - 6.0) * 3.2
        + len(all_pivots) * 14.0
        + (total_part_tails / k_words) * 5.5
        + (total_em_dashes / k_words) * 5.0
        + (total_rule3 / k_words) * 4.5
        + summary_ratio * 35.0,
    )

    # 4. Provenance Risk
    inv_total = sum(invisible.values())
    prov_risk = min(100.0, inv_total * 15.0)

    overall = round(
        0.25 * burst_risk + 0.35 * lex_risk + 0.35 * struct_risk + 0.05 * prov_risk,
        1,
    )
    if overall < 20:
        level = "LOW"
    elif overall < 45:
        level = "MODERATE"
    else:
        level = "HIGH"

    return {
        "mode": mode,
        "summary": {
            "overall_risk_score": overall,
            "risk_level": level,
            "subscores": {
                "burstiness_and_symmetry": round(burst_risk, 1),
                "lexical_and_llm_ese": round(lex_risk, 1),
                "deep_syntax_and_templates": round(struct_risk, 1),
                "provenance_invisible": round(prov_risk, 1),
            },
            "total_paragraphs": len(para_reports),
            "total_sentences": total_sents,
            "total_words": total_words,
        },
        "burstiness": {
            "mean_sentence_len": round(mean_len, 2),
            "sd_sentence_len": round(sd_len, 2),
            "cv_sentence_len": round(cv_len, 3),
            "para_length_cv": round(para_wc_cv, 3),
            "min_sentence_len": min_len,
            "max_sentence_len": max_len,
            "flat_zone_16_25w_pct": round(flat_ratio * 100, 1),
            "short_le_12w_pct": round(short_ratio * 100, 1),
            "long_ge_26w_pct": round(long_ratio * 100, 1),
            "max_flat_zone_streak": max_flat_streak,
        },
        "ai_tells": {
            "tier1_buzzword_count": len(all_buzz),
            "tier1_buzzwords_top": collections.Counter(all_buzz).most_common(10),
            "abstract_llm_ese_count": len(all_llm_ese),
            "abstract_llm_ese_top": collections.Counter(all_llm_ese).most_common(10),
            "cliche_phrase_count": len(all_cliches),
            "cliche_phrases_top": collections.Counter(all_cliches).most_common(8),
            "gerund_opener_count": len(all_gerunds),
            "gerund_opener_pct": round(gerund_pct, 1),
            "ai_pivot_trap_count": len(all_pivots),
            "ai_pivot_traps": all_pivots,
            "transition_opener_count": len(all_trans),
            "transition_opener_pct": round(trans_ratio * 100, 1),
            "participial_tail_count": total_part_tails,
            "rule_of_three_count": total_rule3,
            "em_dash_count": total_em_dashes,
            "summary_closer_paragraphs": total_summary_closers,
        },
        "provenance": {
            "invisible_char_total": inv_total,
            "invisible_chars": invisible,
        },
        "paragraphs": para_reports,
    }


# ---------------------------------------------------------------------------
# Academic Integrity Verification Gate
# ---------------------------------------------------------------------------

def extract_protected_tokens(raw_text: str, ext: str) -> Dict[str, collections.Counter]:
    text = raw_text
    if ext == ".tex":
        text = re.sub(r"(?<![\\\d])%.*", "", text)

    cites: List[str] = []
    for m in re.finditer(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", text):
        for key in m.group(1).split(","):
            k = key.strip()
            if k:
                cites.append(f"tex:{k}")
    for m in re.finditer(r"\[\s*(\d+(?:\s*[-–,]\s*\d+)*)\s*\]", text):
        cites.append(f"num:[{re.sub(r'\s+', '', m.group(1))}]")
    for m in re.finditer(r"\(([A-Z][A-Za-z-]+(?:\s+(?:et\s+al\.|&\s+[A-Z][A-Za-z-]+|and\s+[A-Z][A-Za-z-]+))?,\s*(?:19|20)\d{2}[a-z]?)\)", text):
        cites.append(f"ay:({m.group(1)})")

    refs = re.findall(r"\\(?:ref|eqref|autoref|cref|label)\{([^}]+)\}", text)

    num_text = re.sub(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{[^}]+\}", " ", text)
    num_text = re.sub(r"\[\s*\d+(?:\s*[-–,]\s*\d+)*\s*\]", " ", num_text)
    num_text = re.sub(r"\b\d+(?:\.\d+)?(?:pt|em|ex|cm|mm|in|\\textwidth|\\linewidth)\b", " ", num_text)
    raw_nums = re.findall(r"(?<![A-Za-z_])[-+]?\d+(?:,\d{3})*(?:\.\d+)?(?:[eE][-+]?\d+)?%?", num_text)
    nums = [n.replace(",", "") for n in raw_nums]

    return {
        "citations": collections.Counter(cites),
        "refs": collections.Counter(refs),
        "numbers": collections.Counter(nums),
    }


def diff_counters(orig: collections.Counter, rev: collections.Counter) -> Tuple[List[str], List[str]]:
    return list((orig - rev).elements()), list((rev - orig).elements())


# ---------------------------------------------------------------------------
# Non-AI NMT Back-Translation Engine (EN -> Pivot -> EN)
# ---------------------------------------------------------------------------

def _google_nmt_translate(text: str, src: str, dst: str, timeout: int = 12) -> str:
    """Call Google's non-LLM NMT endpoint via stdlib urllib (zero API key)."""
    if not text.strip():
        return text
    params = urllib.parse.urlencode({
        "client": "gtx",
        "sl": src,
        "tl": dst,
        "dt": "t",
        "q": text,
    })
    url = f"https://translate.googleapis.com/translate_a/single?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return "".join(seg[0] for seg in data[0] if seg and seg[0])


def _freeze_protected(text: str, keep_terms: List[str]) -> Tuple[str, Dict[str, str]]:
    """Replace citations, inline math, and user-specified terms with NMT-safe tokens."""
    mapping: Dict[str, str] = {}
    counter = 0

    def repl(match: re.Match) -> str:
        nonlocal counter
        token = f"XTERM{counter:03d}X"
        counter += 1
        mapping[token] = match.group(0)
        return token

    out = text
    # 1. LaTeX citations, refs, inline math
    out = re.sub(r"\\(?:cite[a-z]*|ref|eqref|autoref|cref)\*?(?:\[[^\]]*\])*\{[^}]*\}", repl, out)
    out = re.sub(r"\$[^$\n]+\$", repl, out)
    # 2. Author-year and bracket citations
    out = re.sub(r"\([A-Z][A-Za-z-]+(?:\s+(?:et\s+al\.|&\s+[A-Z][A-Za-z-]+|and\s+[A-Z][A-Za-z-]+))?,\s*(?:19|20)\d{2}[a-z]?\)", repl, out)
    out = re.sub(r"\[\s*\d+(?:\s*[-–,]\s*\d+)*\s*\]", repl, out)
    # 3. User-specified domain terms (longest first to avoid partial overlap)
    for term in sorted([t.strip() for t in keep_terms if t.strip()], key=len, reverse=True):
        out = re.sub(re.escape(term), repl, out, flags=re.IGNORECASE)

    return out, mapping


def _restore_protected(text: str, mapping: Dict[str, str]) -> str:
    out = text
    for token, original in mapping.items():
        # Handle occasional spaces NMT inserts around tokens or case drift
        out = re.sub(rf"\b{re.escape(token)}\b", lambda _m, o=original: o, out, flags=re.IGNORECASE)
    return out


def backtranslate_document(
    raw_text: str,
    pivots: List[str],
    keep_terms: List[str],
    delay_sec: float = 0.25,
) -> str:
    """
    Back-translate prose lines/paragraphs via non-AI NMT (EN -> pivot -> EN)
    while preserving headings, blank lines, citations, and protected terms.
    """
    out_lines: List[str] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        # Preserve blank lines, markdown/LaTeX headers, and short prompt headings untouched
        if (
            not stripped
            or stripped.startswith(("#", "\\", "%", "```"))
            or (len(stripped.split()) < 10 and not stripped.endswith((".", "!", "?")))
        ):
            out_lines.append(line)
            continue

        frozen, mapping = _freeze_protected(stripped, keep_terms)
        current = frozen
        for pivot in pivots:
            mid = _google_nmt_translate(current, "en", pivot)
            if delay_sec > 0:
                time.sleep(delay_sec)
            current = _google_nmt_translate(mid, pivot, "en")
            if delay_sec > 0:
                time.sleep(delay_sec)
        restored = _restore_protected(current, mapping)
        # Clean minor NMT spacing artifacts before punctuation
        restored = re.sub(r"\s+([,.;:!?])", r"\1", restored)
        out_lines.append(restored)
    return "\n".join(out_lines) + ("\n" if raw_text.endswith("\n") else "")


# ---------------------------------------------------------------------------
# Provenance Scrubbing
# ---------------------------------------------------------------------------

def scrub_text(text: str, ascii_punct: bool = False) -> Tuple[str, Dict[str, int]]:
    changes: Dict[str, int] = {}
    out = text
    for ch in ["\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad", "\u2060"]:
        cnt = out.count(ch)
        if cnt:
            out = out.replace(ch, "")
            changes[INVISIBLE_CHARS[ch]] = cnt
    for ch in ["\u00a0", "\u202f", "\u2009"]:
        cnt = out.count(ch)
        if cnt:
            out = out.replace(ch, " ")
            changes[INVISIBLE_CHARS[ch]] = cnt
    if ascii_punct:
        for src, dst in {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "--"}.items():
            cnt = out.count(src)
            if cnt:
                out = out.replace(src, dst)
                changes[f"PUNCT_U+{ord(src):04X}"] = cnt
    return out, changes


# ---------------------------------------------------------------------------
# CLI Output
# ---------------------------------------------------------------------------

def print_audit_report(report: Dict[str, Any], top_n: int) -> None:
    s = report["summary"]
    b = report["burstiness"]
    t = report["ai_tells"]
    p = report["provenance"]

    print("=" * 76)
    print(f"ACADEMIC DE-AIGC AUDIT v2.0 ({report['mode'].upper()})  |  RISK: {s['overall_risk_score']}/100 ({s['risk_level']})")
    print("=" * 76)
    print(f"Scope      : {s['total_paragraphs']} paragraphs | {s['total_sentences']} sentences | {s['total_words']} words")
    sub = s["subscores"]
    print(
        f"Sub-Scores : Burstiness/Sym={sub['burstiness_and_symmetry']} | "
        f"Lexical/LLM-ese={sub['lexical_and_llm_ese']} | "
        f"DeepSyntax={sub['deep_syntax_and_templates']} | "
        f"Provenance={sub['provenance_invisible']}"
    )
    print("-" * 76)
    print("[1] Burstiness & Paragraph Symmetry (GPTZero 5.0b / Turnitin)")
    print(
        f"    Sent Mean={b['mean_sentence_len']}w | SD={b['sd_sentence_len']}w (>=7.0) | "
        f"CV={b['cv_sentence_len']} (>=0.35) | ParaLen CV={b['para_length_cv']} (>=0.25)"
    )
    print(
        f"    Range={b['min_sentence_len']}-{b['max_sentence_len']}w | "
        f"Flat(16-25w)={b['flat_zone_16_25w_pct']}% (<40%) | "
        f"Short(<=12w)={b['short_le_12w_pct']}% | Long(>=26w)={b['long_ge_26w_pct']}%"
    )
    print("-" * 76)
    print("[2] Deep AI-Tell Signals (GPTZero 5.0b / ZeroGPT / Turnitin)")
    print(f"    Tier-1 Buzzwords      : {t['tier1_buzzword_count']}  "
          + (", ".join(f"{w}({c})" for w, c in t["tier1_buzzwords_top"][:5]) if t["tier1_buzzwords_top"] else "(clean)"))
    print(f"    Abstract LLM-ese      : {t['abstract_llm_ese_count']}  "
          + (", ".join(f"{w}({c})" for w, c in t["abstract_llm_ese_top"][:5]) if t["abstract_llm_ese_top"] else "(clean)"))
    print(f"    Cliche Phrases        : {t['cliche_phrase_count']}")
    print(f"    Gerund-Led Sentences  : {t['gerund_opener_count']} ({t['gerund_opener_pct']}%, target <8%)")
    print(f"    AI-Humanizer Pivots   : {t['ai_pivot_trap_count']} {t['ai_pivot_traps'][:3]}")
    print(f"    Transition Openers    : {t['transition_opener_count']} ({t['transition_opener_pct']}%)")
    print(f"    Participial Tails     : {t['participial_tail_count']} | Rule-of-Three: {t['rule_of_three_count']} | Em-Dashes: {t['em_dash_count']}")
    print(f"    Summary/Future Closers: {t['summary_closer_paragraphs']}/{s['total_paragraphs']}")
    print("-" * 76)
    print(f"[3] Top {top_n} Highest-Risk Paragraphs")
    ranked = sorted(report["paragraphs"], key=lambda x: x["risk_score"], reverse=True)[:top_n]
    for pr in ranked:
        print(f"    P{pr['index']:02d} [Score {pr['risk_score']:4.1f} | {pr['word_count']}w, {pr['sentence_count']}s, SD={pr['sd_sent_len']}] \"{pr['excerpt']}\"")
        if pr["reasons"]:
            print(f"        -> {'; '.join(pr['reasons'])}")
    print("=" * 76)


def main() -> int:
    parser = argparse.ArgumentParser(description="Academic De-AIGC Audit v2.0")
    subparsers = parser.add_subparsers(dest="cmd", required=True)

    p_audit = subparsers.add_parser("audit")
    p_audit.add_argument("file", type=Path)
    p_audit.add_argument("--mode", choices=["academic", "reflective"], default="academic")
    p_audit.add_argument("--top", type=int, default=5)
    p_audit.add_argument("--json", action="store_true")

    p_verify = subparsers.add_parser("verify")
    p_verify.add_argument("original", type=Path)
    p_verify.add_argument("revised", type=Path)
    p_verify.add_argument("--mode", choices=["academic", "reflective"], default="academic")
    p_verify.add_argument("--json", action="store_true")

    p_scrub = subparsers.add_parser("scrub")
    p_scrub.add_argument("input", type=Path)
    p_scrub.add_argument("-o", "--output", type=Path)
    p_scrub.add_argument("--ascii-punct", action="store_true")

    p_bt = subparsers.add_parser(
        "backtranslate",
        help="Non-AI NMT back-translation (EN -> pivot -> EN) to break LLM token probability.",
    )
    p_bt.add_argument("input", type=Path, help="Input .txt / .md / .tex file")
    p_bt.add_argument("-o", "--output", type=Path, required=True, help="Output file path")
    p_bt.add_argument(
        "--pivot",
        default="zh-CN",
        help="Pivot language(s), comma-separated (e.g., zh-CN, de, ja, fr). Default: zh-CN",
    )
    p_bt.add_argument(
        "--keep",
        default="",
        help="Comma-separated domain terms to freeze during translation (e.g., '5W1H,Order of Precedence')",
    )

    args = parser.parse_args()

    if args.cmd == "audit":
        raw, ext = read_document(args.file)
        report = analyze_document(raw, ext, mode=args.mode)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print_audit_report(report, args.top)
        return 0

    if args.cmd == "verify":
        raw_orig, ext_orig = read_document(args.original)
        raw_rev, ext_rev = read_document(args.revised)
        rep_orig = analyze_document(raw_orig, ext_orig, mode=args.mode)
        rep_rev = analyze_document(raw_rev, ext_rev, mode=args.mode)
        tok_orig = extract_protected_tokens(raw_orig, ext_orig)
        tok_rev = extract_protected_tokens(raw_rev, ext_rev)

        miss_cites, _ = diff_counters(tok_orig["citations"], tok_rev["citations"])
        miss_refs, _ = diff_counters(tok_orig["refs"], tok_rev["refs"])
        miss_nums, _ = diff_counters(tok_orig["numbers"], tok_rev["numbers"])
        integrity_ok = (len(miss_cites) == 0 and len(miss_refs) == 0 and len(miss_nums) == 0)

        d = {
            "risk_score": [rep_orig["summary"]["overall_risk_score"], rep_rev["summary"]["overall_risk_score"]],
            "sd_sent": [rep_orig["burstiness"]["sd_sentence_len"], rep_rev["burstiness"]["sd_sentence_len"]],
            "cv_sent": [rep_orig["burstiness"]["cv_sentence_len"], rep_rev["burstiness"]["cv_sentence_len"]],
            "para_cv": [rep_orig["burstiness"]["para_length_cv"], rep_rev["burstiness"]["para_length_cv"]],
            "llm_ese": [rep_orig["ai_tells"]["abstract_llm_ese_count"], rep_rev["ai_tells"]["abstract_llm_ese_count"]],
            "gerund_pct": [rep_orig["ai_tells"]["gerund_opener_pct"], rep_rev["ai_tells"]["gerund_opener_pct"]],
            "pivot_traps": [rep_orig["ai_tells"]["ai_pivot_trap_count"], rep_rev["ai_tells"]["ai_pivot_trap_count"]],
            "rule3": [rep_orig["ai_tells"]["rule_of_three_count"], rep_rev["ai_tells"]["rule_of_three_count"]],
            "em_dashes": [rep_orig["ai_tells"]["em_dash_count"], rep_rev["ai_tells"]["em_dash_count"]],
        }
        if args.json:
            print(json.dumps({"integrity_passed": integrity_ok, "missing": {"citations": miss_cites, "refs": miss_refs, "numbers": miss_nums}, "delta": d}, indent=2))
        else:
            print("=" * 76)
            print(f"VERIFICATION GATE v2.0  |  INTEGRITY: {'PASS' if integrity_ok else 'FAIL'}")
            print("=" * 76)
            print(f"  Overall Risk Score  : {d['risk_score'][0]:>5} -> {d['risk_score'][1]:<5}")
            print(f"  Sentence SD / CV    : {d['sd_sent'][0]:>4} / {d['cv_sent'][0]:<5} -> {d['sd_sent'][1]:>4} / {d['cv_sent'][1]:<5}")
            print(f"  Para Length CV      : {d['para_cv'][0]:>5} -> {d['para_cv'][1]:<5} (target >=0.25)")
            print(f"  Abstract LLM-ese    : {d['llm_ese'][0]:>5} -> {d['llm_ese'][1]:<5}")
            print(f"  Gerund Openers %    : {d['gerund_pct'][0]:>4}% -> {d['gerund_pct'][1]:<4}% (target <8%)")
            print(f"  AI-Pivot Traps      : {d['pivot_traps'][0]:>5} -> {d['pivot_traps'][1]:<5}")
            print(f"  Rule-of-Three / —   : {d['rule3'][0]} / {d['em_dashes'][0]} -> {d['rule3'][1]} / {d['em_dashes'][1]}")
            print("-" * 76)
            print(f"  Missing Citations={len(miss_cites)} | Refs={len(miss_refs)} | Numbers={len(miss_nums)}")
            print("=" * 76)
        return 0 if integrity_ok else 2

    if args.cmd == "scrub":
        if args.input.suffix.lower() == ".docx":
            print("Error: scrub operates on plain text, Markdown, or LaTeX files.", file=sys.stderr)
            return 1
        raw = args.input.read_text(encoding="utf-8", errors="replace")
        cleaned, changes = scrub_text(raw, ascii_punct=args.ascii_punct)
        out_path = args.output or args.input
        out_path.write_text(cleaned, encoding="utf-8")
        print(f"Scrubbed -> {out_path} | Changes: {changes or 'None'}")
        return 0

    if args.cmd == "backtranslate":
        if args.input.suffix.lower() == ".docx":
            print("Error: backtranslate operates on plain text, Markdown, or LaTeX files.", file=sys.stderr)
            return 1
        raw = args.input.read_text(encoding="utf-8", errors="replace")
        pivots = [p.strip() for p in args.pivot.split(",") if p.strip()]
        keep_terms = [k.strip() for k in args.keep.split(",") if k.strip()]
        print(f"Running non-AI NMT back-translation (EN -> {' -> '.join(pivots)} -> EN)...")
        translated = backtranslate_document(raw, pivots=pivots, keep_terms=keep_terms)
        args.output.write_text(translated, encoding="utf-8")
        print(f"Back-translated -> {args.output} (protected {len(keep_terms)} custom terms)")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
