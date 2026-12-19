
import unittest

from src.reporting.claim_validator import detect_quantitative_claims


class TestClaimValidator(unittest.TestCase):

    def test_detect_percentage_without_citation(self):
        answer = "AI hiring demand increased by 35%."

        result = detect_quantitative_claims(answer)

        self.assertFalse(result["is_valid"])
        self.assertEqual(
            result["total_claims_without_citations"], 1
        )

    def test_detect_salary_without_citation(self):
        answer = "Junior engineers earn $2,000 per month."

        result = detect_quantitative_claims(answer)

        self.assertEqual(
            result["total_claims_without_citations"], 1
        )

    def test_cited_quantitative_claim(self):
        answer = "AI hiring demand increased by 35% [1]."

        result = detect_quantitative_claims(answer)

        self.assertTrue(result["is_valid"])
        self.assertEqual(
            result["total_claims_without_citations"], 0
        )

    def test_non_quantitative_claim(self):
        answer = "Python is widely used in AI development."

        result = detect_quantitative_claims(answer)

        self.assertTrue(result["is_valid"])

    def test_multiple_claims(self):
        answer = """
        AI demand increased by 35%.
        Junior salary is $2,000 per month [2].
        The company hired 500 engineers.
        """

        result = detect_quantitative_claims(answer)

        self.assertEqual(
            result["total_claims_without_citations"], 2
        )

    def test_detect_year_without_citation(self):
        answer = "Vietnam's AI market expanded in 2026."

        result = detect_quantitative_claims(answer)

        self.assertEqual(
            result["total_claims_without_citations"], 1
        )

    def test_ignore_markdown_heading_numbers(self):
        answer = "## 3. Hiring Demand Analysis"

        result = detect_quantitative_claims(answer)

        self.assertTrue(result["is_valid"])


if __name__ == "__main__":
    unittest.main()
