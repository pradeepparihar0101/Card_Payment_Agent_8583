import json
import os
from pathlib import Path
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from app.parsers.uploads import parse_transactions,parse_logs
from app.services.investigation import investigate

load_dotenv()
ROOT=Path(__file__).parent

def clear_incident():
    for key in ["result","active_source","chat_history","token_total"]:st.session_state.pop(key,None)
def api_key():
    value=os.getenv("ANTHROPIC_API_KEY","")
    if not value:
        try:value=st.secrets.get("ANTHROPIC_API_KEY","")
        except Exception:pass
    return value

st.set_page_config(page_title="Payment Incident Assistant V3",page_icon="💳",layout="wide")
st.title("Payment Incident Investigation Assistant V3")
st.caption("Python-first evidence analysis with grounded Claude Q&A and per-answer token usage.")
mode=st.sidebar.radio("Input source",["Prepared scenario","Upload files"],on_change=clear_incident)
source=None;source_name="incident"
if mode=="Prepared scenario":
    scenarios=json.loads((ROOT/'app/data/scenarios.json').read_text())
    source_name=st.sidebar.selectbox("Scenario",list(scenarios),format_func=lambda x:scenarios[x]["title"],on_change=clear_incident)
    source=scenarios[source_name]
else:
    st.sidebar.warning("Use synthetic or fully anonymised data only.")
    tx=st.sidebar.file_uploader("Transaction CSV",type=["csv"],max_upload_size=10)
    log=st.sidebar.file_uploader("Application log",type=["log","txt","csv","json","jsonl"],max_upload_size=10)
    if tx and log:
        try:source={"title":"Uploaded incident","description":f"{tx.name} + {log.name}","transactions":parse_transactions(tx.getvalue()),"logs":parse_logs(log.getvalue(),log.name)}
        except ValueError as exc:st.error(str(exc))
    else:st.info("Upload both files. Sample files are included in sample_uploads/.")
if source:
    st.subheader(source["title"]);st.write(source["description"])
    if st.button("Run investigation",type="primary"):
        st.session_state.result=investigate(source);st.session_state.active_source=source;st.session_state.chat_history=[];st.session_state.token_total={"input":0,"output":0,"total":0}

if "result" in st.session_state:
    result=st.session_state.result;e=result["evidence"];c=result["conclusion"];src=st.session_state.active_source
    overview,evidence_tab,chat_tab,report_tab=st.tabs(["Overview","Technical evidence","Ask Claude","Report"])
    with overview:
        a,b,d,f=st.columns(4);a.metric("Transactions",e["total_transactions"]);b.metric("Failed",e["failed_transactions"]);d.metric("Matched correlations",e["matched_count"]);f.metric("Confidence",c["confidence"].title())
        frame=pd.DataFrame([{"response_code":k,"count":v} for k,v in e["response_codes"].items()])
        if not frame.empty:st.bar_chart(frame.set_index("response_code"))
        st.subheader("Rule conclusion");st.success(c["root_cause"]) if c["status"]=="determined" else st.warning("Rules cannot determine a root cause.");st.write("**Next step:**",c["next_step"])
    with evidence_tab:
        st.write("**Patterns:**",e["log_patterns"] or "None");st.write("**Affected components:**",e["affected_components"] or "None");st.write("**Matched IDs:**",e["matched_correlation_ids"] or "None")
        with st.expander("Transactions",expanded=True):st.dataframe(pd.DataFrame(src["transactions"]),use_container_width=True,hide_index=True)
        with st.expander("Logs",expanded=True):st.dataframe(pd.DataFrame(src["logs"]),use_container_width=True,hide_index=True)
    with chat_tab:
        st.subheader("Ask Claude about this incident")
        st.caption("Claude receives a compact evidence summary, not the complete raw files. Each answer shows its actual token usage.")
        cols=st.columns(3)
        suggestions=["What is the likely root cause?","What evidence supports the conclusion?","What should support investigate next?"]
        for col,text in zip(cols,suggestions):
            if col.button(text,use_container_width=True):st.session_state.pending_question=text
        if st.button("Clear chat"):st.session_state.chat_history=[];st.session_state.token_total={"input":0,"output":0,"total":0};st.rerun()
        for msg in st.session_state.get("chat_history",[]):
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
                if msg.get("usage"):u=msg["usage"];st.caption(f"Tokens for this answer: input {u['input_tokens']:,} | output {u['output_tokens']:,} | total {u['total_tokens']:,}")
        question=st.chat_input("Ask a question about this incident",max_chars=500)
        question=question or st.session_state.pop("pending_question",None)
        if question:
            key=api_key()
            if not key:st.error("ANTHROPIC_API_KEY is missing. Add it to the local .env file, not to GitHub.")
            else:
                from app.services.claude_chat import ClaudeIncidentChat
                prior=[{"role":m["role"],"content":m["content"]} for m in st.session_state.chat_history]
                st.session_state.chat_history.append({"role":"user","content":question})
                try:
                    with st.spinner("Claude is analysing the compact incident evidence..."):
                        answer=ClaudeIncidentChat(key,os.getenv("CLAUDE_MODEL","claude-haiku-4-5"),int(os.getenv("MAX_OUTPUT_TOKENS","600")),int(os.getenv("MAX_CHAT_TURNS","4"))).ask(question,e,c,prior)
                    st.session_state.chat_history.append({"role":"assistant","content":answer["answer"],"usage":answer["usage"],"model":answer["model"],"stop_reason":answer["stop_reason"]})
                    totals=st.session_state.token_total;totals["input"]+=answer["usage"]["input_tokens"];totals["output"]+=answer["usage"]["output_tokens"];totals["total"]+=answer["usage"]["total_tokens"]
                    st.rerun()
                except Exception as exc:st.session_state.chat_history.pop();st.error(f"Claude request failed: {exc}")
        totals=st.session_state.get("token_total",{"input":0,"output":0,"total":0})
        st.divider();st.write(f"**Session token total:** input {totals['input']:,} | output {totals['output']:,} | combined {totals['total']:,}")
    with report_tab:
        report={"incident":src["title"],"evidence":e,"conclusion":c,"chat_history":st.session_state.get("chat_history",[]),"session_tokens":st.session_state.get("token_total",{})}
        st.json(report,expanded=False);st.download_button("Download complete JSON report",json.dumps(report,indent=2),f"{source_name}_v3_report.json","application/json")
