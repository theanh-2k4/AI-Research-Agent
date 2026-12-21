
import re
import unicodedata


# Detect quantitative claims such as:
# 25%, $2,000, 500 engineers, 3:1, 20 million users, 2026.
QUANTITATIVE_PATTERN = re.compile(
    r"""
    (?:
        [$€£₫]\s*\d[\d,]*(?:\.\d+)?              # Currency before number
        |
        \d[\d,]*(?:\.\d+)?\s*(?:%|％)             # Percentage
        |
        \d[\d,]*(?:\.\d+)?\s*(?:x|×|倍)           # Multipliers
        |
        \d[\d,]*(?:\.\d+)?\s*:\s*\d[\d,]*(?:\.\d+)?  # Ratios
        |
        \b(?:19|20)\d{2}\b                       # Years: 1900–2099
        |
        \d[\d,]*(?:\.\d+)?\s*
        (?:
            million|billion|thousand|
            engineers?|developers?|employees?|
            workers?|users?|customers?|
            companies|organizations|
            jobs|postings|vacancies|
            positions|candidates|
            respondents|participants|
            percent|percentage|
            VND|USD|EUR|GBP|
            years?|months?|weeks?|days?|
            hours?|minutes?
        )\b
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

CITATION_PATTERN = re.compile(r"\[\s*\d+\s*\]")

# Only skip sentences explicitly describing a target or objective.
# Do not skip ordinary factual claims just because they mention a target.
TARGET_CONTEXT_PATTERN = re.compile(
    r"""
    ^\s*
    (?:
        (?:our|the|a)\s+
    )?
    (?:target|goal|objective|aim)
    \b
    """,
    re.IGNORECASE | re.VERBOSE,
)


def _normalize_text(text: str) -> str:
    """Normalize Unicode characters and whitespace for reliable matching."""
    text = unicodedata.normalize("NFKC", text)

    # Normalize non-breaking and unusual Unicode spaces.
    text = re.sub(r"[\u00A0\u202F\u2007]", " ", text)

    return text


def _is_target_statement(sentence: str) -> bool:
    """
    Identify explicit target/objective statements.

    These describe intended goals rather than verified factual claims.
    """
    return bool(TARGET_CONTEXT_PATTERN.search(sentence))


def detect_quantitative_claims(answer: str) -> dict:
    """
    Detect quantitative claims that do not have citations.

    This validator uses regular expressions and heuristics.
    It does not verify whether a citation actually supports
    the associated claim.
    """

    findings = []

    if not answer or not answer.strip():
        return {
            "is_valid": False,
            "total_claims": 0,
            "findings": [],
            "message": "The research answer is empty.",
        }

    normalized_answer = _normalize_text(answer)

    for line_number, line in enumerate(
        normalized_answer.splitlines(),
        start=1,
    ):
        stripped_line = line.strip()

        if not stripped_line:
            continue

        # Ignore Markdown headings.
        if stripped_line.startswith("#"):
            continue

        # Ignore generated metadata.
        if stripped_line.startswith("**Generated at:"):
            continue

        # Remove Markdown list markers.
        cleaned_line = re.sub(
            r"^\s*(?:[-*+]|\d+\.)\s+",
            "",
            stripped_line,
        )

        # Validate citations sentence by sentence.
        sentences = re.split(
            r"(?<=[.!?])\s+",
            cleaned_line,
        )

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            # Explicit goals are not treated as verified factual claims.
            if _is_target_statement(sentence):
                continue

            # Remove citation markers before detecting numbers.
            text_without_citations = CITATION_PATTERN.sub(
                "",
                sentence,
            )

            matches = QUANTITATIVE_PATTERN.findall(
                text_without_citations
            )

            if not matches:
                continue

            # A citation must appear in the same sentence.
            has_citation = bool(
                CITATION_PATTERN.search(sentence)
            )

            if not has_citation:
                findings.append({
                    "line": line_number,
                    "sentence": sentence,
                    "detected_numbers": matches,
                    "issue": (
                        "Quantitative claim does not contain "
                        "a citation."
                    ),
                })

    total_claims = len(findings)

    return {
        "is_valid": total_claims == 0,
        "total_claims": total_claims,
        "findings": findings,
        "message": (
            "All detected quantitative claims have citations."
            if total_claims == 0
            else (
                f"Found {total_claims} quantitative claim(s) "
                "without citations."
            )
        ),
    }
