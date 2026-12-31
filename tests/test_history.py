import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.detector_report import review
from scripts.history import page
from scripts.revision_analysis import distance, history, metrics, outline, regression

R = dict(provider="ZeroGPT", metric="displayed percentage", labels={"AI GPT*":100},
         model="demo", mode="default", scope="excerpt", start=0, end=10000,
         checked_words=1500, language="en", coverage="excerpt", truncated=False,
         source="native", date="2026-01-01", revision="One", evidence="sample",
         status="confirmed", sha256="a"*64)


class Reports(unittest.TestCase):
    def test_zero(self):
        data = review([R])
        self.assertEqual(data["concerns"], [[]])
        self.assertIn("aggregation_unknown", data["evidence_notes"][0])

    def test_many(self):
        data = review([R, dict(R, labels={"AI GPT*":98}), dict(R, sha256="b"*64), R])
        self.assertEqual(len(data["vs_first"]), 3)
        g, = data["repeat_groups"]
        self.assertEqual(g["indices"], [0, 1, 3])
        self.assertAlmostEqual(g["mean"], 298/3)
        self.assertAlmostEqual(g["population_sd"], (8/9)**.5)
        self.assertEqual(g["at_100"], 2)
        self.assertEqual(data["display_counts"][0]["at_100"], 3)

    def test_missing(self):
        x = R.copy()
        del x["sha256"]
        self.assertEqual(review([x,x])["repeat_groups"], [])

    def test_other_providers(self):
        for provider, metric, labels in [
            ("GPTZero","classification",{"AI":80, "Human":10,"Mixed":10}),
            ("T-Checker","displayed distribution",{"AI":80, "Human":10,"Mixed":10}),
            ("Turnitin","ai writing",{"AI":"*%"})]:
            data = review([dict(R, provider=provider, metric=metric, labels=labels)])
            self.assertEqual(data["concerns"][0], ["masked"] if provider=="Turnitin" else [])

    def test_declared(self):
        self.assertIn("check_drafts_and_source_history",
                      review([dict(R, origin="declared_human")])["evidence_notes"][0])

    def test_hash_check(self):
        digest = hashlib.sha256(b"abc").hexdigest()
        for value, mismatch in [(digest, False), ("b"*64, True)]:
            r = review([dict(R, end=3, sha256=value)])
            self.assertEqual(history(["One"], ["abcdef"], reports=r)["stop_automatic_revision"], mismatch)


def reject(update):
    def run(self):
        data = review([R, dict(R, **update)])
        self.assertFalse(data["comparable_as_reported"])
        self.assertEqual(data["repeat_groups"], [])
    return run


for key, update in dict(offset=dict(start=10000,end=20000), length=dict(checked_words=65),
                        count=dict(checked_characters=3), missing=dict(start=None),
                        reversed=dict(end=-2), boolean=dict(start=False), sha=dict(sha256="bad"),
                        metric=dict(metric="document confidence"), source=dict(source="estimate"),
                        model=dict(model="unknown"), masked=dict(labels={"AI GPT*":"*%"}),
                        labels=dict(labels={"AI":100}), provider=dict(provider="GPTZero")).items():
    setattr(Reports, "test_reject_" + key, reject(update))


class Analysis(unittest.TestCase):
    def test_distance(self):
        def ref(a,b):
            last = list(range(len(b)+1))
            for i,x in enumerate(a):
                row = [i+1]
                for j,y in enumerate(b):
                    row.append(min(last[j+1]+1, row[-1]+1, last[j]+(x!=y)))
                last = row
            return last[-1]
        strings = ["".join(s) for n in range(5) for s in product("xy",repeat=n)]
        for a,b in product(strings, repeat=2):
            self.assertEqual(distance(a,b), ref(a,b))
        self.assertEqual(distance("a"*120, "a"*119+"β"),1)

    def test_metrics(self):
        old = "Costs fell (Li, 2020).\n\nThey fell by 5 percent."
        m = metrics(old, old)
        self.assertEqual(len(m),8)
        for k,v in m.items():
            self.assertAlmostEqual(v, 0 if k=="levenshtein" else 1)
        self.assertIsNone(metrics("one","one")["five_word_retention"])
        self.assertAlmostEqual(metrics("a b", "b c")["jaccard"], 1/3)
        self.assertEqual(metrics("a","b")["tfidf_cosine"],0)
        self.assertEqual(metrics(old,"Costs fell.")["citations"],0)

    def test_location(self):
        r = outline("# Methods\n\nWe selected a sample.\n\n# Results\n\nSales rose but costs fell (Li, 2020).")
        c = r["claims"][-1]
        self.assertEqual(c["section"],"Results")
        self.assertEqual(c["location"],[2,1,2])
        self.assertEqual(c["citations"],["(Li, 2020)"])
        self.assertEqual(r["contribution_prompts"]["sample_choice"],[[1,1,1]])

    def test_stop(self):
        self.assertTrue(history(["A","B"],["a","a"])["stop_automatic_revision"])
        self.assertTrue(history(["A"],["a"],"score-only")["stop_automatic_revision"])
        self.assertIn("reports_not_comparable", history(["A"],["a"],
                      reports=review([dict(R,status="pending")]))["reasons"])
        self.assertFalse(history(["A"],["a"])["stop_automatic_revision"])

    def test_baseline(self):
        r = history(["A","B","C"],["Data may vary.","Data vary.","Data differ."])
        self.assertIn("resolve_evidence_flags", r["reasons"])
        self.assertIn("interpretation",r["versions"][-1]["baseline_review"]["flags"])

    def test_html(self):
        drafts = ["Hi <script>alert(9)</script>", "Hi all"]
        h = page(history(["a","<img>"],drafts,reports=review([R])),drafts)
        for token in ["<del>", "<ins>", "default-src 'none'", "ZeroGPT", "&lt;img&gt;"]:
            self.assertIn(token,h)
        self.assertNotIn("<script>",h)
        self.assertNotIn("<img>",h)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a,b,c = (root/n for n in ("a.txt","out.html","out.json"))
            a.write_bytes(b"Results\n\nGroup A gained 8.")
            cmd = [sys.executable,"-B",str(Path(__file__).resolve().parents[1]/"scripts/history.py"),
                   str(a),"--html",str(b),"--out",str(c)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(c.read_text())["versions"][0]["name"],"a.txt")
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
            self.assertEqual(a.read_bytes(),b"Results\n\nGroup A gained 8.")


def economic(term, category):
    def run(self):
        self.assertIn(category,regression(term,"none")["economic_changes"])
    return run


for term, category in [("year fixed effects","fixed_effects"), ("coefficient","coefficient"),
                       ("p < 0.05","p_value"), ("clustered","errors"), ("mediation","mechanism"),
                       ("moderation","mechanism"), ("threshold","mechanism"), ("bootstrap","resampling"),
                       ("ln","scale"), ("endogeneity","identification")]:
    setattr(Analysis, "test_" + term.split()[0], economic(term,category))
