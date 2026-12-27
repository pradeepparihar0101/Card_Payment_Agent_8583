# Payment Incident Assistant V4.1 (7 tabs)

Portfolio demo: Python-first card-payment incident investigation with **seven functional Streamlit tabs**, SQL persistence, synthetic transactions/logs, optional Claude RCA, and FastAPI. No real bank data. ISO 8583-style metadata only, not full wire messages.

## Quick start on Mac (Python 3.11 recommended)

1. Unzip into `~/Projects/payment-incident-assistant-v4-1` (avoid the original synced Documents location).
2. Open the **project folder** in VS Code.
3. Open Terminal and run:

```bash
cd ~/Projects/payment-incident-assistant-v4-1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python -m pytest -q
python -m streamlit run streamlit_app.py
```

4. Open http://localhost:8501.
5. In Data Management generate 1,000 synthetic transactions, then run Incident Detection.
6. Choose an incident in RCA and optionally Ask Claude.

## Anthropic key setup

Get a **Developer API key** from https://platform.claude.com/keys/api-keys. In `.env` set:

```dotenv
DATABASE_URL=sqlite:///./payment_v4.db
ANTHROPIC_API_KEY="YOUR_REAL_KEY"
CLAUDE_MODEL=claude-haiku-4-5
MAX_OUTPUT_TOKENS=500
```

Use a model ID available to your account. Keep `.env` private; `.gitignore` excludes it. The **Ask Claude** tab has a no-generation authentication check. Key presence alone does not prove validity. Restart Streamlit after editing `.env`.

## Tabs
1. Dashboard: metrics, response-code chart, issuer table.
2. Transactions: issuer/code filters, ID search, pagination.
3. Application Logs: correlation ID and level filters, pagination.
4. Incident Detection: configurable rate/count thresholds, incident history.
5. Root Cause Analysis: rule evidence and recommendations.
6. Ask Claude: authentication check and on-demand paid RCA.
7. Data Management: synthetic generator and CSV/log upload.

## Sample data
Six scenarios in `sample_data/`, each with 300 matching transaction and log rows. Upload a matching pair. Change generator seed to add unique transactions.

## Optional PostgreSQL
Create a local database `payment_incident_v4` and change `.env` to `DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/payment_incident_v4`. Tables are created on startup.

## Optional FastAPI
In a second activated terminal run `python -m uvicorn api:app --reload --port 8000`, then open http://127.0.0.1:8000/docs.

## Important limitations
- No scheduled ingestion, streaming, or rolling-window detector yet; manual detection uses all stored history.
- The UI loads summary aggregates and paginated rows. Tab content is evaluated on Streamlit reruns.
- One log per correlation ID is retained on import. Incident keys are issuer/category, and existing incidents are updated rather than auto-closed.
- Claude is an external paid API; requests contain compact synthetic evidence only. No live Anthropic authentication or PostgreSQL connectivity was tested here.
- The SQLite database file is local and ignored by Git. Do not commit API keys or real payment data.
