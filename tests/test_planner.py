
import unittest
from unittest.mock import patch

from src.agents.planner import create_research_plan


class TestResearchPlanner(unittest.TestCase):

    @patch("src.agents.planner.generate_response")
    def test_create_research_plan(self, mock_llm):

        mock_llm.return_value = """
        {
            "research_tasks": [
                "AI job demand in Vietnam",
                "Popular AI technologies",
                "AI Engineer salary trends"
            ]
        }
        """

        tasks = create_research_plan(
            "Analyze AI Engineer market in Vietnam"
        )

        self.assertEqual(len(tasks), 3)
        self.assertIsInstance(tasks, list)
        mock_llm.assert_called_once()

    @patch("src.agents.planner.generate_response")
    def test_invalid_json(self, mock_llm):

        mock_llm.return_value = "This is not JSON"

        with self.assertRaises(ValueError):
            create_research_plan("AI market")

    @patch("src.agents.planner.generate_response")
    def test_invalid_task_count(self, mock_llm):

        mock_llm.return_value = """
        {
            "research_tasks": ["Only one task"]
        }
        """

        with self.assertRaises(ValueError):
            create_research_plan("AI market")


if __name__ == "__main__":
    unittest.main()
