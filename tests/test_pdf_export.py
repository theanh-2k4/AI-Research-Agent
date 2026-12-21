
from pathlib import Path
import unittest

from src.reporting.pdf_generator import generate_pdf_report


class TestPDFGenerator(unittest.TestCase):

    def test_generate_pdf_report(self):
        report_dir = Path("reports")

        markdown_files = sorted(
            report_dir.glob("research_report_*.md"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )

        self.assertTrue(
            markdown_files,
            "No Markdown report found in reports/",
        )

        source_file = markdown_files[0]
        markdown_content = source_file.read_text(encoding="utf-8")

        pdf_path = generate_pdf_report(
            markdown_content,
            filename="test_research_report.pdf",
        )

        self.assertTrue(pdf_path.exists())
        self.assertGreater(pdf_path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
