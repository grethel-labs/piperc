"""Offline tests for the CI timing report. Run with python3 tools/test_ci_timing.py."""

import unittest

from ci_timing import measure, summarize


def job(index, name, created, started, completed):
    def time(second):
        return f"2026-01-01T10:00:{second:02d}Z"

    return {
        "id": index, "run_id": 100, "run_attempt": 1, "name": name,
        "status": "completed", "conclusion": "success",
        "created_at": time(created), "started_at": time(started),
        "completed_at": time(completed),
    }


class ReportTests(unittest.TestCase):
    def setUp(self):
        browser = job(1, "Web A", 0, 1, 21)
        browser["steps"] = [job(8, "run tests", 1, 3, 18)]
        self.payload = {"total_count": 3, "jobs": [
            browser, job(2, "Unit", 0, 2, 15), job(3, "Gate", 22, 30, 33),
        ]}

    def test_multiple_pages_and_distinct_clocks(self):
        jobs = self.payload["jobs"]
        pages = [{"total_count": 3, "jobs": part} for part in (jobs[:2], jobs[2:])]
        row = measure(pages, "Gate", "Web")
        self.assertEqual(row["elapsed_s"], 33)
        self.assertEqual(row["job_seconds"], 36)
        self.assertEqual(row["group_tail_s"], 6)
        self.assertEqual(row["after_workers_s"], 9)
        self.assertEqual(row["gate_dispatch_s"], 8)
        self.assertEqual(row["gate_execution_s"], 3)
        self.assertEqual(row["longest_step_in_last_job"]["seconds"], 15)

    def test_tied_last_jobs(self):
        self.payload["jobs"][1] = job(2, "Unit", 0, 2, 21)
        row = measure(self.payload, "Gate", "Web")
        self.assertEqual(row["last_jobs"], ["Unit", "Web A"])
        self.assertEqual(row["group_tail_s"], 0)
        self.assertIsNone(row["longest_step_in_last_job"])

    def test_unrelated_or_skipped_jobs(self):
        self.payload["jobs"].append(job(4, "Review", 0, 4, 45))
        self.payload["total_count"] += 1
        with self.assertRaises(ValueError):
            measure(self.payload, "Gate")
        row = measure(self.payload, "Gate", exclude=["Review"])
        self.payload["jobs"][-1]["conclusion"] = "skipped"
        self.assertEqual(row, measure(self.payload, "Gate"))

    def test_incomplete_or_mixed_export(self):
        with self.assertRaises(ValueError):
            measure(dict(self.payload, total_count=4), "Gate")
        self.payload["jobs"][0]["run_attempt"] += 1
        with self.assertRaises(ValueError):
            measure(self.payload, "Gate")

    def test_summary(self):
        row = measure(self.payload, "Gate")
        with self.assertRaises(ValueError):
            summarize([row, row])
        with self.assertRaises(ValueError):
            summarize([row, dict(row, run=101, gate_result="failure")])
        stats = summarize([row, dict(row, run=101, elapsed_s=40)])
        self.assertEqual(stats["medians"]["elapsed_s"], 36.5)


if __name__ == "__main__":
    unittest.main()
