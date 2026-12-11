"""Tests for prowler_ismsp_to_tasks.py using a synthetic Prowler 5.50.0-format fixture.

Run from the repository root:
  python3 -m unittest discover -s courses/cloud-security-cohort-09/week-04/scripts/tests -v
"""

from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import prowler_ismsp_to_tasks as tool  # noqa: E402

COMPLIANCE = HERE / "fixtures" / "sample_kisa_isms_p_2023_korean_aws.csv"
FINDINGS = HERE / "fixtures" / "sample_findings.csv"


class SummariseTest(unittest.TestCase):
    def setUp(self):
        rows = tool.read_csv(COMPLIANCE, tool.REQUIRED_COLUMNS)
        self.requirements, self.tasks = tool.summarise(rows, tool.load_severity(FINDINGS))

    def test_requirement_ids_are_stripped(self):
        self.assertIn("2.4.5", self.requirements)
        self.assertNotIn("2.4.5 ", self.requirements)

    def test_one_task_per_failing_check_not_per_requirement(self):
        checks = [task.check_id for task in self.tasks]
        self.assertEqual(len(checks), len(set(checks)))
        ssh = next(t for t in self.tasks if t.check_id.endswith("tcp_port_22"))
        self.assertEqual(ssh.requirements, {"2.6.1", "2.6.2", "2.6.6", "2.10.2"})
        self.assertEqual(len(ssh.resources), 2)

    def test_muted_findings_are_exceptions_not_tasks(self):
        self.assertNotIn("s3_bucket_level_public_access_block", [t.check_id for t in self.tasks])
        self.assertEqual(self.requirements["2.6.1"].muted, 1)

    def test_tasks_sorted_by_severity_then_resource_count(self):
        self.assertEqual(self.tasks[0].severity, "high")
        self.assertEqual([t.severity for t in self.tasks[1:]], ["low", "low"])

    def test_verdicts(self):
        self.assertTrue(self.requirements["2.10.2"].verdict.startswith("개선 과제 후보"))
        self.assertTrue(self.requirements["2.5.3"].verdict.startswith("관리적 증적 별도 확인"))
        self.assertTrue(self.requirements["1.2.1"].verdict.startswith("수동 증적 필요"))

    def test_semicolon_inside_quoted_field_is_parsed(self):
        rows = tool.read_csv(COMPLIANCE, tool.REQUIRED_COLUMNS)
        muted = [r for r in rows if r["CHECKID"] == "s3_bucket_level_public_access_block"]
        self.assertTrue(muted and all(r["MUTED"] == "True" for r in muted))
        self.assertIn("; approved static website exception", muted[0]["STATUSEXTENDED"])


class OutputTest(unittest.TestCase):
    def test_main_writes_worksheets(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            self.assertEqual(tool.main([str(COMPLIANCE), "--findings-csv", str(FINDINGS), "--out-dir", str(out)]), 0)
            with (out / "improvement_tasks.csv").open(encoding="utf-8-sig") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(list(rows[0]), tool.TASK_COLUMNS)
            self.assertEqual(rows[0]["과제ID"], "W4-001")
            self.assertEqual(rows[0]["관련 ISMS-P 항목"], "2.6.1, 2.6.2, 2.6.6, 2.10.2")
            summary = (out / "ismsp_summary.md").read_text(encoding="utf-8")
            self.assertIn("PASS는 해당 자동 검사의 통과 결과입니다", summary)

    def test_rejects_non_prowler_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            bogus = Path(tmp) / "bogus.csv"
            bogus.write_text("a;b\n1;2\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                tool.read_csv(bogus, tool.REQUIRED_COLUMNS)

    def test_safe_cell_neutralises_formulas(self):
        self.assertEqual(tool.safe_cell("=HYPERLINK(1)"), "'=HYPERLINK(1)")
        self.assertEqual(tool.safe_cell("@SUM(A1)"), "'@SUM(A1)")
        self.assertEqual(tool.safe_cell("arn:aws:s3:::bucket"), "arn:aws:s3:::bucket")


if __name__ == "__main__":
    unittest.main()
