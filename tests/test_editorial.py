import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import aigc_audit as audit
from editorial import review, delta, genre
from revision_analysis import history
from document_structure import parse, body


def change(a, b, terms=()):
    return delta(a, b, review(a, terms=terms), review(b, terms=terms))


class EditorialTests(unittest.TestCase):
    def test_export_boundaries(self):
        text = "\n\n".join(["A Multiword Title", "1. Abstract", "Results vary.", "Keywords: old, new",
                             "2. Introduction", "Costs fell."] +
                            ["H%d. A claim." % i for i in range(1, 6)] + ["3. Methods", "Our sample was"])
        r = audit.analyze_document(text, ".txt")
        self.assertEqual(r["summary"]["total_paragraphs"], 2)
        self.assertEqual(sum(x["kind"] == "hypothesis" for x in r["excluded"]), 5)
        self.assertEqual(r["excluded"][-1]["kind"], "possible_fragment")

    def test_excluded_only(self):
        self.assertFalse(audit.analyze_document("H2. Costs fall.", ".txt")["paragraphs"])

    def test_math_references(self):
        s = "Results\n\n$$\ny = x\n$$\n\nPrices rose.\n\nReferences\n\nDoe (2010). Study."
        self.assertEqual([r["text"] for r in body(parse(s))], ["Prices rose."])

    def test_wrapping(self):
        self.assertEqual(len(body(parse("Prices rose\nin May."))), 1)
        self.assertFalse(body(parse("Prices rose\nin Ma")))

    def test_genre(self):
        self.assertEqual(genre("Annual sales."), "unknown")
        self.assertEqual(genre("Policy brief"), "policy")
        self.assertEqual(review("Policy brief.", "coursework")["genre"], "coursework")

    def test_terms(self):
        t = review("Tax reform and TAX reform. Tax reforms.", terms=["tax reform"])
        self.assertEqual(t["terms"]["tax reform"], {1: 2})
        self.assertIn("check_term tax reform", change("Tax reform.", "New policy.", ["tax reform"])["critical"])

    def test_literature(self):
        p = review("However, Smith (2018) used another index [4].")["paragraphs"][0]
        self.assertIn("disagreement", p["relation_cues"])
        self.assertIn("measurement", p["relation_cues"])
        self.assertEqual(len(p["citations"]), 2)

    def test_limits(self):
        p = review("Missing data may reflect measurement error.")["paragraphs"][0]
        self.assertEqual(set(p["qualification_cues"]), {"data", "measurement", "alternative"})

    def test_decision(self):
        r = review("Methods\n\nWe selected the index because records were incomplete.")
        self.assertEqual(r["decisions"][0]["line"], 3)
        self.assertTrue(r["decisions"][0]["rationale_cue"])
        self.assertTrue(review("We selected the index.")["review"])

    def test_evidence(self):
        self.assertTrue(review("This suggests a trade-off.")["review"])
        self.assertIn("citations", change("Lee (2018) found this.", "Lee found this.")["critical"])
        self.assertIn("units_or_polarity", change("Costs may fall.", "Costs fall.")["critical"])
        self.assertIn("protected_blocks", change("H1. Costs rise.", "H1. Costs fall.")["critical"])

    def test_no_style_penalty(self):
        self.assertFalse(audit.audit_paragraph("However, A, B and C vary. However, D, E and F vary. All six groups vary.", 1)["reasons"])

    def test_stalled(self):
        h = history(["a", "b", "c"], ["Costs rose.", "Costs increased.", "Costs went up."])
        self.assertIn("confirm_unresolved_writing_issue", h["reasons"])
        self.assertTrue(change("Costs rose.", "We found higher costs.")["changed_cues"])

    def test_rewrite_protection(self):
        s = "H1. The outcome increases.\n\nSales may rise by 4%.\n\nReferences\n\nLee (2010)."
        with patch.object(audit, "_ollama_generate", return_value="Sales rise by 8%.") as gen:
            self.assertEqual(audit.ollama_rewrite_document(s, "local", []), s)
            self.assertEqual(gen.call_count, 1)

    def test_translation_protection(self):
        lines = ["H1. The outcome increases.", "", "References", "Lee (2010)."]
        with patch.object(audit, "translate_text") as gen:
            self.assertEqual(audit.backtranslate_paragraphs(lines, ["fr"], []), lines)
            gen.assert_not_called()

    def test_markdown(self):
        text = "# Paper title\n\n## Abstract\n\nResults vary.\n\n## References\n\nLee (2021)."
        self.assertEqual(audit.analyze_document(text, ".md")["summary"]["total_paragraphs"], 1)

    def test_adjacent(self):
        text = "Smith (2010) found missing records.\n\nLee (2012) found missing records."
        self.assertEqual(len(review(text)["review"]), 2)

    def test_docx_mapping(self):
        from types import SimpleNamespace
        rows = ["Title", "Abstract", "Findings vary.", "H1. A claim.", "References", "Doe (2010)."]
        doc = SimpleNamespace(paragraphs=[SimpleNamespace(text=t) for t in rows])
        self.assertEqual(audit._docx_prose_indices(doc), {2})

    def test_subhead(self):
        s = "Introduction\n\nWe reviewed prices.\n\nMeasurement of Prices\n\nCosts rose."
        self.assertEqual([r["section"] for r in body(parse(s))], ["introduction", "measurement of prices"])

    def test_structure_change(self):
        self.assertIn("structure", change("Introduction\n\nCosts rose.", "Methods\n\nCosts rose.")["changed_cues"])

    def test_guard_author(self):
        self.assertTrue(any(audit.delta_guard("Costs fell (Lee, 2011).", "Costs fell (Xie, 2011).", [])))
