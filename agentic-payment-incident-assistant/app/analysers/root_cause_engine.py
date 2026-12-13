from typing import Any


def determine_root_cause(evidence: dict[str, Any]) -> dict[str, str | None]:
    dominant = evidence.get("dominant_response_code")
    patterns = set(evidence.get("log_patterns", []))
    destinations = evidence.get("affected_destinations", [])

    if dominant == "91" and "issuer_timeout" in patterns and len(destinations) == 1:
        return {
            "status": "determined",
            "root_cause": "The issuer destination is unavailable or timing out.",
            "confidence": "high",
            "source": "rule_engine",
            "next_step": "Check issuer connector health, network reachability and timeout/reversal handling.",
        }
    if "database_error" in patterns:
        return {
            "status": "determined",
            "root_cause": "The application database connection pool is exhausted or unavailable.",
            "confidence": "high",
            "source": "rule_engine",
            "next_step": "Inspect pool utilisation, database sessions and recent connection failures.",
        }
    if "invalid_message" in patterns:
        return {
            "status": "determined",
            "root_cause": "The payment message failed deterministic message validation.",
            "confidence": "high",
            "source": "rule_engine",
            "next_step": "Validate MTI, bitmap and required data elements against the synthetic specification.",
        }
    return {
        "status": "uncertain",
        "root_cause": None,
        "confidence": "low",
        "source": "rule_engine",
        "next_step": "Collect more evidence or use the optional AI analysis on the compact evidence summary.",
    }
