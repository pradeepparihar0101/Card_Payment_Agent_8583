# Agentic Payment Incident Investigation Assistant

A portfolio-ready, Python-first demonstration for investigating **synthetic** card-payment incidents. Python rules, regular expressions and transaction analysis do most of the work. Claude is optional and used only when deterministic evidence is uncertain.

## Features

- Three synthetic payment incident scenarios
- Response-code and destination analysis
- Log-pattern detection
- Explainable root-cause rules
- Optional single Claude API call for uncertain cases
- Streamlit interview demo
- JSON report download
- Pytest test suite
- No real PAN, customer, employer or scheme data

## Architecture

```text
Streamlit UI
    -> Python investigation service
       -> transaction analyser
       -> log analyser
       -> root-cause rule engine
    -> if uncertain only: optional Claude call
    -> evidence-backed report
```

## 1. Local setup

Python 3.11 or 3.12 is recommended.

### macOS/Linux

```bash
git clone <your-repository-url>
cd agentic-payment-incident-assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
streamlit run streamlit_app.py
```

### Windows PowerShell

```powershell
git clone <your-repository-url>
cd agentic-payment-incident-assistant
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
streamlit run streamlit_app.py
```

Open the local address displayed by Streamlit, normally `http://localhost:8501`.

## 2. Optional Claude configuration

The rule-only scenarios run without any API key.

To enable Claude for the ambiguous scenario:

1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
2. Replace `replace-me` with your Claude API key.
3. Keep `.streamlit/secrets.toml` out of Git. It is already in `.gitignore`.

```toml
ANTHROPIC_API_KEY = "your-api-key"
CLAUDE_MODEL = "claude-haiku-4-5"
```

Confirm the selected model identifier is enabled in your Claude Platform account before use.

## 3. Push to GitHub

```bash
git init
git add .
git commit -m "Initial payment incident assistant"
git branch -M main
git remote add origin <your-repository-url>
git push -u origin main
```

## 4. Deploy to Streamlit Community Cloud

1. Push the repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository.
3. Select branch `main` and entrypoint `streamlit_app.py`.
4. For rule-only mode, no secret is required.
5. For live Claude mode, add `ANTHROPIC_API_KEY` and `CLAUDE_MODEL` in Streamlit secrets.
6. Deploy and test all three scenarios.

## Interview demonstration

1. Run **Issuer timeout** and show that no AI call is required.
2. Explain the transaction summary, timeout log evidence and deterministic conclusion.
3. Run **Ambiguous decline increase** and show that the system asks for optional AI analysis.
4. Explain the cost control: one compact model call only after Python has filtered the evidence.

## Safety and portfolio use

- Use synthetic data only.
- Never upload employer logs, source code, database structures, runbooks or proprietary payment specifications.
- Never commit API keys.
- Do not allow arbitrary SQL or operational payment actions.

## Next improvements

- PostgreSQL repository layer
- ISO 8583 field validator using an original synthetic specification
- Authentication and rate limiting
- Cached replay mode
- Agent-run audit table
- Evaluation dataset and cost dashboard
