
import unittest
from unittest.mock import patch

from src.agents.graph import run_agent


class TestAgentGraph(unittest.TestCase):

    @patch("src.agents.graph.synthesis_node")
    @patch("src.agents.graph.research_node")
    @patch("src.agents.graph.planning_node")
    def test_research_workflow(
        self,
        mock_planner,
        mock_research,
        mock_synthesis
    ):

        mock_planner.return_value = {
            "research_tasks": [
                "AI job demand",
                "AI technologies",
                "AI salary trends"
            ]
        }

        def fake_research(state):
            return {
                "research_results": [
                    {
                        "task": state["task"],
                        "title": "Example source",
                        "url": "https://example.com",
                        "content": "Example research content",
                        "score": 0.9
                    }
                ]
            }

        mock_research.side_effect = fake_research

        mock_synthesis.return_value = {
            "answer": "This is a research report.",
            "selected_sources": [
                {
                    "index": 1,
                    "task": "AI job demand",
                    "title": "Example source",
                    "url": "https://example.com",
                    "content": "Example research content"
                },
                {
                    "index": 2,
                    "task": "AI technologies",
                    "title": "Example source",
                    "url": "https://example.com",
                    "content": "Example research content"
                },
                {
                    "index": 3,
                    "task": "AI salary trends",
                    "title": "Example source",
                    "url": "https://example.com",
                    "content": "Example research content"
                }
            ]
        }

        result = run_agent("Analyze AI market in Vietnam")

        self.assertEqual(
            len(result["research_tasks"]),
            3
        )

        self.assertEqual(
            len(result["sources"]),
            3
        )

        self.assertEqual(
            result["answer"],
            "This is a research report."
        )

        mock_planner.assert_called_once()
        mock_synthesis.assert_called_once()

    def test_empty_query(self):

        with self.assertRaises(ValueError):
            run_agent("")


if __name__ == "__main__":
    unittest.main()



# Mocking the LLM response allows us to test the agent's behavior without relying on 
# external API calls.