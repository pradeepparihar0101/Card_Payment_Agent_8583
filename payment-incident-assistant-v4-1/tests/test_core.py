from sqlalchemy import create_engine,select
from sqlalchemy.orm import Session
from app.db import Base,Incident
from app.generator import generate
from app.engine import ingest,detect,summary
from app.iofiles import parse_csv,parse_log
from pathlib import Path
def test_six_scenarios():
 for scenario in ['normal','mixed','issuer_timeout','system_error','format_error','decline_spike']:
  tx,logs=generate(300,scenario,seed=8500)
  assert len(tx)==len(logs)==300
  assert {x['correlation_id'] for x in tx}=={x['correlation_id'] for x in logs}
def test_ingest_and_detection():
 e=create_engine('sqlite:///:memory:');Base.metadata.create_all(e)
 tx,logs=generate(300,'issuer_timeout')
 with Session(e) as s:
  assert ingest(s,tx,logs)==(300,300)
  assert ingest(s,tx,logs)==(0,0)
  detect(s,.10,5)
  assert summary(s)['total']==300
  assert any(x.category=='ISSUER_TIMEOUT' for x in s.scalars(select(Incident)))
def test_files():
 base=Path(__file__).resolve().parents[1]/'sample_data'
 tx=parse_csv((base/'issuer_timeout_transactions.csv').read_bytes())
 logs=parse_log((base/'issuer_timeout_application.log').read_bytes())
 assert len(tx)==len(logs)==300
