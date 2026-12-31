import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ReportScopeTest(unittest.TestCase):
    def compare(self, a, b, *flags):
        with tempfile.TemporaryDirectory() as folder:
            files = [Path(folder) / name for name in ("a.txt", "b.txt")]
            for path, data in zip(files, (a, b)):
                path.write_bytes(data)
            script = Path(__file__).resolve().parents[1] / "scripts" / "report_scope.py"
            return subprocess.run([sys.executable, str(script), *files, *flags],
                                  capture_output=True, text=True)

    def test_normalisation(self):
        result = self.compare(b"\xef\xbb\xbfprivate\r\n", b"private\n")
        self.assertTrue(json.loads(result.stdout)["same_normalised_text"])
        self.assertNotIn("private", result.stdout)

    def test_rounding_and_scope(self):
        data = json.loads(self.compare(b"a", b"a b", "--first", "62,18,20",
                                       "--second", "65,15,20").stdout)
        self.assertFalse(data["same_normalised_text"])
        self.assertTrue(data["same_displayed_ai"])
        self.assertFalse(data["same_displayed_distribution"])
        self.assertEqual(data["local_inputs"][1]["words"], 2)

    def test_invalid_inputs(self):
        self.assertEqual(self.compare(b"", b"x").returncode, 2)
        self.assertEqual(self.compare(b"x", b"x", "--first", "1,2,97").returncode, 2)
        self.assertEqual(self.compare(b"x", b"x", "--first", "1,2,50",
                                      "--second", "0,0,100").returncode, 2)
