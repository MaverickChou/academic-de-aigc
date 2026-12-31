#!/usr/bin/env python3
"""Unit tests for scripts/aigc_audit.py (zero third-party dependencies)."""

from __future__ import annotations

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import aigc_audit as mod  # noqa: E402


class TestLatexAndSentenceSplitting(unittest.TestCase):
    def test_latex_preserves_numeric_percent_and_strips_comments(self) -> None:
        tex = (
            "% Leading comment should be stripped\n"
            "\\begin{document}\n"
            "Accuracy improved by 4.2% (p < 0.01) across 1,240 scans \\cite{smith2023}. % inline comment\n"
            "\\begin{equation} E = mc^2 \\end{equation}\n"
            "Second sentence confirms stability.\n"
            "\\end{document}\n"
        )
        prose = mod.strip_latex_to_prose(tex)
        self.assertIn("4.2%", prose)
        self.assertIn("Second sentence confirms stability.", prose)
        self.assertNotIn("Leading comment", prose)
        self.assertNotIn("inline comment", prose)
        self.assertNotIn("mc^2", prose)

    def test_abbreviation_aware_sentence_splitter(self) -> None:
        text = (
            "Smith et al. reported a 0.05 threshold (e.g. Fig. 1) in their study. "
            "Dr. Lee confirmed the result on 120 samples."
        )
        sents = mod.split_sentences(text)
        self.assertEqual(len(sents), 2)
        self.assertTrue(sents[0].startswith("Smith et al."))
        self.assertTrue(sents[1].startswith("Dr. Lee"))


class TestAuditHeuristics(unittest.TestCase):
    def test_detects_deep_ai_signals_and_includes_disclaimer(self) -> None:
        ai_text = (
            "In recent years, deep models have garnered significant attention in the realm of healthcare—delving into "
            "intricate patterns, thereby underscoring pivotal outcomes. "
            "That realization surprised me. "
            "Working through task ownership and lock down logistics ensures deliverables are completed smoothly.\n\n"
            "Furthermore, it is worth noting that this framework improves accuracy, efficiency, and scalability. "
            "Overall, these findings highlight the importance of holistic approaches."
        )
        report = mod.analyze_document(ai_text, ".txt", mode="academic")
        self.assertIn("NOT equivalent", report["disclaimer"])
        self.assertNotIn("heuristic_signal_score", report["summary"])
        self.assertGreater(report["sentence_length"]["mean_sentence_len"], 0)
        self.assertGreater(report["ai_tells"]["tier1_buzzword_count"], 0)
        self.assertGreater(report["ai_tells"]["abstract_llm_ese_count"], 0)
        self.assertEqual(report["ai_tells"]["ai_pivot_trap_count"], 1)
        self.assertEqual(report["ai_tells"]["em_dash_count"], 1)
        self.assertGreaterEqual(report["ai_tells"]["gerund_opener_count"], 1)

    def test_detects_academic_abstract_infinitive_opener_and_implication_closer(self) -> None:
        abstract = (
            "To differentiate between these two pathways, a survey will be distributed to 300 employees. "
            "The findings from this enterprise will help clarify which pathway dominates and guide future budgets."
        )
        report = mod.analyze_document(abstract, ".txt", mode="academic")
        para = report["paragraphs"][0]
        self.assertEqual(len(para["infinitive_openers"]), 1)
        self.assertTrue(para["summary_closer"])
        self.assertIn("not a detector threshold", report["short_text_warning"])


class TestVerifyAndSemanticGuardrails(unittest.TestCase):
    def test_verify_cli_passes_when_intact_and_fails_on_missing_number_or_term(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p_orig = Path(tmp) / "orig.tex"
            p_ok = Path(tmp) / "ok.tex"
            p_bad = Path(tmp) / "bad.tex"

            p_orig.write_text(
                "Our 5W1H plan cut errors by 12.5% across 40 trials \\cite{doe2024} (see \\ref{tab:1}).",
                encoding="utf-8",
            )
            p_ok.write_text(
                "Using 5W1H reduced mistakes by 12.5% over 40 trials \\cite{doe2024} in \\ref{tab:1}.",
                encoding="utf-8",
            )
            p_bad.write_text(
                "Using the method reduced mistakes across 40 trials \\cite{doe2024} in \\ref{tab:1}.",
                encoding="utf-8",
            )

            rc_ok = mod.main(["verify", str(p_orig), str(p_ok), "--keep", "5W1H", "--json"])
            rc_bad = mod.main(["verify", str(p_orig), str(p_bad), "--keep", "5W1H", "--json"])
            self.assertEqual(rc_ok, 0)
            self.assertEqual(rc_bad, 2)

    def test_semantic_guardrails_flag_negation_flip_and_drift(self) -> None:
        orig = (
            "The intervention did not produce a significant gain, and patients did not report fewer symptoms "
            "without prior coaching. Neither cohort showed an insignificant decline."
        )
        flipped = (
            "The intervention produced a strong gain, and patients reported better outcomes with coaching. "
            "Both cohorts showed a clear rise."
        )
        sem = mod.evaluate_semantic_guardrails(orig, flipped, keep_terms=["coaching"])
        self.assertGreater(sem["negation_counts"][0], sem["negation_counts"][1])
        self.assertTrue(any("Negation polarity shift" in w for w in sem["warnings"]))
        self.assertEqual(sem["missing_keep_terms"], [])


class TestScrubAndDocxExtraction(unittest.TestCase):
    def test_scrub_removes_invisible_chars_and_smart_quotes(self) -> None:
        dirty = "Hello\u200b world\u00a0with \u201csmart\u201d quotes\u00ad."
        clean, changes = mod.scrub_text(dirty, ascii_punct=True)
        self.assertEqual(clean, 'Hello world with "smart" quotes.')
        self.assertIn("ZERO_WIDTH_SPACE", changes)
        self.assertIn("NO_BREAK_SPACE", changes)
        self.assertIn("SOFT_HYPHEN", changes)

    def test_extract_docx_text_stdlib(self) -> None:
        xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body>"
            "<w:p><w:r><w:t>First academic paragraph with 95% accuracy.</w:t></w:r></w:p>"
            "<w:p><w:r><w:t>Second paragraph citing (Smith, 2024).</w:t></w:r></w:p>"
            "</w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            docx_path = Path(tmp) / "sample.docx"
            with zipfile.ZipFile(docx_path, "w") as zf:
                zf.writestr("word/document.xml", xml)
            raw, ext = mod.read_document(docx_path)
            self.assertEqual(ext, ".docx")
            self.assertIn("First academic paragraph with 95% accuracy.", raw)
            self.assertIn("(Smith, 2024)", raw)


class TestBacktranslateMocked(unittest.TestCase):
    def test_freeze_restore_and_batch_backtranslation(self) -> None:
        doc = (
            "Topic 1: Intro\n"
            "We tested 5W1H with $x > 0$ and \\cite{lin2024} across the whole semester in class.\n\n"
            "Our Chinese Zodiac Culture Booth ran smoothly with twelve posters ready on time.\n"
        )

        def fake_translate(text: str, src: str, dst: str, provider: str = "auto") -> str:
            # Round-trip mock preserving sentinels and XTERM placeholders
            return text.replace("smoothly", "well") if dst == "en" else text

        with mock.patch.object(mod, "translate_text", side_effect=fake_translate):
            out = mod.backtranslate_document(
                doc,
                pivots=["zh-CN"],
                keep_terms=["5W1H", "Chinese Zodiac Culture Booth"],
                provider="google",
                delay_sec=0.0,
            )

        self.assertIn("Topic 1: Intro", out)
        self.assertIn("5W1H", out)
        self.assertIn("$x > 0$", out)
        self.assertIn("\\cite{lin2024}", out)
        self.assertIn("Chinese Zodiac Culture Booth", out)
        self.assertIn("ran well", out)
        self.assertNotIn("XTERM", out)

    def test_auto_provider_falls_back_to_mymemory(self) -> None:
        with mock.patch.dict(
            mod.PROVIDERS,
            {
                "google": mock.MagicMock(side_effect=RuntimeError("429 Too Many Requests")),
                "mymemory": mock.MagicMock(return_value="Fallback OK"),
            },
        ):
            res = mod.translate_text("Hello", "en", "zh-CN", provider="auto", retries=1, backoff=0.0)
            self.assertEqual(res, "Fallback OK")

    def test_freeze_never_nests_placeholders_with_numeric_terms(self) -> None:
        text = "In (Becker, 1964), 9,445 courses and 487,000 staff were funded."
        terms = mod._parse_keep_terms("9,445; 487,000; 00")
        frozen, mapping = mod._freeze_protected(text, terms)
        self.assertNotIn("XTERMXTERM", frozen)
        self.assertEqual(mod._restore_protected(frozen, mapping), text)

    def test_ollama_rewrite_preserves_frozen_terms_and_headings(self) -> None:
        doc = "Section 1\nChina Post funded 9,445 courses under human capital theory (Becker, 1964) across the firm.\n"

        def fake_gen(prompt: str, **kwargs: object) -> str:
            # Return the frozen paragraph line from prompt unchanged to verify token restoration
            return prompt.split("Paragraph:\n", 1)[1]

        with mock.patch.object(mod, "_ollama_generate", side_effect=fake_gen):
            out = mod.ollama_rewrite_document(doc, model="mistral", keep_terms=["China Post", "9,445"])
        self.assertIn("Section 1", out)
        self.assertIn("China Post", out)
        self.assertIn("9,445", out)
        self.assertIn("(Becker, 1964)", out)
        self.assertNotIn("XTERM", out)


if __name__ == "__main__":
    unittest.main()
