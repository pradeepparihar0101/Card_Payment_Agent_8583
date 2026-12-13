import json
from pathlib import Path
import pandas as pd
import streamlit as st

from app.services.investigation_service import investigate

ROOT = Path(__file__).parent

@st.cache_data
def load_scenarios() -> dict:
    return json.loads((ROOT / "app" / "data" / "scenarios.json").read_text())

def get_secret(name: str, default: str = "") -> str:
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return default

st.set_page_config(page_title="Payment Incident Assistant", page_icon="💳", layout="wide")
st.title("Agentic Payment Incident Investigation Assistant")
st.caption("Python-first investigation. AI is optional and called only for uncertain cases.")

scenarios = load_scenarios()
scenario_key = st.sidebar.selectbox(
    "Select a synthetic incident",
    list(scenarios),
    format_func=lambda key: scenarios[key]["title"],
)
scenario = scenarios[scenario_key]
st.sidebar.info("All data is synthetic. No real cardholder or employer information is used.")

st.subheader(scenario["title"])
st.write(scenario["description"])

if st.button("Run investigation", type="primary"):
    st.session_state["result"] = investigate(scenario)

result = st.session_state.get("result")
if result:
    evidence = result["evidence"]
    conclusion = result["conclusion"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Transactions", evidence["total_transactions"])
    c2.metric("Failed", evidence["failed_transactions"])
    c3.metric("Rule confidence", conclusion["confidence"].title())

    st.subheader("Transaction evidence")
    st.dataframe(pd.DataFrame(scenario["transactions"]), use_container_width=True, hide_index=True)
    st.json({
        "response_codes": evidence["response_codes"],
        "affected_destinations": evidence["affected_destinations"],
        "affected_merchants": evidence["affected_merchants"],
    })

    st.subheader("Log evidence")
    st.dataframe(pd.DataFrame(scenario["logs"]), use_container_width=True, hide_index=True)
    st.write("Matched patterns:", evidence["log_patterns"] or "None")

    st.subheader("Rule-engine conclusion")
    if conclusion["status"] == "determined":
        st.success(conclusion["root_cause"])
    else:
        st.warning("The deterministic rules cannot establish a root cause.")
    st.write("**Next diagnostic step:**", conclusion["next_step"])

    api_key = get_secret("ANTHROPIC_API_KEY")
    model = get_secret("CLAUDE_MODEL", "claude-haiku-4-5")
    ai_allowed = conclusion["status"] == "uncertain"
    st.subheader("Optional AI analysis")
    if not ai_allowed:
        st.info("AI call skipped because the rule engine already produced a high-confidence result.")
    elif not api_key:
        st.info("Add ANTHROPIC_API_KEY to Streamlit secrets to enable live AI analysis.")
    elif st.button("Analyse uncertain evidence with Claude"):
        try:
            from app.services.ai_service import AIAnalysisService
            with st.spinner("Calling Claude once with compact evidence..."):
                ai_result = AIAnalysisService(api_key, model).analyse(evidence)
            st.write(ai_result["text"])
            st.caption(
                f"Model: {ai_result['model']} | Input tokens: {ai_result['input_tokens']} | "
                f"Output tokens: {ai_result['output_tokens']}"
            )
        except Exception as exc:
            st.error(f"AI analysis failed: {exc}")

    report = {
        "incident": scenario["title"],
        "description": scenario["description"],
        "evidence": evidence,
        "conclusion": conclusion,
        "ai_used": False,
    }
    st.download_button(
        "Download rule-based report",
        data=json.dumps(report, indent=2),
        file_name=f"{scenario_key}_incident_report.json",
        mime="application/json",
    )
