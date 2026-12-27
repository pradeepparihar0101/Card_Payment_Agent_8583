import csv,io
from datetime import datetime
REQUIRED={'transaction_id','correlation_id','event_time','issuer','merchant_id','channel','amount','response_code'}
def parse_csv(data):
 r=csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
 if not r.fieldnames or not REQUIRED.issubset(r.fieldnames):raise ValueError('Missing CSV columns: '+', '.join(sorted(REQUIRED-set(r.fieldnames or []))))
 return [{**{k:x[k] for k in REQUIRED if k not in ('event_time','amount')},'event_time':datetime.fromisoformat(x['event_time']),'amount':float(x['amount'])} for x in r]
def parse_log(data):
 out=[]
 for line in data.decode('utf-8-sig').splitlines():
  if not line.strip():continue
  parts=line.split('|',4)
  if len(parts)!=5:raise ValueError('Expected timestamp|level|component|correlation_id|message')
  ts,level,comp,corr,msg=parts
  out.append(dict(event_time=datetime.fromisoformat(ts),level=level,component=comp,correlation_id=corr,message=msg))
 return out
