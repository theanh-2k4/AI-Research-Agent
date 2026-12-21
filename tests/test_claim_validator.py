
import unittest

from src.reporting.claim_validator import detect_quantitative_claims


class TestClaimValidator(unittest.TestCase):

    def test_detect_percentage_without_citation(self):
        answer = "AI hiring demand increased by 35%."

        result = detect_quantitative_claims(answer)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["total_claims"], 1)

    def test_detect_salary_without_citation(self):
        answer = "Junior engineers earn $2,000 per month."

        result = detect_quantitative_claims(answer)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["total_claims"], 1)

    def test_cited_quantitative_claim(self):
        answer = "AI hiring demand increased by 35% [1]."

        result = detect_quantitative_claims(answer)

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["total_claims"], 0)

    def test_non_quantitative_claim(self):
        answer = "Python is widely used in AI development."

        result = detect_quantitative_claims(answer)

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["total_claims"], 0)

    def test_multiple_claims(self):
        answer = """
        AI demand increased by 35%.
        Junior salary is $2,000 per month [2].
        The company hired 500 engineers.
        """

        result = detect_quantitative_claims(answer)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["total_claims"], 2)

    def test_detect_year_without_citation(self):
        answer = "Vietnam's AI market expanded in 2026."

        result = detect_quantitative_claims(answer)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["total_claims"], 1)
        self.assertIn("2026", result["findings"][0]["detected_numbers"])

    def test_ignore_markdown_heading_numbers(self):
        answer = "## 3. Hiring Demand Analysis"

        result = detect_quantitative_claims(answer)

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["total_claims"], 0)

    def test_cited_year(self):
        answer = "Vietnam's AI market expanded in 2026 [1]."

        result = detect_quantitative_claims(answer)

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["total_claims"], 0)

from src.reporting.claim_validator import detect_quantitative_claims

samples = [
    "Revenue increased by 25%.",
    "The company has 500 employees.",
    "The average salary is $2,000 [1].",
    "The report was published in 2026.",
    "Target: top 10%.",
    "The result reached 10\u202f%.",
]

for sample in samples:
    result = detect_quantitative_claims(sample)
    print(sample)
    print(result["is_valid"], result["findings"])
    print("-" * 50)

if __name__ == "__main__":
    unittest.main()
