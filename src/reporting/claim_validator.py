
import re


# Detect numeric expressions such as:
# 35%, $2,000, 15-25 million, 2026, 2.5x

NUMBER_PATTERN = re.compile(
    r"""
    (?:
        [$€£₫]\s?\d[\d,]*(?:\.\d+)?       # Currency before number
        |
        \d[\d,]*(?:\.\d+)?\s?            # Number
        (?:%|％|x|×|倍)                    # Percentage or multiplier
        |
        \d[\d,]*(?:\.\d+)?                # General number
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

CITATION_PATTERN = re.compile(r"\[\d+\]")


def detect_quantitative_claims(answer: str) -> dict:
    """
    Detect sentences containing numbers but no citations.

    This is a heuristic detector.
    It does not determine whether a claim is true or false.
    """

    findings = []

    # Process each line separately to preserve report structure.
    for line_number, line in enumerate(answer.splitlines(), start=1):

        stripped_line = line.strip()

        if not stripped_line:
            continue

        # Ignore Markdown headings to avoid section numbers.
        if stripped_line.startswith("#"):
            continue

        # Remove citation markers before checking for numbers.
        text_without_citations = CITATION_PATTERN.sub("", stripped_line)

        # Split a line into sentences.
        sentences = re.split(r"(?<=[.!?])\s+", text_without_citations)

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            # Detect numeric expressions.
            if not NUMBER_PATTERN.search(sentence):
                continue

            # Check whether the original sentence contains a citation.
            has_citation = bool(CITATION_PATTERN.search(stripped_line))

            if not has_citation:
                findings.append({
                    "line": line_number,
                    "claim": sentence,
                    "issue": "Quantitative claim without citation",
                })

    return {
        "total_claims_without_citations": len(findings),
        "findings": findings,
        "is_valid": len(findings) == 0,
    }
