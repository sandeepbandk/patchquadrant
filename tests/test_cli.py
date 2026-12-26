"""Smoke tests against the installed package, from outside the source directory."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class CommandTests(unittest.TestCase):
    def invoke(self, code, *args):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [sys.executable, "-m", "patchquadrant", "--json", *args],
                cwd=cwd, capture_output=True, text=True, timeout=20
            )
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def matrix(self, prefix):
        args = []
        for cell in ("baseline", "replay", "compat", "candidate"):
            name = cell if cell == "baseline" else prefix + cell
            args.extend(["--" + cell, str(EXAMPLES / (name + ".xml"))])
        return args

    def test_demo_blocks(self):
        report = self.invoke(1, "--demo")
        self.assertEqual(report["status"], "BLOCK")
        self.assertEqual(report["transitions"], 1)

    def test_supported_fix(self):
        report = self.invoke(0, *self.matrix("good_"), "--expect", "test", "empty_input")
        self.assertEqual(report["status"], "SUPPORTED")

    def test_wrong_expectation(self):
        report = self.invoke(3, *self.matrix("good_"), "--expect", "test", "another_bug")
        self.assertEqual(report["unmet_expectations"], [["test", "another_bug"]])

    def test_missing_report(self):
        self.assertEqual(self.invoke(2)["status"], "ERROR")

    def test_missing_baseline_file(self):
        report = self.invoke(2, "--baseline", "missing.xml")
        self.assertEqual(report["status"], "ERROR")
        self.assertTrue(report["reason"])
