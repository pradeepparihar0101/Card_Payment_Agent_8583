# Payment Incident Investigation Assistant V3

Python-first payment incident analysis with file uploads, deterministic rules, grounded Claude Q&A and per-answer token usage.

## Project structure

```text
payment-incident-assistant-v3/
├── app/
│   ├── analysis/engine.py
│   ├── parsers/uploads.py
│   ├── services/investigation.py
│   ├── services/claude_chat.py
│   └── data/scenarios.json
├── sample_uploads/
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── streamlit_app.py
```

## Local setup

> `.venv` is the Python virtual environment. Store the API key in `.env`, not inside `.venv`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```dotenv
ANTHROPIC_API_KEY=your-real-key
CLAUDE_MODEL=your-enabled-model-id
MAX_OUTPUT_TOKENS=600
MAX_CHAT_TURNS=4
```

Run:

```bash
pytest -q
streamlit run streamlit_app.py
```

## Test uploads

Use `sample_uploads/transactions.csv` and `sample_uploads/application.log`.

## Token reporting

Every Claude answer displays actual API-reported input, output and combined token counts. The chat tab also displays cumulative session totals. Longer chat history increases later input-token usage, so the app sends only the configured number of recent turns.

## GitHub

`.env` and `.venv/` are excluded by `.gitignore`. Commit only `.env.example`.

```bash
git init
git add .
git commit -m "Add V3 grounded Claude incident chat"
git branch -M main
git remote add origin <your-repository-url>
git push -u origin main
```

## Streamlit deployment

For online deployment, add `ANTHROPIC_API_KEY`, `CLAUDE_MODEL`, `MAX_OUTPUT_TOKENS`, and `MAX_CHAT_TURNS` in Streamlit Community Cloud secrets or environment settings. Never commit the real key.

## Safety

Use only synthetic or fully anonymised data. Do not upload production payment data, PANs, employer logs, internal runbooks or proprietary specifications.
