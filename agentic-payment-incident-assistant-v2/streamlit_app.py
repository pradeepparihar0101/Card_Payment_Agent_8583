import json
from pathlib import Path
import pandas as pd,streamlit as st
from app.parsers.uploads import transactions,logs
from app.services.investigate import run
R=Path(__file__).parent
st.set_page_config(page_title="Payment Incident Assistant",page_icon="💳",layout="wide")
st.title("Payment Incident Investigation Assistant")
st.caption("Upload synthetic transaction and log files, or use a prepared scenario. AI is optional.")
mode=st.sidebar.radio("Input source",["Prepared scenario","Upload files"]);scenario=None;key='uploaded'
if mode=="Prepared scenario":
 s=json.loads((R/'app/data/scenarios.json').read_text());key=st.sidebar.selectbox("Scenario",list(s),format_func=lambda x:s[x]['title']);scenario=s[key]
else:
 st.sidebar.warning("Synthetic or anonymised data only")
 tf=st.sidebar.file_uploader("Transaction CSV",type=['csv'],max_upload_size=10);lf=st.sidebar.file_uploader("Application log",type=['log','txt','csv','json','jsonl'],max_upload_size=10)
 if tf and lf:
  try:scenario={'title':'Uploaded incident','description':f'{tf.name} + {lf.name}','transactions':transactions(tf.getvalue()),'logs':logs(lf.getvalue(),lf.name)}
  except ValueError as e:st.error(str(e))
 else:
  st.info("Upload both files. CSV requires transaction_id, correlation_id and response_code. Pipe log: event_time|level|component|correlation_id|message")
if scenario:
 st.subheader(scenario['title']);st.write(scenario['description'])
 if st.button("Run investigation",type="primary"):st.session_state.result=run(scenario);st.session_state.scenario=scenario;st.session_state.pop('ai',None)
if 'result' in st.session_state:
 e=st.session_state.result['evidence'];c=st.session_state.result['conclusion'];s=st.session_state.scenario
 a,b,d,f=st.columns(4);a.metric('Transactions',e['total_transactions']);b.metric('Failed',e['failed_transactions']);d.metric('Matched correlations',e['matched_count']);f.metric('Confidence',c['confidence'].title())
 st.subheader('Failure summary');df=pd.DataFrame([{'response_code':k,'count':v} for k,v in e['response_codes'].items()]);st.bar_chart(df.set_index('response_code'))
 with st.expander('Transactions',expanded=True):st.dataframe(pd.DataFrame(s['transactions']),use_container_width=True)
 with st.expander('Logs',expanded=True):st.dataframe(pd.DataFrame(s['logs']),use_container_width=True);st.write('Patterns:',e['log_patterns'] or 'None')
 st.subheader('Correlation');st.write('Matched IDs:',e['matched_correlation_ids'] or 'None');st.write('Unmatched transaction IDs:',e['unmatched_transaction_ids'][:20] or 'None')
 st.subheader('Conclusion');st.success(c['root_cause']) if c['status']=='determined' else st.warning('Rules cannot establish a root cause.');st.write('Next step:',c['next_step'])
 try:api=st.secrets.get('ANTHROPIC_API_KEY','');model=st.secrets.get('CLAUDE_MODEL','claude-haiku-4-5')
 except Exception:api='';model='claude-haiku-4-5'
 if c['status']=='uncertain' and api and st.button('Analyse once with Claude'):
  from app.services.ai import AI
  st.session_state.ai=AI(api,model).analyse(e)
 if c['status']=='uncertain' and not api:st.info('Add ANTHROPIC_API_KEY to secrets to enable optional AI analysis.')
 if 'ai' in st.session_state:st.write(st.session_state.ai['text']);st.caption(str(st.session_state.ai))
 report={'incident':s['title'],'evidence':e,'conclusion':c,'ai':st.session_state.get('ai')};st.download_button('Download JSON report',json.dumps(report,indent=2),f'{key}_report.json','application/json')
