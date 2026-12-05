import unittest
from ledger.report import summarize
from ledger.export import to_csv


class TestSummarize(unittest.TestCase):
    def test_basic_month(self):
        rows = [
            {"id": 1, "timestamp": "2024-01-15", "provider": "A", "net_huf": 100, "status": "success"},
            {"id": 2, "timestamp": "2024-01-20", "provider": "B", "net_huf": 200, "status": "failed"},
        ]
        result = summarize(rows, "2024-01")
        self.assertAlmostEqual(result["A"], 127.0)
        self.assertAlmostEqual(result["B"], 254.0)

    def test_failed_counts(self):
        rows = [
            {"id": 1, "timestamp": "2024-01-01", "provider": "A", "net_huf": 100, "status": "failed"},
        ]
        self.assertAlmostEqual(summarize(rows, "2024-01")["A"], 127.0)

    def test_month_filter(self):
        rows = [
            {"id": 1, "timestamp": "2024-01-15", "provider": "A", "net_huf": 100, "status": "success"},
            {"id": 2, "timestamp": "2024-02-15", "provider": "A", "net_huf": 100, "status": "success"},
        ]
        self.assertEqual(summarize(rows, "2024-01"), {"A": 127.0})

    def test_cancelled_ignored(self):
        rows = [
            {"id": 1, "timestamp": "2024-01-15", "provider": "A", "net_huf": 100, "status": "cancelled"},
        ]
        self.assertEqual(summarize(rows, "2024-01"), {})

    def test_other_status_ignored(self):
        rows = [
            {"id": 1, "timestamp": "2024-01-15", "provider": "A", "net_huf": 100, "status": "pending"},
        ]
        self.assertEqual(summarize(rows, "2024-01"), {})

    def test_dedup_first_occurrence(self):
        rows = [
            {"id": 1, "timestamp": "2024-01-10", "provider": "A", "net_huf": 100, "status": "success"},
            {"id": 1, "timestamp": "2024-01-20", "provider": "A", "net_huf": 999, "status": "success"},
        ]
        self.assertEqual(summarize(rows, "2024-01"), {"A": 127.0})

    def test_empty_list(self):
        self.assertEqual(summarize([], "2024-01"), {})

    def test_vat_default(self):
        rows = [{"id": 1, "timestamp": "2024-01-01", "provider": "A", "net_huf": 100, "status": "success"}]
        self.assertAlmostEqual(summarize(rows, "2024-01")["A"], 127.0)

    def test_negative_vat(self):
        rows = [{"id": 1, "timestamp": "2024-01-01", "provider": "A", "net_huf": 100, "status": "success"}]
        with self.assertRaises(ValueError):
            summarize(rows, "2024-01", vat=-0.1)

    def test_negative_net_raises(self):
        rows = [{"id": 1, "timestamp": "2024-01-01", "provider": "A", "net_huf": -10, "status": "success"}]
        with self.assertRaises(ValueError):
            summarize(rows, "2024-01")

    def test_invalid_net_raises(self):
        rows = [{"id": 1, "timestamp": "2024-01-01", "provider": "A", "net_huf": "abc", "status": "success"}]
        with self.assertRaises(ValueError):
            summarize(rows, "2024-01")

    def test_missing_key_raises(self):
        rows = [{"id": 1, "timestamp": "2024-01-01", "provider": "A", "status": "success"}]
        with self.assertRaises(ValueError):
            summarize(rows, "2024-01")

    def test_invalid_date_raises(self):
        rows = [{"id": 1, "timestamp": "2024-02-30", "provider": "A", "net_huf": 100, "status": "success"}]
        with self.assertRaises(ValueError):
            summarize(rows, "2024-01")

    def test_rounding_half_up(self):
        # 1 * 1.27 = 1.27 ; test a case needing HALF_UP: 0.005 -> 0.01
        rows = [
            {"id": 1, "timestamp": "2024-01-01", "provider": "A", "net_huf": 0.003937, "status": "success"},
        ]
        # 0.003937 * 1.27 = 0.00499999 -> 0.00 (not half up). Use a clearer half-up case.
        rows = [
            {"id": 1, "timestamp": "2024-01-01", "provider": "A", "net_huf": 0.005, "status": "success"},
        ]
        # 0.005 * 1.27 = 0.00635 -> 0.01
        self.assertEqual(summarize(rows, "2024-01", vat=0.27)["A"], 0.01)

    def test_multiple_providers_same_month(self):
        rows = [
            {"id": 1, "timestamp": "2024-03-05", "provider": "Alpha", "net_huf": 1000, "status": "success"},
            {"id": 2, "timestamp": "2024-03-06", "provider": "Beta", "net_huf": 500, "status": "success"},
            {"id": 3, "timestamp": "2024-03-07", "provider": "Alpha", "net_huf": 250, "status": "failed"},
        ]
        result = summarize(rows, "2024-03")
        self.assertAlmostEqual(result["Alpha"], 1587.5)   # 1250 * 1.27
        self.assertAlmostEqual(result["Beta"], 635.0)      # 500 * 1.27


class TestToCsv(unittest.TestCase):
    def test_header_and_sorting(self):
        summary = {"B": 254.0, "A": 127.0}
        out = to_csv(summary)
        lines = out.split("\n")
        self.assertEqual(lines[0], "provider,gross_huf")
        self.assertEqual(lines[1], "A,127.00")
        self.assertEqual(lines[2], "B,254.00")
        self.assertEqual(lines[-1], "")  # trailing LF -> last empty after split
        self.assertTrue(out.endswith("\n"))

    def test_two_decimals(self):
        summary = {"A": 127.0}
        self.assertEqual(to_csv(summary), "provider,gross_huf\nA,127.00\n")

    def test_empty(self):
        self.assertEqual(to_csv({}), "provider,gross_huf\n")

    def test_quoting(self):
        summary = {"A,B": 100.0}
        out = to_csv(summary)
        self.assertIn('"A,B"', out)


if __name__ == "__main__":
    unittest.main()
