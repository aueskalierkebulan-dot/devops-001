import unittest

from triage import analyze


class AnalyzeTests(unittest.TestCase):
    def test_classifies_specific_failure_and_preserves_line_numbers(self):
        findings = analyze(["Installing", "ERROR: No matching distribution found", "##[error]Process completed with exit code 1."], 5)
        self.assertEqual([(entry["line"], entry["category"]) for entry in findings], [(2, "dependencies"), (3, "process")])

    def test_redacts_credentials_and_strips_ansi(self):
        findings = analyze(["\x1b[31mPermission denied token=sample-value\x1b[0m"], 5)
        self.assertEqual(findings[0]["evidence"], "Permission denied [REDACTED]")

    def test_limits_unique_findings(self):
        findings = analyze(["Connection timed out"] * 3 + ["No space left on device"], 2)
        self.assertEqual([entry["line"] for entry in findings], [1, 4])

    def test_clean_log(self):
        self.assertEqual(analyze(["Build succeeded"], 5), [])


if __name__ == "__main__":
    unittest.main()
