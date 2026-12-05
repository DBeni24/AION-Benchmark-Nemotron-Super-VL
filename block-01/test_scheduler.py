import unittest
from scheduler import pick


class TestPick(unittest.TestCase):
    def base_jobs(self):
        return [
            {"id": "j1", "priority": 1, "cost": 10, "state": "queued"},
            {"id": "j2", "priority": 5, "cost": 20, "state": "queued"},
            {"id": "j3", "priority": 3, "cost": 5, "state": "queued"},
        ]

    def test_highest_priority_wins(self):
        jobs = self.base_jobs()
        self.assertEqual(pick(jobs, True, 100), "j2")

    def test_tie_input_order(self):
        jobs = [
            {"id": "a", "priority": 5, "cost": 10, "state": "queued"},
            {"id": "b", "priority": 5, "cost": 10, "state": "queued"},
        ]
        self.assertEqual(pick(jobs, True, 100), "a")

    def test_available_false_returns_none(self):
        jobs = self.base_jobs()
        self.assertIsNone(pick(jobs, False, 100))

    def test_only_queued_eligible(self):
        jobs = [
            {"id": "j1", "priority": 9, "cost": 10, "state": "queued"},
            {"id": "j2", "priority": 9, "cost": 10, "state": "running"},
            {"id": "j3", "priority": 9, "cost": 10, "state": "done"},
        ]
        self.assertEqual(pick(jobs, True, 100), "j1")

    def test_negative_cost_excluded(self):
        jobs = [
            {"id": "j1", "priority": 9, "cost": -5, "state": "queued"},
            {"id": "j2", "priority": 1, "cost": 10, "state": "queued"},
        ]
        self.assertEqual(pick(jobs, True, 100), "j2")

    def test_cost_equal_remaining_eligible(self):
        jobs = [{"id": "j1", "priority": 1, "cost": 50, "state": "queued"}]
        self.assertEqual(pick(jobs, True, 50), "j1")

    def test_cost_greater_than_remaining_excluded(self):
        jobs = [{"id": "j1", "priority": 1, "cost": 51, "state": "queued"}]
        self.assertIsNone(pick(jobs, True, 50))

    def test_empty_jobs_returns_none(self):
        self.assertIsNone(pick([], True, 100))

    def test_no_eligible_returns_none(self):
        jobs = [
            {"id": "j1", "priority": 1, "cost": 200, "state": "queued"},
        ]
        self.assertIsNone(pick(jobs, True, 50))

    def test_input_not_modified(self):
        jobs = [
            {"id": "j1", "priority": 1, "cost": 10, "state": "queued"},
            {"id": "j2", "priority": 5, "cost": 20, "state": "queued"},
        ]
        before = [dict(j) for j in jobs]
        pick(jobs, True, 100)
        self.assertEqual(jobs, before)

    def test_cost_must_be_integer(self):
        jobs = [
            {"id": "j1", "priority": 9, "cost": 10.5, "state": "queued"},
            {"id": "j2", "priority": 1, "cost": 10, "state": "queued"},
        ]
        self.assertEqual(pick(jobs, True, 100), "j2")


if __name__ == "__main__":
    unittest.main()
