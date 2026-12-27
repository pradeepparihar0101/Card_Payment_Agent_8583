from collections import defaultdict
from sqlalchemy import select,func
from .db import Transaction,AppLog,Incident
CATEGORIES={'91':'ISSUER_TIMEOUT','96':'SYSTEM_MALFUNCTION','30':'FORMAT_ERROR','05':'DECLINE_SPIKE'}
RECOMMENDATIONS={'ISSUER_TIMEOUT':'Check issuer endpoint availability, connector latency, routing and network timeout metrics.','SYSTEM_MALFUNCTION':'Inspect payment-switch exceptions, dependent services and recent deployments.','FORMAT_ERROR':'Compare ISO 8583 field layouts, MTI, bitmap and message-validation logs.','DECLINE_SPIKE':'Check issuer decline reasons, merchant/channel mix and historical baseline.'}
def ingest(s,txs,logs):
 ids={x for (x,) in s.execute(select(Transaction.transaction_id))}
 existing_corr={x for (x,) in s.execute(select(AppLog.correlation_id))}
 fresh=[];seen=set(ids)
 for t in txs:
  if t['transaction_id'] not in seen:fresh.append(t);seen.add(t['transaction_id'])
 fresh_logs=[];seen_corr=set(existing_corr)
 for l in logs:
  if l['correlation_id'] not in seen_corr:fresh_logs.append(l);seen_corr.add(l['correlation_id'])
 s.add_all(Transaction(**x) for x in fresh)
 s.add_all(AppLog(**x) for x in fresh_logs)
 s.commit();return len(fresh),len(fresh_logs)
def detect(s,threshold=.15,min_count=5):
 if not 0<=threshold<=1 or min_count<1:raise ValueError('Invalid threshold/count')
 txs=s.scalars(select(Transaction)).all();group=defaultdict(list)
 for t in txs:group[t.issuer].append(t)
 created=[]
 for issuer,items in group.items():
  for code,category in CATEGORIES.items():
   matching=[t for t in items if t.response_code==code];rate=len(matching)/len(items)
   if len(matching)<min_count or rate<threshold:continue
   corrs=[t.correlation_id for t in matching[:20]]
   related=s.scalars(select(AppLog).where(AppLog.correlation_id.in_(corrs)).limit(5)).all()
   evidence=f'{len(matching)} of {len(items)} {issuer} transactions returned {code} ({rate:.1%}). Sample logs: '+'; '.join(f'{l.correlation_id}: {l.message}' for l in related)
   key=f'{issuer}:{category}'
   obj=s.scalar(select(Incident).where(Incident.incident_key==key))
   if obj is None:
    obj=Incident(incident_key=key,issuer=issuer,category=category,count=len(matching),total=len(items),rate=rate,severity='HIGH' if rate>=.30 else 'MEDIUM',evidence=evidence,status='OPEN');s.add(obj);created.append(key)
   else:
    obj.count=len(matching);obj.total=len(items);obj.rate=rate;obj.evidence=evidence;obj.severity='HIGH' if rate>=.30 else 'MEDIUM'
 s.commit();return created
def summary(s):
 codes=dict(s.execute(select(Transaction.response_code,func.count()).group_by(Transaction.response_code)).all())
 total=sum(codes.values())
 return dict(total=total,response_codes=codes,incidents=s.scalar(select(func.count()).select_from(Incident)) or 0)
