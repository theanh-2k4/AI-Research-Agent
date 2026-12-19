

import unittest
from unittest.mock import patch

from src.agents.graph import run_agent


class TestAgentGraph(unittest.TestCase):

    @patch("src.agents.graph.generate_response")
    @patch("src.agents.graph.search_web")
    def test_agent_returns_answer(
        self,
        mock_search,
        mock_llm
    ):

        mock_search.return_value = [
            {
                "title": "AI Trends in Vietnam",
                "url": "https://example.com/ai",
                "content": "AI is growing in Vietnam.",
                "score": 0.95
            }
        ]

        mock_llm.return_value = (
            "AI is growing in Vietnam [1]."
        )

        result = run_agent(
            "AI market in Vietnam"
        )

        self.assertEqual(
            result["answer"],
            "AI is growing in Vietnam [1]."
        )

        self.assertEqual(
            len(result["sources"]),
            1
        )

        mock_search.assert_called_once()
        mock_llm.assert_called_once()

    def test_agent_rejects_empty_query(self):

        with self.assertRaises(ValueError):
            run_agent("")


if __name__ == "__main__":
    unittest.main()


# Mocking the LLM response allows us to test the agent's behavior without relying on 
# external API calls.