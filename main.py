
from src.agents.graph import run_agent
from src.reporting.report_generator import (
    generate_markdown_report,
    save_report,
)
import json
from src.reporting.citation_validator import validate_citations
from src.reporting.claim_validator import detect_quantitative_claims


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
        result = run_agent(query)

        print("\n" + "=" * 60)
        print("RESEARCH PLAN")
        print("=" * 60)

        for index, task in enumerate(
            result["research_tasks"],
            start=1
        ):
            print(f"{index}. {task}")

        print("\n" + "=" * 60)
        print("RESEARCH ANSWER")
        print("=" * 60)

        print(result["answer"])

        print("\n" + "=" * 60)
        print("REFERENCES")
        print("=" * 60)
        
        # Stage 6: Citation & Source Validation
        print("\n" + "=" * 60)
        print("STAGE 6: CITATION & SOURCE VALIDATION")
        print("=" * 60)

        # 1. Validate citations and sources
        citation_report = validate_citations(
            result["answer"],
            result["sources"],
        )

        print("\n[1] Citation Validation")
        print(json.dumps(
            citation_report,
            indent=4,
            ensure_ascii=False,
            default=str,
        ))

        # 2. Detect quantitative claims without citations
        claim_report = detect_quantitative_claims(
            result["answer"]
        )

        print("\n[2] Quantitative Claim Validation")
        print(json.dumps(
            claim_report,
            indent=4,
            ensure_ascii=False,
            default=str,
        ))

        # 3. Overall validation status
        citation_valid = citation_report.get("is_valid", False)
        claims_valid = claim_report.get("is_valid", False)

        print("\n[3] Overall Validation Status")

        if citation_valid and claims_valid:
            print("All validation checks passed.")
        else:
            print("Warnings detected. Please review the validation reports.")

        print(
            f"Citation validation: "
            f"{'PASS' if citation_valid else 'WARNING'}"
        )

        print(
            f"Quantitative claims: "
            f"{'PASS' if claims_valid else 'WARNING'}"
        )

        for index, source in enumerate(
            result["sources"],
            start=1
        ):
            print(f"\n[{index}] {source['title']}")
            print(f"Task: {source['task']}")
            print(source["url"])

        # Generate and save Markdown report
        report_content = generate_markdown_report(
            query=query,
            research_tasks=result["research_tasks"],
            answer=result["answer"],
        )

        report_path = save_report(report_content)

        print("\n" + "=" * 60)
        print("REPORT GENERATED")
        print("=" * 60)
        print(f"Saved to: {report_path}")

    except Exception as error:
        print(f"\nAgent Error: {error}")


if __name__ == "__main__":
    main()
