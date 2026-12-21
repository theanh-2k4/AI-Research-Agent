
import json

from src.agents.graph import run_agent

from src.reporting.report_generator import (
    generate_markdown_report,
    save_report,
)

from src.reporting.pdf_generator import (
    generate_pdf_report,
)

from src.reporting.citation_validator import (
    validate_citations,
)

from src.reporting.claim_validator import (
    detect_quantitative_claims,
)


def main():

    print("=" * 60)
    print("AI RESEARCH & REPORT AGENT")
    print("=" * 60)

    query = input("\nEnter your research topic: ").strip()

    if not query:
        print("Please enter a research topic.")
        return

    print("\nAgent is working...\n")

    try:
        # Stage 1: Run Research Agent
        result = run_agent(query)

        print("\n" + "=" * 60)
        print("RESEARCH PLAN")
        print("=" * 60)

        for index, task in enumerate(
            result["research_tasks"],
            start=1,
        ):
            print(f"{index}. {task}")

        print("\n" + "=" * 60)
        print("RESEARCH ANSWER")
        print("=" * 60)

        print(result["answer"])

        # Stage 2: Citation & Source Validation
        print("\n" + "=" * 60)
        print("STAGE 6: CITATION & SOURCE VALIDATION")
        print("=" * 60)

        citation_report = validate_citations(
            result["answer"],
            result["sources"],
        )

        print("\n[1] Citation Validation")
        print(
            json.dumps(
                citation_report,
                indent=4,
                ensure_ascii=False,
                default=str,
            )
        )

        claim_report = detect_quantitative_claims(
            result["answer"]
        )

        print("\n[2] Quantitative Claim Validation")
        print(
            json.dumps(
                claim_report,
                indent=4,
                ensure_ascii=False,
                default=str,
            )
        )

        citation_valid = citation_report.get(
            "is_valid",
            False,
        )

        claims_valid = claim_report.get(
            "is_valid",
            False,
        )

        print("\n[3] Overall Validation Status")

        if citation_valid and claims_valid:
            print("All validation checks passed.")
        else:
            print(
                "Warnings detected. "
                "Please review the validation reports."
            )

        print(
            f"Citation validation: "
            f"{'PASS' if citation_valid else 'WARNING'}"
        )

        print(
            f"Quantitative claims: "
            f"{'PASS' if claims_valid else 'WARNING'}"
        )

        # Stage 3: Display References
        print("\n" + "=" * 60)
        print("REFERENCES")
        print("=" * 60)

        for index, source in enumerate(
            result["sources"],
            start=1,
        ):
            print(f"\n[{index}] {source.get('title', 'Untitled source')}")
            print(f"Task: {source.get('task', 'Not specified')}")
            print(source.get('url', 'No URL available'))

        # Stage 4: Generate Markdown Report
        print("\n" + "=" * 60)
        print("GENERATING MARKDOWN REPORT")
        print("=" * 60)

        report_content = generate_markdown_report(
            query=query,
            research_tasks=result["research_tasks"],
            answer=result["answer"],
            sources=result["sources"],
            citation_report=citation_report,
            claim_report=claim_report,
        )

        report_path = save_report(report_content)

        print("\nMarkdown report generated.")
        print(f"Saved to: {report_path.resolve()}")

        # Stage 5: Generate PDF Report
        print("\n" + "=" * 60)
        print("GENERATING PDF REPORT")
        print("=" * 60)

        try:
            pdf_path = generate_pdf_report(
                markdown_content=report_content,
                filename=f"{report_path.stem}.pdf",
            )

            print("\nPDF report generated successfully.")
            print(f"Saved to: {pdf_path.resolve()}")

        except Exception as pdf_error:
            print("\nPDF export failed.")
            print(f"Error: {pdf_error}")
            print("The Markdown report is still available.")

    except Exception as error:
        print(f"\nAgent Error: {error}")
        raise


if __name__ == "__main__":
    main()
