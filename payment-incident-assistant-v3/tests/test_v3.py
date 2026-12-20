import pytest
from app.parsers.uploads import parse_transactions,parse_logs,correlate
from app.services.investigation import investigate

def test_upload_correlation_and_rule():
    tx=parse_transactions(b"transaction_id,correlation_id,response_code,destination\nT1,C1,91,I2\n")
    logs=parse_logs(b"2026|ERROR|issuer|C1|Issuer timeout\n","x.log")
    assert correlate(tx,logs)["matched_count"]==1
    assert investigate({"transactions":tx,"logs":logs})["conclusion"]["status"]=="determined"

def test_missing_required_column():
    with pytest.raises(ValueError):parse_transactions(b"transaction_id,response_code\nT1,91\n")

def test_uncertain_case():
    result=investigate({"transactions":[{"transaction_id":"T","correlation_id":"C","response_code":"05"}],"logs":[{"correlation_id":"C","message":"normal"}]})
    assert result["conclusion"]["status"]=="uncertain"
