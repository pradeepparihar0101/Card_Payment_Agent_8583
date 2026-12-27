import random
from datetime import datetime,timedelta
SCENARIOS=['issuer_timeout','system_error','format_error','decline_spike','mixed','normal']
def generate(n=1000,scenario='mixed',seed=8583):
 if not 1<=n<=100000:raise ValueError('n must be 1..100000')
 if scenario not in SCENARIOS:raise ValueError('Unknown scenario')
 rng=random.Random(seed);txs=[];logs=[];base=datetime(2026,12,13,10,0,0)
 for i in range(n):
  ts=base+timedelta(seconds=i*2)
  issuer=rng.choice(['ISSUER_A','ISSUER_B','ISSUER_C'])
  rc=rng.choices(['00','05','51','91','96','30'],weights=[82,7,4,4,2,1])[0]
  if scenario!='normal' and n//3<=i<2*n//3:
   code={'issuer_timeout':'91','system_error':'96','format_error':'30','decline_spike':'05','mixed':rng.choice(['91','96','30'])}.get(scenario)
   if code and (scenario=='mixed' or issuer=='ISSUER_B'):rc=code
  corr=f'C{seed:05d}{i:06d}'
  txs.append(dict(transaction_id=f'T{seed:05d}{i:06d}',correlation_id=corr,event_time=ts,issuer=issuer,merchant_id=f'M{rng.randint(100,120)}',channel=rng.choice(['POS','ECOM','ATM']),amount=round(rng.uniform(1,1000),2),response_code=rc))
  level,comp,msg={'00':('INFO','issuer-connector','Authorisation approved'),'05':('WARN','issuer-connector','Issuer declined transaction'),'51':('WARN','issuer-connector','Insufficient funds'),'91':('ERROR','issuer-connector','Issuer connection timeout'),'96':('ERROR','payment-switch','System malfunction'),'30':('ERROR','iso-parser','ISO 8583 format validation failed')}[rc]
  logs.append(dict(event_time=ts+timedelta(milliseconds=200),level=level,component=comp,correlation_id=corr,message=msg))
 return txs,logs
