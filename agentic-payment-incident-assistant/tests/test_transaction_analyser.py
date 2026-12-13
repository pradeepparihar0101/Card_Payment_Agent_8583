from app.analysers.transaction_analyser import analyse_transactions


def test_empty_transactions():
    result = analyse_transactions([])
    assert result["total_transactions"] == 0
    assert result["dominant_response_code"] is None


def test_response_code_summary():
    rows = [
        {"response_code": "91", "destination": "ISSUER_2", "merchant_id": "M1"},
        {"response_code": "91", "destination": "ISSUER_2", "merchant_id": "M1"},
        {"response_code": "00", "destination": "ISSUER_1", "merchant_id": "M2"},
    ]
    result = analyse_transactions(rows)
    assert result["failed_transactions"] == 2
    assert result["dominant_response_code"] == "91"
    assert result["affected_destinations"] == ["ISSUER_2"]
