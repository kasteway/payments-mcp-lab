import unittest

from payment_mcp.metrics import compare_months, issue_trend, overview, rows


class MetricsTests(unittest.TestCase):
    def test_snapshot_total(self):
        self.assertEqual(sum(row["complaints"] for row in rows()), 7953)
        self.assertEqual(overview()["top_issues"][0]["issue"], "Fraud or scam")
        self.assertEqual(overview()["top_issues"][0]["count"], 2929)

    def test_trend_and_comparison(self):
        self.assertEqual(issue_trend("Fraud or scam")["total"], 2929)
        self.assertEqual(compare_months("Fraud or scam", "2024-01", "2024-06")["count_difference"], 12)

    def test_invalid_dimension_rejected(self):
        with self.assertRaises(ValueError):
            issue_trend("unknown")
        with self.assertRaises(ValueError):
            compare_months("Fraud or scam", "2024-01", "2025-01")


if __name__ == "__main__":
    unittest.main()
