import re
from urllib.parse import urlsplit, urlunsplit

SOURCE_DOMAINS = {
    "government_academic": [".gov.vn", ".gov", ".edu.vn", ".edu", "arxiv.org", "acm.org", "ieee.org", "nature.com", "sciencedirect.com", "springer.com"],
    "news_media": ["reuters.com", "bbc.com", "vnexpress.net", "tuoitre.vn", "thanhnien.vn", "vietnamnet.vn", "vneconomy.vn"],
    "job_platform": ["linkedin.com", "itviec.com", "topcv.vn", "vietnamworks.com", "indeed.com", "glassdoor.com"],
    "social_media": ["facebook.com", "reddit.com", "x.com", "twitter.com", "youtube.com", "tiktok.com"],
}

# Both citation styles are accepted and normalized for validation.
CITATION_PATTERN = re.compile(r"\[\s*(\d+)\s*\]|【\s*(\d+)\s*】")


def classify_source(url: str) -> str:
    if not isinstance(url, str) or not url.strip():
        return "unknown"
    try:
        hostname = (urlsplit(url.strip()).hostname or "").lower().removeprefix("www.")
        if not hostname:
            return "unknown"
        for category, domains in SOURCE_DOMAINS.items():
            for domain in domains:
                domain = domain.lower().removeprefix(".")
                if hostname == domain or hostname.endswith("." + domain):
                    return category
        return "company_or_blog"
    except ValueError:
        return "unknown"


def _normalize_url(url: str) -> str:
    try:
        parsed = urlsplit(url.strip())
        host = (parsed.hostname or "").lower().removeprefix("www.")
        if not host:
            return url.strip().rstrip("/")
        port = parsed.port
        if port and not ((parsed.scheme.lower() == "http" and port == 80) or (parsed.scheme.lower() == "https" and port == 443)):
            host = f"{host}:{port}"
        return urlunsplit((parsed.scheme.lower(), host, parsed.path.rstrip("/"), parsed.query, ""))
    except ValueError:
        return url.strip().rstrip("/")


def _validate_url(url: str) -> bool:
    if not isinstance(url, str) or not url.strip() or any(c.isspace() for c in url):
        return False
    try:
        parsed = urlsplit(url.strip())
        if parsed.scheme.lower() not in ("http", "https") or not parsed.hostname:
            return False
        return parsed.port is None or 1 <= parsed.port <= 65535
    except ValueError:
        return False


def validate_citations(answer: str, sources: list[dict] | None) -> dict:
    """Validate reference/citation structure, not semantic evidence support."""
    answer = answer if isinstance(answer, str) else ""
    sources = sources if isinstance(sources, list) else []
    matches = list(CITATION_PATTERN.finditer(answer))
    occurrences = [int(m.group(1) or m.group(2)) for m in matches]
    found = set(occurrences)
    available = set(range(1, len(sources) + 1))
    missing = sorted(found - available)
    unused = sorted(available - found)

    invalid, duplicates, classifications = [], [], []
    seen = {}
    for i, source in enumerate(sources, 1):
        if not isinstance(source, dict):
            invalid.append({"reference": i, "problem": "Source metadata must be a dictionary."})
            continue
        title, url = source.get("title"), source.get("url")
        if not isinstance(title, str) or not title.strip():
            invalid.append({"reference": i, "problem": "Missing or invalid title."})
        if not _validate_url(url):
            invalid.append({"reference": i, "problem": "Missing or invalid URL."})
            continue
        normalized = _normalize_url(url)
        if normalized in seen:
            duplicates.append({"reference": i, "duplicate_of": seen[normalized]})
        else:
            seen[normalized] = i
        classifications.append({"reference": i, "title": title, "url": url, "category": classify_source(url)})

    warnings = []
    if missing: warnings.append("Some citations do not have matching references.")
    if unused: warnings.append("Some references are not cited in the answer.")
    if invalid: warnings.append("Some references have missing or invalid metadata.")
    if duplicates: warnings.append("Duplicate source URLs were detected.")
    if any(x["category"] in ("social_media", "company_or_blog") for x in classifications):
        warnings.append("Some sources require additional manual reliability checks.")

    # Unused references are reported but do not invalidate citation integrity:
    # retaining unused sources preserves original source numbering and context.
    is_valid = not (missing or invalid or duplicates)
    return {
        "is_valid": is_valid,
        "total_sources": len(sources),
        "citation_count": len(occurrences),
        "citations_found": sorted(found),
        "missing_references": missing,
        "unused_references": unused,
        "invalid_references": invalid,
        "duplicate_urls": duplicates,
        "malformed_citations": [],
        "unicode_citations": [],
        "source_classifications": classifications,
        "warnings": warnings,
        "validation_scope": "Structural validation only. Semantic citation support requires a separate evidence verification process.",
    }
