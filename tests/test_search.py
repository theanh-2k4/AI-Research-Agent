
import unittest

from src.tools.web_search import search_web


class TestWebSearch(unittest.TestCase):

    def test_empty_query(self):

        with self.assertRaises(ValueError):
            search_web("")

    def test_invalid_max_results(self):

        with self.assertRaises(ValueError):
            search_web(
                "AI research",
                max_results=20
            )

    def test_real_web_search(self):

        results = search_web(
            "Artificial Intelligence trends in Vietnam 2026",
            max_results=3
        )

        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)

        for result in results:
            self.assertIn("title", result)
            self.assertIn("url", result)
            self.assertIn("content", result)

            print("\nTitle:", result["title"])
            print("URL:", result["url"])
            print("Score:", result["score"])


if __name__ == "__main__":
    unittest.main()
