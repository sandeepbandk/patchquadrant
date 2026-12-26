import unittest
from pathlib import Path
from patchquadrant import CELLS, combine, compare, parse, demo

EX = Path(__file__).resolve().parents[1] / "examples"


def evaluate(*values):
    return compare({k: {("", "constant"): "pass", **({("A", "check"): v} if v else {})}
                    for k, v in zip(CELLS, values)})


def fixture(good=False):
    return compare({k: parse((EX / (("good_" if good and k != "baseline" else "") + k + ".xml")).read_bytes())
                    for k in CELLS})


class AuditTests(unittest.TestCase):
    def test_pytest_pass_and_skip_keep_distinct_outcomes(self):
        fixture = Path(__file__).parent / "fixtures" / "pytest_pass_skip.xml"
        outcomes = parse(fixture.read_bytes())
        self.assertEqual(outcomes, {
            ("synthetic", "test_pass"): "pass",
            ("synthetic", "test_skip"): "skipped",
        })


    def test_bad_node_fix(self):
        self.assertEqual(fixture()["status"], "BLOCK")

    def test_good_node_fix(self):
        self.assertEqual(fixture(True)["status"], "SUPPORTED")

    def test_regression_beats_transition(self):
        result = demo()
        self.assertEqual((result["status"], result["transitions"]), ("BLOCK", 1))

    def test_no_transition(self):
        self.assertEqual(evaluate("pass", "pass", "pass", "pass")["status"], "REVIEW")

    def test_new_reproducer(self):
        self.assertEqual(evaluate(None, "failure", None, "pass")["status"], "SUPPORTED")

    def test_changed_discovery(self):
        self.assertEqual(evaluate("pass", "failure", None, "pass")["status"], "REVIEW")

    def test_lost_test(self):
        report = evaluate("pass", None, "pass", None)
        self.assertIn("lost_or_renamed_check", report["findings"][0]["reasons"])

    def test_skipped(self):
        self.assertEqual(evaluate("pass", "failure", "pass", "skipped")["status"], "REVIEW")

    def test_setup_error_is_not_reproduction(self):
        self.assertEqual(evaluate(None, "error", None, "pass")["transitions"], 0)

    def test_candidate_error(self):
        self.assertEqual(evaluate("pass", "pass", "pass", "error")["status"], "BLOCK")

    def test_changed_results(self):
        self.assertEqual(combine([{"a":"pass"}, {"a":"failure"}]), {"a":"unstable"})
        self.assertEqual(combine([{"a":"pass"}, {"b":"pass"}])["a"], "unstable")

    def test_unstable(self):
        self.assertEqual(evaluate("pass","failure","unstable","pass")["status"], "REVIEW")

    def test_namespaced(self):
        self.assertEqual(parse(b'<testsuite xmlns="urn:test"><testcase name="x"/></testsuite>'),
                         {("", "x"): "pass"})

    def test_invalid_reports(self):
        for xml in [b'<testsuite/>', b'<other/>',
                    b'<testsuite><testcase name="a"/><testcase name="a"/></testsuite>',
                    b'<testsuite><testcase name="a"><flakyFailure/></testcase></testsuite>',
                    b'<testsuite tests="3"><testcase name="a"/></testsuite>',
                    b'<!DOCTYPE x><testsuite><testcase name="a"/></testsuite>',
                    b'<testsuite><testcase name="a" skipped="true"/></testsuite>']:
            with self.subTest(xml=xml), self.assertRaises(ValueError):
                parse(xml)

    def test_no_failure_body_in_report(self):
        self.assertNotIn("ERR_TEST_FAILURE", str(fixture()))

    def test_specific_bug_required(self):
        cells = {k: parse((EX / (("good_" if k != "baseline" else "") + k + ".xml")).read_bytes())
                 for k in CELLS}
        self.assertEqual(compare(cells, [("test","empty_input")])["status"], "SUPPORTED")
        self.assertEqual(compare(cells, [("test","unrelated")])["status"], "REVIEW")

    def test_python_reports(self):
        cells = {k: parse((EX / ("python_" + k + ".xml")).read_bytes()) for k in CELLS}
        self.assertEqual(compare(cells)["status"], "BLOCK")
