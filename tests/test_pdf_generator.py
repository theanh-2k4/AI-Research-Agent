import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.reporting.pdf_generator import _parse_table_row, generate_pdf_report


class TestPDFGeneratorRegressions(unittest.TestCase):
    def test_pipe_inside_cell_keeps_expected_column_count(self):
        cells = _parse_table_row("| Hakia | Research | company_or_blog |", 2)
        self.assertEqual(cells, ["Hakia | Research", "company_or_blog"])

    def test_escaped_pipe_inside_cell(self):
        cells = _parse_table_row(r"| Hakia \| Research | company_or_blog |", 2)
        self.assertEqual(cells, ["Hakia | Research", "company_or_blog"])

    def test_pdf_generation_with_unicode_and_table(self):
        markdown = """# Test Report

| Source | Category |
|---|---|
| Hakia | Research | company_or_blog |
| Entry-level – machine-learning | news_media |

Vietnam có dữ liệu năm 2026 — tăng 25% [1].
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch("src.reporting.pdf_generator.REPORT_DIR", Path(temp_dir)):
                output = generate_pdf_report(markdown, "smoke.pdf")
                self.assertTrue(output.exists())
                self.assertGreater(output.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
