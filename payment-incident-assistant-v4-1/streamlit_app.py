
import streamlit as st
import pandas as pd
from sqlalchemy import select,func,or_
from app.db import make_engine,init_db,get_session,Transaction,AppLog,Incident
from app.generator import generate,SCENARIOS
from app.engine import ingest,detect,summary,RECOMMENDATIONS
from app.iofiles import parse_csv,parse_log
from app.claude_service import config,check_authentication,explain
st.set_page_config(page_title='Payment Incident Assistant V4.1',layout='wide')
st.title('Payment Incident Assistant V4.1')
st.caption('Python-first incident monitoring | SQLite by default | Optional PostgreSQL and paid Claude')
@st.cache_resource
def database():
 e=make_engine();init_db(e);return e
try:engine=database()
except Exception as exc:st.error(f'Database connection error: {exc}');st.stop()
with get_session(engine) as s:
 stats=summary(s)
 issuers=s.scalars(select(Transaction.issuer).distinct().order_by(Transaction.issuer)).all()
 incidents=s.scalars(select(Incident).order_by(Incident.id.desc())).all()
 selected_ids=[x.id for x in incidents]
with st.sidebar:
 st.subheader('Investigation settings')
 issuer_filter=st.selectbox('Issuer', ['All']+issuers)
 st.caption('All data is synthetic. API calls to Claude may incur charges.')
t1,t2,t3,t4,t5,t6,t7=st.tabs(['Dashboard','Transactions','Application Logs','Incident Detection','Root Cause Analysis','Ask Claude','Data Management'])
with t1:
 a,b,c,d=st.columns(4)
 a.metric('Transactions',stats['total'])
 approved=stats['response_codes'].get('00',0)
 b.metric('Approved',approved)
 c.metric('Approval rate',f'{approved/stats["total"]:.1%}' if stats['total'] else 'N/A')
 d.metric('Detected incidents',stats['incidents'])
 st.subheader('Response-code distribution')
 if stats['response_codes']:
  df=pd.DataFrame([{'Response code':k,'Count':v} for k,v in stats['response_codes'].items()]).set_index('Response code')
  st.bar_chart(df)
 else:st.info('Use Data Management to generate or upload transactions.')
 with get_session(engine) as s:
  issuer_counts=s.execute(select(Transaction.issuer,Transaction.response_code,func.count()).group_by(Transaction.issuer,Transaction.response_code)).all()
 if issuer_counts:
  frame=pd.DataFrame(issuer_counts,columns=['Issuer','Code','Count'])
  st.subheader('Issuer performance')
  st.dataframe(frame.pivot_table(index='Issuer',columns='Code',values='Count',aggfunc='sum',fill_value=0),use_container_width=True)
with t2:
 st.subheader('Search transactions')
 search=st.text_input('Transaction or correlation ID',key='tx_search')
 code=st.selectbox('Response code',['All','00','05','51','91','96','30'])
 page=st.number_input('Page',min_value=1,value=1,step=1,key='txpage')
 q=select(Transaction)
 if issuer_filter!='All':q=q.where(Transaction.issuer==issuer_filter)
 if code!='All':q=q.where(Transaction.response_code==code)
 if search.strip():q=q.where(or_(Transaction.transaction_id.contains(search.strip()),Transaction.correlation_id.contains(search.strip())))
 with get_session(engine) as s:
  count=s.scalar(select(func.count()).select_from(q.subquery())) or 0
  rows=s.scalars(q.order_by(Transaction.id.desc()).limit(100).offset((int(page)-1)*100)).all()
 st.caption(f'{count} matching transactions; showing up to 100 per page')
 if rows:st.dataframe(pd.DataFrame([dict(transaction_id=x.transaction_id,correlation_id=x.correlation_id,issuer=x.issuer,response_code=x.response_code,amount=x.amount,channel=x.channel,merchant_id=x.merchant_id,time=x.event_time) for x in rows]),use_container_width=True)
 else:st.info('No matching transactions.')
with t3:
 st.subheader('Correlated application logs')
 corr=st.text_input('Correlation ID contains',key='log_corr')
 level=st.selectbox('Log level',['All','INFO','WARN','ERROR'])
 logpage=st.number_input('Log page',min_value=1,value=1,key='logpage')
 q=select(AppLog)
 if corr.strip():q=q.where(AppLog.correlation_id.contains(corr.strip()))
 if level!='All':q=q.where(AppLog.level==level)
 with get_session(engine) as s:
  logs=s.scalars(q.order_by(AppLog.id.desc()).limit(100).offset((int(logpage)-1)*100)).all()
 if logs:st.dataframe(pd.DataFrame([dict(time=x.event_time,level=x.level,component=x.component,correlation_id=x.correlation_id,message=x.message) for x in logs]),use_container_width=True)
 else:st.info('No matching logs.')
with t4:
 st.subheader('Python incident detection')
 threshold=st.slider('Response-code rate threshold',.01,.80,.15,.01)
 minimum=st.number_input('Minimum affected transactions',min_value=1,max_value=10000,value=5)
 if st.button('Run detection',type='primary'):
  with get_session(engine) as s:created=detect(s,threshold,int(minimum))
  st.success(f'Created {len(created)} new incident(s); existing incidents updated.')
  st.rerun()
 st.caption('Rules group all stored transactions by issuer and response code, not by rolling time window.')
 if incidents:
  st.dataframe(pd.DataFrame([dict(ID=x.id,Issuer=x.issuer,Category=x.category,Count=x.count,Total=x.total,Rate=f'{x.rate:.1%}',Severity=x.severity,Status=x.status) for x in incidents]),use_container_width=True)
 else:st.info('No incidents yet. Generate or upload data, then run detection.')
with t5:
 st.subheader('Root cause evidence')
 if incidents:
  iid=st.selectbox('Incident',selected_ids,format_func=lambda i:next(f'{x.incident_key} (#{x.id})' for x in incidents if x.id==i),key='rca')
  item=next(x for x in incidents if x.id==iid)
  st.metric('Severity',item.severity)
  st.write('**Observed evidence**')
  st.info(item.evidence)
  st.write('**Suggested investigation**')
  st.write(RECOMMENDATIONS.get(item.category,'Review transaction and application log evidence.'))
  st.warning('A matching rule is not proof of the underlying root cause. Validate against additional evidence.')
 else:st.info('Run incident detection first.')
with t6:
 st.subheader('Ask Claude (optional paid API)')
 key,model,_=config()
 st.write('Key present:',bool(key),'| Configured model:',model or '(missing)')
 if st.button('Check Anthropic authentication (no generation)'):
  try:check_authentication();st.success('Anthropic accepted the credentials for a model-list request.')
  except Exception as exc:st.error(f'Authentication test failed: {type(exc).__name__}: {exc}')
 if incidents:
  iid=st.selectbox('Incident to explain',selected_ids,format_func=lambda i:next(x.incident_key for x in incidents if x.id==i),key='claude_inc')
  question=st.text_area('Your question','Explain the likely root cause, supporting evidence, uncertainties and next steps.')
  if st.button('Ask Claude for RCA (paid request)',type='primary'):
   try:
    item=next(x for x in incidents if x.id==iid)
    answer,inp,out=explain(item,question)
    st.markdown(answer);st.caption(f'Tokens: input {inp}, output {out}, total {inp+out}')
   except Exception as exc:st.error(f'Claude request failed: {type(exc).__name__}: {exc}')
 else:st.info('Detect an incident before asking Claude.')
with t7:
 st.subheader('Generate synthetic test data')
 n=st.number_input('Transactions to generate',min_value=10,max_value=100000,value=1000,step=100)
 scenario=st.selectbox('Incident scenario',SCENARIOS)
 seed=st.number_input('Unique seed (change to generate new IDs)',min_value=1,max_value=99999,value=8583)
 if st.button('Generate and save to database',type='primary'):
  txs,logs=generate(int(n),scenario,int(seed))
  with get_session(engine) as s:a,b=ingest(s,txs,logs)
  st.success(f'Inserted {a} transactions and {b} logs.');st.rerun()
 st.divider()
 st.subheader('Upload matching CSV and application log')
 txfile=st.file_uploader('Transaction CSV',type=['csv'])
 logfile=st.file_uploader('Application log',type=['log','txt'])
 if st.button('Import files'):
  if txfile is None or logfile is None:st.warning('Choose both files.')
  else:
   try:
    txs=parse_csv(txfile.getvalue());logs=parse_log(logfile.getvalue())
    with get_session(engine) as s:a,b=ingest(s,txs,logs)
    st.success(f'Inserted {a} transactions and {b} logs.');st.rerun()
   except Exception as exc:st.error(f'Import error: {exc}')
 st.caption('SQLite persists in payment_v4.db. PostgreSQL can be configured through DATABASE_URL. Existing records are retained across restarts.')
