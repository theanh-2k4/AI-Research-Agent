import re
import unicodedata

# Quantities need a unit/context; standalone years are intentionally excluded.
QUANTITATIVE_PATTERN = re.compile(r"""
    (?:[$€£₫]\s*\d[\d,.]*
    |\d[\d,.]*\s*(?:%|％)
    |\d[\d,.]*\s*(?:x|×|倍)
    |\d[\d,.]*\s*:\s*\d[\d,.]*
    |\d[\d,.]*\s*(?:million|billion|thousand|engineers?|developers?|employees?|workers?|users?|customers?|companies|organizations|jobs|postings|vacancies|positions|candidates|respondents|participants|percent|percentage|VND|USD|EUR|GBP|years?|months?|weeks?|days?|hours?|minutes?)\b)
""", re.IGNORECASE | re.VERBOSE)
CITATION_PATTERN = re.compile(r"\[(\d+)\]|【\s*(\d+)\s*】")
TARGET_CONTEXT_PATTERN = re.compile(r"^\s*(?:(?:our|the|a)\s+)?(?:target|goal|objective|aim)\b", re.I)


def _normalize_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text).replace("\u00a0", " ").replace("\u202f", " ").replace("\u2007", " ")


def _strip_markdown(line: str) -> str:
    line = re.sub(r"^\s*(?:[-*+]\s+|\d+\.\s+)", "", line)
    return line.strip()


def detect_quantitative_claims(answer: str) -> dict:
    """Find likely uncited quantitative claims; heuristic, not fact-checking."""
    if not isinstance(answer, str) or not answer.strip():
        return {"is_valid": False, "total_claims": 0, "findings": [], "message": "The research answer is empty."}

    findings = []
    text = _normalize_text(answer)
    in_code = False
    for line_no, raw_line in enumerate(text.splitlines(), 1):
        line = raw_line.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line or line.startswith("#") or line.startswith("|"):
            continue
        line = _strip_markdown(line)
        # Split at sentence endings, but keep decimal points inside numbers.
        sentences = re.split(r"(?<=[!?])\s+|(?<=[.])\s+(?=[A-ZÀ-Ỵ0-9])", line)
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or TARGET_CONTEXT_PATTERN.search(sentence):
                continue
            # Remove source markers before numeric detection, retain them for citation test.
            number_text = CITATION_PATTERN.sub("", sentence)
            matches = [m.group(0) for m in QUANTITATIVE_PATTERN.finditer(number_text)]
            if matches and not CITATION_PATTERN.search(sentence):
                findings.append({"line": line_no, "sentence": sentence, "detected_numbers": matches,
                                 "issue": "Quantitative claim does not contain a citation."})

    count = len(findings)
    return {"is_valid": count == 0, "total_claims": count, "findings": findings,
            "message": "All detected quantitative claims have citations." if not count else f"Found {count} quantitative claim(s) without citations."}
