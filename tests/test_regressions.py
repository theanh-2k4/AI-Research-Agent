import unittest
from src.reporting.citation_validator import validate_citations
from src.reporting.claim_validator import detect_quantitative_claims
from src.nodes.synthesis import finalize_citations, prepare_sources
from src.reporting.pdf_generator import _parse_table_row

class TestRegressions(unittest.TestCase):
    def setUp(self):
        self.sources = [{"title": f"Source {i}", "url": f"https://example.com/{i}"} for i in range(1, 9)]

    def test_unicode_citation_is_recognized(self):
        result = validate_citations("Fact supported 【8】", self.sources)
        self.assertEqual(result["citations_found"], [8])
        self.assertEqual(result["missing_references"], [])

    def test_source_numbers_are_not_renumbered_or_pruned(self):
        answer, sources = finalize_citations("Finding from Source 8 【8】", self.sources)
        self.assertIn("Source 8 [8]", answer)
        self.assertEqual(len(sources), 8)
        self.assertEqual(sources[7]["index"], 8)

    def test_standalone_year_is_not_quantitative_claim(self):
        result = detect_quantitative_claims("Vietnam's AI market expanded in 2026.")
        self.assertEqual(result["total_claims"], 0)

    def test_year_plus_metric_still_detected(self):
        result = detect_quantitative_claims("In 2026, hiring increased by 25%.")
        self.assertEqual(result["total_claims"], 1)

    def test_unicode_percent_and_unicode_citation(self):
        result = detect_quantitative_claims("The result reached 10\u202f% 【1】.")
        self.assertTrue(result["is_valid"])

    def test_multiple_quantitative_claims_and_citation(self):
        result = detect_quantitative_claims("Revenue increased by 25%. Salary was $2,000 [2].")
        self.assertEqual(result["total_claims"], 1)

    def test_pipe_inside_table_cell(self):
        self.assertEqual(_parse_table_row(r"| Hakia | Research | company |", 2), ["Hakia | Research", "company"])

if __name__ == "__main__":
    unittest.main()
