from typing import Any
from app.analysers.log_analyser import analyse_logs
from app.analysers.root_cause_engine import determine_root_cause
from app.analysers.transaction_analyser import analyse_transactions


def investigate(scenario: dict[str, Any]) -> dict[str, Any]:
    transaction_result = analyse_transactions(scenario.get("transactions", []))
    log_result = analyse_logs(scenario.get("logs", []))
    evidence = {**transaction_result, **log_result}
    conclusion = determine_root_cause(evidence)
    return {"evidence": evidence, "conclusion": conclusion}
