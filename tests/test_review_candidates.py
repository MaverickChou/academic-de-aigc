import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.review_candidates import compare


class CandidateTests(unittest.TestCase):
    def test_changed_claim_and_units(self):
        a = "Intro\n\nRates may be associated with a 3% rise (Yu, 2021)."
        b = "Intro\n\nRates caused a 3 percentage point fall (Li, 2021)."
        change, = compare(a, b, ["Rates may"])
        self.assertEqual(change["before"], [2])
        self.assertEqual(set(change["review"]), {
            "claim", "uncertainty", "values", "references", "terms", "direction"})

    def test_order_and_insertions(self):
        self.assertIn("values", compare("A 1 B 2", "A 2 B 1", [])[0]["review"])
        self.assertEqual(compare("a", "a\n\nb", [])[0]["before"], [])
        self.assertEqual(compare("a\n\nb", "a", [])[0]["after"], [])
        self.assertEqual(compare("a", "a", []), [])

    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, b, c, out = [root / name for name in ("a", "b", "c", "out")]
            a.write_bytes(b"secret\r\n")
            b.write_bytes(b"secret\n")
            c.write_bytes(b"alternative")
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1] /
                   "scripts/review_candidates.py"), str(a), str(b), str(c)]
            def run(*flags):
                return subprocess.run(cmd + list(flags), capture_output=True)
            self.assertNotEqual(run("--selected", "1").returncode, 0)
            self.assertNotEqual(run("--selected", "3", "--reason", "x").returncode, 0)
            self.assertEqual(run("--selected", "0", "--reason", "clear", "--out", str(out)).returncode, 0)
            data = out.read_bytes()
            self.assertNotIn(b"secret", data)
            self.assertEqual(json.loads(data)["files"][1]["duplicate_of"], 0)
            self.assertEqual(json.loads(data)["selected"], 0)
            self.assertNotEqual(run("--out", str(out)).returncode, 0)
            self.assertEqual(data, out.read_bytes())
            self.assertEqual(a.read_bytes(), b"secret\r\n")
