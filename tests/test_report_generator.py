
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.reporting.report_generator import (
    generate_markdown_report,
    save_report,
    _build_references,
    _build_validation_section,
    _check_answer_completeness,
)


class TestReportGenerator(unittest.TestCase):

    def test_empty_inputs(self):
        """Report should handle empty inputs without raising errors."""

        report = generate_markdown_report(
            query="",
            research_tasks=[],
            answer="",
            sources=[],
        )

        self.assertIn("No research topic provided.", report)
        self.assertIn("No research tasks available.", report)
        self.assertIn("No research findings were generated.", report)
        self.assertIn("No references available.", report)

    def test_research_tasks(self):
        """Research tasks should appear in the report."""

        report = generate_markdown_report(
            query="AI Agents",
            research_tasks=[
                "Research AI agent architecture",
                "Compare agent frameworks",
            ],
            answer="AI agents can perform tasks autonomously.",
        )

        self.assertIn("1. Research AI agent architecture", report)
        self.assertIn("2. Compare agent frameworks", report)

    def test_references(self):
        """References should include titles, URLs, and research tasks."""

        sources = [
            {
                "title": "Example Research",
                "url": "https://example.com/research",
                "task": "Research AI",
            }
        ]

        result = _build_references(sources)

        self.assertIn("### [1] Example Research", result)
        self.assertIn(
            "[Open source](https://example.com/research)",
            result,
        )
        self.assertIn("Research AI", result)

    def test_invalid_url(self):
        """Invalid URLs should not become Markdown hyperlinks."""

        sources = [
            {
                "title": "Invalid Source",
                "url": "javascript:alert(1)",
                "task": "Security research",
            }
        ]

        result = _build_references(sources)

        self.assertNotIn("[Open source]", result)
        self.assertIn("javascript:alert(1)", result)

    def test_markdown_escaping(self):
        """Pipe characters should not break Markdown tables."""

        sources = [
            {
                "title": "Source | Example",
                "url": "https://example.com",
                "task": "AI | Research",
            }
        ]

        result = _build_references(sources)

        self.assertIn(r"Source \| Example", result)
        self.assertIn(r"AI \| Research", result)

    def test_validation_results(self):
        """Validation results should display PASS and WARNING correctly."""

        citation_report = {
            "is_valid": True,
            "total_sources": 2,
            "citations_found": [1, 2],
            "missing_references": [],
            "unused_references": [],
            "invalid_references": [],
            "duplicate_urls": [],
            "source_classifications": [
                {
                    "title": "Example Source",
                    "category": "news_media",
                }
            ],
            "warnings": [],
        }

        claim_report = {
            "is_valid": False,
            "total_claims": 1,
            "message": "Found 1 quantitative claim without citation.",
            "findings": [
                {
                    "line": 5,
                    "sentence": "Revenue increased by 25%.",
                    "detected_numbers": ["25%"],
                    "issue": "Quantitative claim does not contain a citation.",
                }
            ],
        }

        result = _build_validation_section(
            citation_report,
            claim_report,
        )

        self.assertIn("### 1. Citation Validation", result)
        self.assertIn("### 2. Quantitative Claim Validation", result)
        self.assertIn("**Status:** PASS", result)
        self.assertIn("**Status:** WARNING", result)
        self.assertIn("Revenue increased by 25%.", result)
        self.assertIn("news_media", result)

    def test_normal_save(self):
        """Report should be saved successfully."""

        with tempfile.TemporaryDirectory() as temp_dir:
            report_dir = Path(temp_dir) / "reports"

            with patch(
                "src.reporting.report_generator.REPORT_DIR",
                report_dir,
            ):
                path = save_report(
                    "# Test Report",
                    "test_report.md",
                )

                self.assertTrue(path.exists())
                self.assertEqual(
                    path.read_text(encoding="utf-8"),
                    "# Test Report",
                )
                self.assertEqual(path.name, "test_report.md")

    def test_path_traversal(self):
        """Saving outside the report directory should be rejected."""

        invalid_filenames = [
            "../../test.md",
            "../test.md",
            "folder/test.md",
            "folder\\test.md",
            "..",
            "",
        ]

        for filename in invalid_filenames:
            with self.subTest(filename=filename):
                with self.assertRaises(ValueError):
                    save_report(
                        "Test content",
                        filename,
                    )


if __name__ == "__main__":
    unittest.main()
