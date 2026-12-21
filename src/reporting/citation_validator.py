
import re
from urllib.parse import urlsplit, urlunsplit


# Domain classification rules.
# These are heuristic categories, not proof of reliability.

SOURCE_DOMAINS = {
    "government_academic": [
        ".gov.vn",
        ".gov",
        ".edu.vn",
        ".edu",
        "arxiv.org",
        "acm.org",
        "ieee.org",
        "nature.com",
        "sciencedirect.com",
        "springer.com",
    ],
    "news_media": [
        "reuters.com",
        "bbc.com",
        "vnexpress.net",
        "tuoitre.vn",
        "thanhnien.vn",
        "vietnamnet.vn",
        "vneconomy.vn",
    ],
    "job_platform": [
        "linkedin.com",
        "itviec.com",
        "topcv.vn",
        "vietnamworks.com",
        "indeed.com",
        "glassdoor.com",
    ],
    "social_media": [
        "facebook.com",
        "reddit.com",
        "x.com",
        "twitter.com",
        "youtube.com",
        "tiktok.com",
    ],
}


CITATION_PATTERN = re.compile(r"\[(\d+)\]")
UNICODE_CITATION_PATTERN = re.compile(r"【\s*(\d+)\s*】")

# Detect numeric citation-like markers that do not follow [1] format.
MALFORMED_CITATION_PATTERN = re.compile(
    r"\[\s*\d+\s*\]"
)

# Detect unmatched numeric square brackets, such as [1 or 1].
UNMATCHED_CITATION_PATTERN = re.compile(
    r"(?<!\[)\[\s*\d+(?!\s*\])|(?<!\[)\d+\s*\](?!\])"
)


def classify_source(url: str) -> str:
    """
    Classify a source based on its domain.

    This is a heuristic classification only.
    It does not determine whether a source is trustworthy.
    """

    if not isinstance(url, str) or not url.strip():
        return "unknown"

    try:
        hostname = urlsplit(url.strip()).hostname

        if not hostname:
            return "unknown"

        hostname = hostname.lower().removeprefix("www.")

        for category, domains in SOURCE_DOMAINS.items():
            for domain in domains:
                domain = domain.lower().removeprefix(".")

                if hostname == domain or hostname.endswith("." + domain):
                    return category

        return "company_or_blog"

    except (ValueError, AttributeError):
        return "unknown"


def _normalize_url(url: str) -> str:
    """
    Normalize a URL for duplicate detection.

    - Ignore URL scheme capitalization.
    - Ignore hostname capitalization.
    - Remove www. prefix.
    - Remove trailing slashes.
    - Remove fragments.
    - Preserve case-sensitive paths and query parameters.
    """

    try:
        parsed = urlsplit(url.strip())

        hostname = (parsed.hostname or "").lower().removeprefix("www.")

        if not hostname:
            return url.strip()

        # Preserve a non-default port.
        port = parsed.port

        if port is not None:
            default_port = (
                parsed.scheme.lower() == "http" and port == 80
            ) or (
                parsed.scheme.lower() == "https" and port == 443
            )

            if not default_port:
                hostname = f"{hostname}:{port}"

        return urlunsplit((
            parsed.scheme.lower(),
            hostname,
            parsed.path.rstrip("/"),
            parsed.query,
            ""
        ))

    except (ValueError, AttributeError):
        return url.strip().rstrip("/")


def _validate_url(url: str) -> bool:
    """
    Check basic URL structure.

    This does not verify whether the URL is reachable
    or whether the webpage content supports a claim.
    """

    if not isinstance(url, str) or not url.strip():
        return False

    if any(character.isspace() for character in url):
        return False

    try:
        parsed = urlsplit(url.strip())

        if parsed.scheme.lower() not in ("http", "https"):
            return False

        if not parsed.hostname:
            return False

        # Accessing port also checks whether the port is valid.
        if parsed.port is not None:
            if not 1 <= parsed.port <= 65535:
                return False

        return True

    except (ValueError, AttributeError):
        return False


def validate_citations(
    answer: str,
    sources: list[dict] | None
) -> dict:
    """
    Validate citation structure and reference metadata.

    Checks:
    - Citation numbering.
    - Missing and unused references.
    - Malformed citation markers.
    - Reference title and URL metadata.
    - Duplicate URLs.
    - Heuristic source classification.

    This validator does not verify semantic support:
    a citation may be structurally valid while its source
    does not actually support the associated claim.
    """

    if not isinstance(answer, str):
        answer = ""

    if sources is None:
        sources = []

    if not isinstance(sources, list):
        sources = []

    # 1. Extract standard citation numbers.
    found_citations = {
        int(number)
        for number in CITATION_PATTERN.findall(answer)
    }

    citation_occurrences = CITATION_PATTERN.findall(answer)

    # 2. Available reference numbers.
    available_references = set(range(1, len(sources) + 1))

    # 3. Find missing and unused references.
    missing_references = sorted(
        found_citations - available_references
    )

    unused_references = sorted(
        available_references - found_citations
    )

    # 4. Detect malformed or non-standard citation markers.
    malformed_citations = []

    for match in MALFORMED_CITATION_PATTERN.finditer(answer):
        marker = match.group(0)

        if marker != marker.strip():
            malformed_citations.append({
                "marker": marker,
                "position": match.start(),
                "problem": "Whitespace inside citation marker."
            })

    for match in UNMATCHED_CITATION_PATTERN.finditer(answer):
        marker = match.group(0)

        malformed_citations.append({
            "marker": marker,
            "position": match.start(),
            "problem": "Unmatched or malformed square brackets."
        })

    unicode_citations = [
        {
            "marker": match.group(0),
            "position": match.start(),
        }
        for match in UNICODE_CITATION_PATTERN.finditer(answer)
    ]

    # 5. Validate source metadata and classify domains.
    invalid_references = []
    seen_urls = {}
    duplicate_urls = []
    source_classifications = []

    for index, source in enumerate(sources, start=1):

        if not isinstance(source, dict):
            invalid_references.append({
                "reference": index,
                "problem": "Source metadata must be a dictionary."
            })
            continue

        title = source.get("title", "")
        url = source.get("url", "")

        if not isinstance(title, str) or not title.strip():
            invalid_references.append({
                "reference": index,
                "problem": "Missing or invalid title."
            })

        if not isinstance(url, str) or not _validate_url(url):
            invalid_references.append({
                "reference": index,
                "problem": "Missing or invalid URL."
            })
            continue

        normalized_url = _normalize_url(url)

        if normalized_url in seen_urls:
            duplicate_urls.append({
                "reference": index,
                "duplicate_of": seen_urls[normalized_url]
            })
        else:
            seen_urls[normalized_url] = index

        category = classify_source(url)

        source_classifications.append({
            "reference": index,
            "title": title,
            "url": url,
            "category": category,
        })

    # 6. Build warnings.
    warnings = []

    if missing_references:
        warnings.append(
            "Some citations do not have matching references."
        )

    if unused_references:
        warnings.append(
            "Some references are not cited in the answer."
        )

    if malformed_citations:
        warnings.append(
            "Malformed citation markers were detected."
        )

    if unicode_citations:
        warnings.append(
            "Unicode citation brackets were detected. "
            "Use standard ASCII citation format such as [1]."
        )

    if invalid_references:
        warnings.append(
            "Some references have missing or invalid metadata."
        )

    if duplicate_urls:
        warnings.append(
            "Duplicate source URLs were detected."
        )

    if any(
        source["category"] in ("social_media", "company_or_blog")
        for source in source_classifications
    ):
        warnings.append(
            "Some sources require additional manual reliability checks."
        )

    # 7. Overall structural validation.
    is_valid = (
        not missing_references
        and not malformed_citations
        and not unicode_citations
        and not invalid_references
        and not duplicate_urls
    )

    return {
        "is_valid": is_valid,
        "total_sources": len(sources),
        "citation_count": len(citation_occurrences),
        "citations_found": sorted(found_citations),
        "missing_references": missing_references,
        "unused_references": unused_references,
        "invalid_references": invalid_references,
        "duplicate_urls": duplicate_urls,
        "malformed_citations": malformed_citations,
        "unicode_citations": unicode_citations,
        "source_classifications": source_classifications,
        "warnings": warnings,
        "validation_scope": (
            "Structural validation only. "
            "Semantic citation support requires manual review "
            "or a separate evidence verification process."
        ),
    }
