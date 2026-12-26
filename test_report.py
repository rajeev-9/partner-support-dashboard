"""Check the SQL and the Excel sheet against plain Python calculations."""
import tempfile
import unittest
from collections import Counter
from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

import build

TARGETS = {"High": 8, "Medium": 24, "Low": 72}


def hours(t):
    return (datetime.fromisoformat(t["closed_at"]) - datetime.fromisoformat(t["opened_at"])).total_seconds() / 3600


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tickets = build.read_tickets()
        cls.con = build.load(cls.tickets)
        cls.results = {r: build.run_queries(cls.con, r) for r in build.REGIONS}

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_summary_matches_python_for_every_region(self):
        for region, result in self.results.items():
            rows = [t for t in self.tickets if region in ("All", t["region"])]
            closed = [t for t in rows if t["closed_at"]]
            s = result["summary"][0]
            self.assertEqual((s["tickets"], s["still_open"]), (len(rows), len(rows) - len(closed)))
            on_time = sum(hours(t) <= TARGETS[t["priority"]] for t in closed)
            self.assertAlmostEqual(s["on_time_pct"], 100 * on_time / len(closed), delta=0.051)
            self.assertAlmostEqual(s["avg_hours"], sum(map(hours, closed)) / len(closed), delta=0.051)

    def test_weeks_add_up(self):
        for result in self.results.values():
            weeks, s = result["weekly"], result["summary"][0]
            self.assertEqual(len(weeks), 26)
            self.assertEqual(sum(w["opened"] for w in weeks), s["tickets"])
            self.assertEqual(weeks[-1]["waiting"], s["still_open"])

    def test_causes_match_python(self):
        expected = Counter(t["cause"] for t in self.tickets)
        self.assertEqual({c["cause"]: c["tickets"] for c in self.results["All"]["causes"]}, expected)

    def test_finding_is_the_planted_problem(self):
        for region in ("All", "EMEA"):
            f = self.results[region]["finding"][0]
            self.assertEqual((f["week"], f["partner"], f["cause"]), ("2026-08-31", "Echo", "Expired certificate"))

    def test_excel_has_every_ticket(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.xlsx"
            build.write_excel(self.tickets, self.results, path)
            book = load_workbook(path)
            self.assertEqual(book["Tickets"].max_row, len(self.tickets) + 1)
            self.assertTrue(book["Summary"]["B5"].value.startswith("=COUNTIFS("))
            book.close()


if __name__ == "__main__":
    unittest.main()
