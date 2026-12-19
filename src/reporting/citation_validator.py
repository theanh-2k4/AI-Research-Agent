
import re
from urllib.parse import urlparse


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



def classify_source(url: str) -> str:
    """
    Classify a source based on its domain.
    This is a heuristic classification only.
    """

    try:
        hostname = urlparse(url).hostname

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



def validate_citations(answer: str, sources: list[dict]) -> dict:
    """
    Validate citation numbers and reference metadata.
    """

    # 1. Extract citation numbers
    citation_pattern = r"\[(\d+)\]"

    found_citations = {
        int(number)
        for number in re.findall(citation_pattern, answer)
    }

    # 2. Available reference numbers
    available_references = set(range(1, len(sources) + 1))

    # 3. Find missing and unused references
    missing_references = sorted(
        found_citations - available_references
    )

    unused_references = sorted(
        available_references - found_citations
    )

    # 4. Validate source metadata and classify domains
    invalid_references = []
    seen_urls = {}
    duplicate_urls = []
    source_classifications = []

    for index, source in enumerate(sources, start=1):
        title = source.get("title", "")
        url = source.get("url", "")

        if not isinstance(title, str) or not title.strip():
            invalid_references.append({
                "reference": index,
                "problem": "Missing or invalid title"
            })

        if not isinstance(url, str):
            invalid_references.append({
                "reference": index,
                "problem": "Invalid URL format"
            })
            continue

        parsed_url = urlparse(url)

        if (
            parsed_url.scheme not in ("http", "https")
            or not parsed_url.netloc
        ):
            invalid_references.append({
                "reference": index,
                "problem": "Invalid URL"
            })
            continue

        normalized_url = url.rstrip("/").lower()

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

    # 5. Build warnings
    warnings = []

    if missing_references:
        warnings.append(
            "Some citations do not have matching references."
        )

    if unused_references:
        warnings.append(
            "Some references are not cited in the answer."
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

    # 6. Overall structural validation
    is_valid = (
        not missing_references
        and not invalid_references
        and not duplicate_urls
    )

    return {
        "is_valid": is_valid,
        "total_sources": len(sources),
        "citations_found": sorted(found_citations),
        "missing_references": missing_references,
        "unused_references": unused_references,
        "invalid_references": invalid_references,
        "duplicate_urls": duplicate_urls,
        "source_classifications": source_classifications,
        "warnings": warnings,
    }
