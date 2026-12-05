import unittest
from router import route


def provider(**kw):
    base = {
        "name": "p",
        "local": False,
        "vision": False,
        "enabled": True,
        "cost": 10,
        "quality": 5,
        "free_left": 10,
    }
    base.update(kw)
    return base


class TestRoute(unittest.TestCase):
    def test_lowest_cost_wins(self):
        providers = [
            provider(name="A", cost=20, quality=3),
            provider(name="B", cost=10, quality=3),
            provider(name="C", cost=15, quality=3),
        ]
        self.assertEqual(route({}, providers), "B")

    def test_same_cost_higher_quality_wins(self):
        providers = [
            provider(name="A", cost=10, quality=3),
            provider(name="B", cost=10, quality=8),
        ]
        self.assertEqual(route({}, providers), "B")

    def test_same_cost_quality_name_ascending(self):
        providers = [
            provider(name="Zeta", cost=10, quality=5),
            provider(name="Alpha", cost=10, quality=5),
            provider(name="Beta", cost=10, quality=5),
        ]
        self.assertEqual(route({}, providers), "Alpha")

    def test_returns_none_when_no_provider(self):
        self.assertIsNone(route({}, []))
        self.assertIsNone(route({}, [provider(enabled=False)]))

    def test_disabled_excluded(self):
        providers = [
            provider(name="A", enabled=False, cost=1),
            provider(name="B", cost=10),
        ]
        self.assertEqual(route({}, providers), "B")

    def test_private_task_requires_local(self):
        providers = [
            provider(name="A", local=False, cost=1),
            provider(name="B", local=True, cost=100),
        ]
        self.assertEqual(route({"private": True}, providers), "B")

    def test_private_local_preferred_when_cheaper(self):
        providers = [
            provider(name="A", local=True, cost=5),
            provider(name="B", local=False, cost=100),
        ]
        self.assertEqual(route({"private": True}, providers), "A")

    def test_vision_task_requires_vision_provider(self):
        providers = [
            provider(name="A", vision=False, cost=1),
            provider(name="B", vision=True, cost=100),
        ]
        self.assertEqual(route({"vision": True}, providers), "B")

    def test_cost_over_max_excluded(self):
        providers = [
            provider(name="A", cost=100),
            provider(name="B", cost=10),
        ]
        self.assertEqual(route({"max_cost": 50}, providers), "B")

    def test_quality_below_min_excluded(self):
        providers = [
            provider(name="A", quality=1),
            provider(name="B", quality=9),
        ]
        self.assertEqual(route({"min_quality": 5}, providers), "B")

    def test_free_non_local_free_left_zero_excluded(self):
        providers = [
            provider(name="A", cost=0, local=False, free_left=0),
            provider(name="B", cost=0, local=False, free_left=5),
            provider(name="C", cost=10, local=False, free_left=0),
        ]
        self.assertEqual(route({}, providers), "B")

    def test_free_local_free_left_zero_eligible(self):
        providers = [
            provider(name="A", cost=0, local=True, free_left=0),
            provider(name="B", cost=10, local=False, free_left=5),
        ]
        self.assertEqual(route({}, providers), "A")

    def test_all_excluded_returns_none(self):
        providers = [
            provider(name="A", cost=1000),
            provider(name="B", quality=0),
        ]
        self.assertIsNone(route({"max_cost": 10, "min_quality": 9}, providers))

    def test_input_not_modified(self):
        providers = [provider(name="A", cost=10), provider(name="B", cost=5)]
        before = [dict(p) for p in providers]
        task = {"private": False, "vision": False, "max_cost": 100, "min_quality": 0}
        route(task, providers)
        self.assertEqual(providers, before)
        self.assertEqual(task, {"private": False, "vision": False, "max_cost": 100, "min_quality": 0})


if __name__ == "__main__":
    unittest.main()
