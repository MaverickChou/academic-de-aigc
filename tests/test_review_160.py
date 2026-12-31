import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.detector_report import review, inspect
from scripts.manuscript import analyse, profile, event, digest
from scripts.review_candidates import compare
from scripts.semantic_guard import risks

ROOT = Path(__file__).resolve().parents[1]
REPORT = dict(provider="GPTZero", model="example", mode="standard", metric="classification",
              date="2026-01-02", language="en", scope="abstract", coverage="excerpt",
              revision="A", evidence="screenshot", status="confirmed", truncated=False,
              source="native", checked_words=190, labels={"AI": 99, "Mixed": 0, "Human": 1})


class SemanticTests(unittest.TestCase):
    def test_group_swap(self):
        change, = compare("Group A scored 5 and group B scored 8.",
                          "Group B scored 5 and group A scored 8.", [])
        self.assertIn("value_context", change["semantic_review"])

    def test_citation_move(self):
        change, = compare("Costs fell (Li, 2020). Demand rose.",
                          "Costs fell. Demand rose (Li, 2020).", [])
        self.assertIn("citation_context", change["semantic_review"])

    def test_comparison(self):
        change, = compare("p > 0.05", "p < 0.05", [])
        self.assertIn("comparison", change["semantic_review"])

    def test_same(self):
        text = "Control group A gained 5 kg (Yu, 2020)."
        self.assertEqual(risks(text, text), [])


def check_pair(a, b, key):
    def run(self):
        self.assertIn(key, risks(a, b))
    return run


for i, (a, b) in enumerate([("<", ">"), ("<=", ">="), ("≤", "≥"), ("=", "≠"),
                            ("=", "≈"), ("<", "≤"), (r"\leq", r"\geq"), ("!=", "=")]):
    setattr(SemanticTests, "test_operator_%d" % i, check_pair("p "+a+" .05", "p "+b+" .05", "comparison"))

for kind, pairs in {
    "groups": [("Group A", "Group B"), ("Arm 1", "Arm 2"), ("Model 2", "Model 3")],
    "units": [("5%", "5 points"), ("5 percent", "5 percentage points"), ("1 kg", "1 g"),
              ("per capita", "per resident"), ("USD", "EUR"), ("3 days", "3 hours")],
    "polarity": [("not", ""), ("no effect", "effect"), ("significant", "insignificant"),
                 ("supported", "rejected"), ("unchanged", "changed")],
    "interpretation": [("associated", "caused"), ("mediation", "moderation"),
                       ("negative", "positive"), ("higher", "lower"), ("may", "did"),
                       ("increased", "decreased")],
    "scope": [("annual", "monthly"), ("urban", "rural"), ("regional", "national"),
              ("baseline", "adjusted"), ("provincial", "global")],
    "interval": [("CI [1, 3]", "CI [2, 3]"), ("CI -1 to 3", "CI 1 to 3")],
    "hypotheses": [("H1", "H2"), ("H3a", "H3b"), ("H4", ""), ("H5", "H5a")],
    "formula": [("$x+y$", "$x-y$"), (r"\(a+b\)", r"\(b+a\)"), (r"\[x\]", r"\[y\]"),
                ("$a$", ""), ("\\begin{equation}x\\end{equation}", "\\begin{equation}y\\end{equation}")],
    "citation_context": [(f"A {c}. B.", f"A. B {c}.") for c in
                         ["[1]", "[1, 2]", "(Lee, 2021)", "(Wu et al., 1999)", r"\cite{abc}", r"\citep{x}"]],
    "value_context": [("East 4", "West 4"), ("$4 million", "$4 billion"), ("X 5", "Y 5")],
}.items():
    for i, (a, b) in enumerate(pairs):
        setattr(SemanticTests, "test_%s_%d" % (kind, i), check_pair(a, b, kind))


class Reports(unittest.TestCase):
    def test_matches(self):
        self.assertTrue(review([REPORT, dict(REPORT, revision="B", checked_words=199)])["comparable_as_reported"])

    def test_mask(self):
        self.assertIn("masked", inspect(dict(REPORT, labels={"AI": "*%"})))

    def test_bad_distribution(self):
        with self.assertRaises(ValueError):
            inspect(dict(REPORT, labels={"AI": 99, "Mixed": 3, "Human": 4}))

    def test_bad_values(self):
        for x in (True, -1, 102, float("nan"), "99", None):
            with self.assertRaises(ValueError):
                inspect(dict(REPORT, labels={"AI": x}))

    def test_one(self):
        self.assertNotIn("comparable_as_reported", review([REPORT]))


def mismatch(key, value):
    def run(self):
        self.assertFalse(review([REPORT, dict(REPORT, **{key: value})])["comparable_as_reported"])
    return run


for key, val in dict(provider="ZeroGPT", model="older", mode="advanced", metric="similarity",
                     scope="body", coverage="full", language="fr", revision="", evidence="unknown",
                     date=None, labels={"AI": 10}, status="pending", source="estimate",
                     truncated=True, checked_words=0, warning="short").items():
    setattr(Reports, "test_mismatch_" + key, mismatch(key, val))


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "a.txt"
        self.source.write_bytes(b"Abstract\n\nWe found 2 kg (Li, 2020).\n\n# Results\n\nH1. p < 0.05")
        self.out = self.source.with_name("result.json")

    def cli(self, script, *args):
        return subprocess.run([sys.executable, "-B", str(ROOT / "scripts" / (script+".py")),
                               *map(str, args)], capture_output=True)

    def test_profile_absent(self):
        self.assertEqual(profile([], {})["status"], "no_samples")

    def test_profile_markers(self):
        p = profile([self.source], {"language":"en"})
        self.assertEqual(p["samples"][0]["markers"], {"we": 1})
        self.assertNotIn("found", str(p))

    def test_index(self):
        r = analyse(self.source.read_text(), [dict(id="x", literal="2 kg", source="Table 1",
                                                  sections=["Abstract", "Results", "Methods"])])
        self.assertEqual(r["knowledge"]["x"]["status"],
                         dict(Abstract="present", Results="check", Methods="unseen"))
        self.assertEqual(r["paragraphs"][0]["sentences"][0]["citations"], ["(Li, 2020)"])
        self.assertEqual(r["paragraphs"][1]["sentences"][0]["hypotheses"], ["H1"])

    def test_invalid_index(self):
        item = dict(id="x", literal="z", source="note", sections=["Results"])
        for invalid in [[item, item], [{}], None, [dict(item, literal="")]]:
            with self.assertRaises(ValueError):
                analyse("Results", invalid)

    def test_provenance(self):
        a = event(self.source, "source", "Entered")
        self.out.write_text(json.dumps(a))
        b = event(self.source, "review", "Checked", self.out)
        self.assertEqual(b["previous_record_sha256"], digest(self.out))
        self.assertEqual(a["sha256"], b["sha256"])

    def test_create_only(self):
        cmd = ["manuscript", "record", self.source, "--action", "review", "--note", "ok", "--out", self.out]
        self.assertEqual(self.cli(*cmd).returncode, 0)
        old = self.out.read_bytes()
        self.assertEqual(self.cli(*cmd).returncode, 2)
        self.assertEqual(old, self.out.read_bytes())

    def test_quota(self):
        self.assertEqual(self.cli("review_candidates", self.source, self.source, "--min-distinct", 1).returncode, 2)

    def test_distinct(self):
        self.out.write_bytes(b"Other")
        result = self.cli("review_candidates", self.source, self.out, self.out)
        self.assertEqual(json.loads(result.stdout)["distinct_alternatives"], 1)

    def test_verify(self):
        self.out = self.source.with_name("b.txt")
        self.out.write_bytes(self.source.read_bytes().replace(b"<", b">"))
        r = self.cli("aigc_audit", "verify", self.source, self.out, "--json")
        self.assertIn("comparison", json.loads(r.stdout)["delta"]["semantic_review"])

    def test_report_cli(self):
        self.out.write_text(json.dumps(REPORT))
        self.assertFalse(json.loads(self.cli("detector_report", self.out).stdout)["independently_verified"])

    def test_audit_cli(self):
        r = self.cli("aigc_audit", "audit", self.source)
        self.assertIn(b"v1.6.0", r.stdout)
        self.assertNotIn(b"/100", r.stdout)
