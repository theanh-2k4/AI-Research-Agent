import unittest

from src.nodes.synthesis import (
    calculate_source_limit,
    prepare_sources,
)


class TestAdaptiveSourceSelection(unittest.TestCase):

    def test_source_limit_scales_with_task_count(self):
        three_tasks = calculate_source_limit(
            "Research AI jobs",
            ["Demand", "Skills", "Salary"]
        )
        five_tasks = calculate_source_limit(
            "Research AI jobs",
            ["Demand", "Skills", "Salary", "Companies", "Education"]
        )

        self.assertEqual(three_tasks, 6)
        self.assertEqual(five_tasks, 10)
        self.assertGreater(five_tasks, three_tasks)

    def test_broad_query_receives_additional_sources(self):
        focused = calculate_source_limit(
            "AI jobs in Vietnam",
            ["Demand", "Skills", "Salary"]
        )
        broad = calculate_source_limit(
            "Compare AI job market trends across industries",
            ["Demand", "Skills", "Salary"]
        )

        self.assertEqual(focused, 6)
        self.assertEqual(broad, 8)

    def test_source_limit_has_hard_cap(self):
        tasks = [f"Research area {index}" for index in range(20)]
        self.assertEqual(
            calculate_source_limit("Comprehensive global comparison", tasks),
            12
        )

    def test_prepare_sources_respects_dynamic_limit(self):
        results = [
            {
                "task": "Research",
                "title": f"Source {index}",
                "url": f"https://example.com/{index}",
                "content": "Evidence",
                "score": 0.9
            }
            for index in range(15)
        ]

        selected = prepare_sources(results, max_sources=10)
        self.assertEqual(len(selected), 10)
        self.assertEqual(
            [source["index"] for source in selected],
            list(range(1, 11))
        )

    def test_prepare_sources_deduplicates_before_limit(self):
        results = [
            {"title": "A", "url": "https://example.com/a", "content": "A"},
            {"title": "A duplicate", "url": "https://www.example.com/a/", "content": "A"},
            {"title": "B", "url": "https://example.com/b", "content": "B"},
        ]

        selected = prepare_sources(results, max_sources=2)
        self.assertEqual(len(selected), 2)
        self.assertEqual(selected[0]["index"], 1)
        self.assertEqual(selected[1]["index"], 2)

    def test_invalid_source_limit(self):
        with self.assertRaises(ValueError):
            prepare_sources([], max_sources=0)


if __name__ == "__main__":
    unittest.main()
