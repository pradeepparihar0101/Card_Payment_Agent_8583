# Payment Incident Investigation Assistant v2
Python-first Streamlit portfolio app with CSV and log uploads, correlation, rules, optional one-call Claude analysis and JSON report.

## Local test
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
streamlit run streamlit_app.py
```
Use files inside `sample_uploads/` for the first upload test.

## Input formats
Transaction CSV required columns: `transaction_id,correlation_id,response_code`.
Recommended: `mti,amount,channel,merchant_id,destination,status,event_time`.
Plain log: `event_time|level|component|correlation_id|message`. Structured log CSV, JSON and JSONL are also accepted.

## Optional Claude
Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, add the API key, and confirm the model ID enabled in your account. Never commit secrets.

## GitHub
```bash
git init
git add .
git commit -m "Payment incident assistant v2"
git branch -M main
git remote add origin <your-repository-url>
git push -u origin main
```
Deploy `streamlit_app.py` on Streamlit Community Cloud. Use synthetic data only.
