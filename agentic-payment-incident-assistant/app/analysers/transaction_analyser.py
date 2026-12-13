from collections import Counter
from typing import Any


def analyse_transactions(transactions: list[dict[str, Any]]) -> dict[str, Any]:
    if not transactions:
        return {
            "total_transactions": 0,
            "failed_transactions": 0,
            "response_codes": {},
            "dominant_response_code": None,
            "affected_destinations": [],
            "affected_merchants": [],
        }

    response_codes = Counter(str(t.get("response_code", "UNKNOWN")) for t in transactions)
    failures = [t for t in transactions if str(t.get("response_code")) != "00"]
    failed_destinations = sorted({str(t.get("destination")) for t in failures if t.get("destination")})
    failed_merchants = sorted({str(t.get("merchant_id")) for t in failures if t.get("merchant_id")})
    dominant = response_codes.most_common(1)[0][0]

    return {
        "total_transactions": len(transactions),
        "failed_transactions": len(failures),
        "response_codes": dict(response_codes),
        "dominant_response_code": dominant,
        "affected_destinations": failed_destinations,
        "affected_merchants": failed_merchants,
    }
