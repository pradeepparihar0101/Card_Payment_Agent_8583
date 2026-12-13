import re
from typing import Any

_PATTERN_TEXT = {
    "issuer_timeout": r"issuer.*(?:timeout|timed out)|(?:timeout|timed out).*issuer",
    "database_error": r"database.*(?:error|pool exhausted)|connection pool exhausted",
    "invalid_message": r"(?:invalid|missing).*(?:field|bitmap|mti)",
}
PATTERNS = {name: re.compile(pattern, re.IGNORECASE) for name, pattern in _PATTERN_TEXT.items()}


def analyse_logs(logs: list[dict[str, Any]]) -> dict[str, Any]:
    matched: list[str] = []
    relevant: list[dict[str, Any]] = []
    for log in logs:
        message = str(log.get("message", ""))
        names = [name for name, pattern in PATTERNS.items() if pattern.search(message)]
        if names:
            matched.extend(names)
            relevant.append(log)
    return {
        "log_patterns": sorted(set(matched)),
        "relevant_logs": relevant[:20],
        "components": sorted({str(x.get("component")) for x in relevant if x.get("component")}),
    }
