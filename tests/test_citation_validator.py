
import unittest

from src.reporting.citation_validator import validate_citations


class TestCitationValidator(unittest.TestCase):

    def setUp(self):
        self.sources = [
            {
                "title": "Python Documentation",
                "url": "https://docs.python.org"
            },
            {
                "title": "PyTorch Documentation",
                "url": "https://pytorch.org"
            }
        ]

    def test_valid_citations(self):
        answer = "Python is useful [1]. PyTorch is popular [2]."

        result = validate_citations(answer, self.sources)

        self.assertTrue(result["is_valid"])
        self.assertEqual(result["missing_references"], [])

    def test_missing_reference(self):
        answer = "Python is useful [1]. TensorFlow is popular [3]."

        result = validate_citations(answer, self.sources)

        self.assertFalse(result["is_valid"])
        self.assertEqual(result["missing_references"], [3])

    def test_unused_reference(self):
        answer = "Python is useful [1]."

        result = validate_citations(answer, self.sources)

        self.assertEqual(result["unused_references"], [2])

    def test_invalid_url(self):
        sources = [
            {
                "title": "Invalid source",
                "url": "not-a-valid-url"
            }
        ]

        result = validate_citations("[1]", sources)

        self.assertFalse(result["is_valid"])
        self.assertEqual(len(result["invalid_references"]), 1)

    def test_duplicate_urls(self):
        sources = [
            {
                "title": "Source A",
                "url": "https://example.com"
            },
            {
                "title": "Source B",
                "url": "https://example.com/"
            }
        ]

        result = validate_citations("[1] [2]", sources)

        self.assertEqual(len(result["duplicate_urls"]), 1)
        
    
    def test_classify_government_source(self):
        from src.reporting.citation_validator import classify_source

        result = classify_source("https://www.most.gov.vn")

        self.assertEqual(result, "government_academic")

    def test_classify_news_source(self):
        from src.reporting.citation_validator import classify_source

        result = classify_source("https://vnexpress.net")

        self.assertEqual(result, "news_media")

    def test_classify_social_media_source(self):
        from src.reporting.citation_validator import classify_source

        result = classify_source("https://www.facebook.com")

        self.assertEqual(result, "social_media")

    def test_classify_unknown_source(self):
        from src.reporting.citation_validator import classify_source

        result = classify_source("invalid-url")

        self.assertEqual(result, "unknown")

    def test_source_classifications_in_validation(self):
        sources = [
            {
                "title": "Vietnam Government",
                "url": "https://www.most.gov.vn"
            },
            {
                "title": "Facebook Post",
                "url": "https://www.facebook.com/example"
            }
        ]

        result = validate_citations("[1] [2]", sources)

        self.assertEqual(
            result["source_classifications"][0]["category"],
            "government_academic"
        )

        self.assertEqual(
            result["source_classifications"][1]["category"],
            "social_media"
        )

        self.assertTrue(len(result["warnings"]) > 0)



if __name__ == "__main__":
    unittest.main()
