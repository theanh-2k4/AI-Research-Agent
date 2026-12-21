
from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit


REPORT_DIR = Path("reports")


def _escape_markdown_text(value: object) -> str:
    """Escape characters that may interfere with Markdown formatting."""

    text = str(value)
    text = text.replace("\\", "\\\\")
    text = text.replace("|", "\\|")
    text = text.replace("\n", " ").replace("\r", " ")
    return text.strip()


def _format_list(values: list | None) -> str:
    """Format a list of values for readable Markdown output."""

    if not values:
        return "None"

    return ", ".join(
        _escape_markdown_text(value)
        for value in values
    )


def _format_url(url: object) -> str:
    """Render valid HTTP(S) URLs as Markdown links."""

    if not url or not isinstance(url, str):
        return "URL unavailable"

    url = url.strip()

    try:
        parsed = urlsplit(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return _escape_markdown_text(url)

        # Prevent parentheses and angle brackets from breaking Markdown.
        safe_url = url.replace("(", "%28").replace(")", "%29")
        safe_url = safe_url.replace("<", "%3C").replace(">", "%3E")

        return f"[Open source]({safe_url})"

    except ValueError:
        return _escape_markdown_text(url)


def _build_references(sources: list[dict] | None) -> str:
    """Build the numbered references section."""

    if not sources:
        return "No references available."

    references = []

    for index, source in enumerate(sources, start=1):
        if not isinstance(source, dict):
            continue

        title = _escape_markdown_text(
            source.get("title") or "Untitled source"
        )

        url = _format_url(source.get("url"))

        task = _escape_markdown_text(
            source.get("task") or "Not specified"
        )

        references.append(
            f"### [{index}] {title}\n"
            f"- **URL:** {url}\n"
            f"- **Research task:** {task}"
        )

    return "\n\n".join(references) or "No valid references available."


def _build_validation_section(
    citation_report: dict | None,
    claim_report: dict | None,
) -> str:
    """Build the validation results section."""

    sections = []

    # Citation validation
    sections.append("### 1. Citation Validation")

    if citation_report is None:
        sections.append("Citation validation was not performed.")

    elif not isinstance(citation_report, dict):
        sections.append("Citation validation results are invalid.")

    else:
        status = (
            "PASS"
            if citation_report.get("is_valid", False)
            else "WARNING"
        )

        sections.append(f"- **Status:** {status}")
        sections.append(
            f"- **Total sources:** "
            f"{citation_report.get('total_sources', 0)}"
        )

        citations_found = citation_report.get("citations_found", [])

        sections.append(
            f"- **Citations found:** "
            f"{len(citations_found) if isinstance(citations_found, list) else 0}"
        )

        sections.append(
            f"- **Missing references:** "
            f"{_format_list(citation_report.get('missing_references'))}"
        )
        sections.append(
            f"- **Unused references:** "
            f"{_format_list(citation_report.get('unused_references'))}"
        )
        sections.append(
            f"- **Invalid references:** "
            f"{_format_list(citation_report.get('invalid_references'))}"
        )
        sections.append(
            f"- **Duplicate URLs:** "
            f"{_format_list(citation_report.get('duplicate_urls'))}"
        )

        classifications = citation_report.get(
            "source_classifications", []
        )

        if isinstance(classifications, list) and classifications:
            sections.extend([
                "",
                "**Source Classifications:**",
                "",
                "| Source | Category |",
                "|---|---|",
            ])

            for item in classifications:
                if not isinstance(item, dict):
                    continue

                title = _escape_markdown_text(
                    item.get("title") or "Untitled source"
                )
                category = _escape_markdown_text(
                    item.get("category") or "unknown"
                )

                sections.append(f"| {title} | {category} |")

        warnings = citation_report.get("warnings", [])

        if isinstance(warnings, list) and warnings:
            sections.extend(["", "**Warnings:**"])

            for warning in warnings:
                sections.append(
                    f"- {_escape_markdown_text(warning)}"
                )

    # Quantitative claim validation
    sections.extend([
        "",
        "### 2. Quantitative Claim Validation",
    ])

    if claim_report is None:
        sections.append(
            "Quantitative claim validation was not performed."
        )

    elif not isinstance(claim_report, dict):
        sections.append(
            "Quantitative claim validation results are invalid."
        )

    else:
        status = (
            "PASS"
            if claim_report.get("is_valid", False)
            else "WARNING"
        )

        sections.append(f"- **Status:** {status}")
        sections.append(
            f"- **Uncited claims detected:** "
            f"{claim_report.get('total_claims', 0)}"
        )
        sections.append(
            f"- **Message:** "
            f"{_escape_markdown_text(claim_report.get('message', 'No message available.'))}"
        )

        findings = claim_report.get("findings", [])

        if isinstance(findings, list) and findings:
            sections.extend([
                "",
                "**Detected Claims:**",
                "",
            ])

            for index, finding in enumerate(findings, start=1):
                if not isinstance(finding, dict):
                    continue

                sentence = _escape_markdown_text(
                    finding.get("sentence") or "No sentence available."
                )

                numbers = _format_list(
                    finding.get("detected_numbers")
                )

                issue = _escape_markdown_text(
                    finding.get("issue") or "Unknown"
                )

                sections.append(
                    f"{index}. **Line {finding.get('line', '?')}:** "
                    f"{sentence}"
                )
                sections.append(
                    f"   - Detected numbers: {numbers}"
                )
                sections.append(
                    f"   - Issue: {issue}"
                )

    sections.extend([
        "",
        "> **Note:** PASS indicates that the automated structural checks "
        "found no issues. It does not guarantee factual accuracy or "
        "semantic citation support.",
    ])

    return "\n".join(sections)


def _check_answer_completeness(answer: str) -> str:
    """
    Apply a basic heuristic to identify potentially incomplete output.

    This does not guarantee that the answer is complete.
    """

    if not answer or not answer.strip():
        return (
            "WARNING: The research answer is empty. "
            "No findings were generated."
        )

    stripped_answer = answer.rstrip()

    # Check whether Markdown code fences are balanced.
    code_fence_count = stripped_answer.count("```")

    if code_fence_count % 2 != 0:
        return (
            "WARNING: The answer may be incomplete because "
            "a Markdown code block was not closed."
        )

    # Check common signs of an unfinished sentence.
    incomplete_endings = (
        "and",
        "or",
        "because",
        "such as",
        "including",
        "e.g.",
        "i.e.",
        "≈",
        "=",
        ":",
        ",",
        "—",
        "-",
    )

    last_part = stripped_answer.splitlines()[-1].strip().lower()

    if last_part.endswith(incomplete_endings):
        return (
            "WARNING: The answer may have been truncated "
            "or ended with an incomplete sentence."
        )

    return (
        "No obvious truncation indicators were detected. "
        "Manual review is still recommended."
    )


def generate_markdown_report(
    query: str,
    research_tasks: list[str],
    answer: str,
    sources: list[dict] | None = None,
    citation_report: dict | None = None,
    claim_report: dict | None = None,
) -> str:
    """Generate a complete Markdown research report."""

    generated_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    query = str(query).strip() if query else "No research topic provided."
    answer = answer if isinstance(answer, str) else ""

    # Research plan
    valid_tasks = [
        str(task).strip()
        for task in (research_tasks or [])
        if task and str(task).strip()
    ]

    if valid_tasks:
        task_list = "\n".join(
            f"{index}. {_escape_markdown_text(task)}"
            for index, task in enumerate(valid_tasks, start=1)
        )
    else:
        task_list = "No research tasks available."

    # Build report sections
    references_section = _build_references(sources)

    validation_section = _build_validation_section(
        citation_report,
        claim_report,
    )

    completeness_status = _check_answer_completeness(answer)

    report = f"""# AI Research Report

## Research Overview

**Research Topic:** {_escape_markdown_text(query)}

**Generated at:** {generated_at}

**Total Sources:** {len(sources) if sources else 0}

---

## Research Plan

{task_list}

---

## Research Findings

{answer if answer.strip() else "No research findings were generated."}

---

## References

{references_section}

---

## Validation Results

{validation_section}

---

## Report Completeness

{completeness_status}

---

## Disclaimer

This report was generated by an AI-powered research agent.

The validation mechanisms are automated and heuristic-based.
They do not guarantee that every statement is factually correct
or that every citation fully supports the associated claim.

Please verify important findings against the original sources
before using them for academic, professional, or business decisions.
"""

    return report


def save_report(
    content: str,
    filename: str | None = None,
) -> Path:
    """Save the Markdown report safely to the reports directory."""

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    if filename is None:
        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = f"research_report_{timestamp}.md"

    # Only allow a filename, not an arbitrary path.
    if (
        not isinstance(filename, str)
        or not filename.strip()
        or filename in (".", "..")
        or "/" in filename
        or "\\" in filename
    ):
        raise ValueError(
            "filename must be a valid filename without directory paths."
        )

    file_path = REPORT_DIR / filename

    file_path.write_text(
        content,
        encoding="utf-8",
    )

    return file_path
