import pytest
from app.parsers.uploads import transactions,logs,correlate
from app.services.investigate import run
def test_uploads_and_rule():
 tx=transactions(b"transaction_id,correlation_id,response_code,destination\nT1,C1,91,I2\n")
 lg=logs(b"2026|ERROR|issuer|C1|Issuer timeout\n","x.log")
 assert correlate(tx,lg)['matched_count']==1
 assert run({'transactions':tx,'logs':lg})['conclusion']['status']=='determined'
def test_missing():
 with pytest.raises(ValueError):transactions(b"transaction_id,response_code\nT1,91\n")
def test_ambiguous():
 assert run({'transactions':[{'transaction_id':'T','correlation_id':'C','response_code':'05'}],'logs':[{'correlation_id':'C','message':'normal'}]})['conclusion']['status']=='uncertain'
