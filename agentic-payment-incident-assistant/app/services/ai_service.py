import json
from typing import Any


class AIAnalysisService:
    def __init__(self, api_key: str, model: str) -> None:
        from anthropic import Anthropic
        self.client = Anthropic(api_key=api_key)
        self.model = model

    def analyse(self, evidence: dict[str, Any]) -> dict[str, Any]:
        compact = {
            "transaction_summary": {
                "total_transactions": evidence.get("total_transactions"),
                "failed_transactions": evidence.get("failed_transactions"),
                "response_codes": evidence.get("response_codes"),
                "affected_destinations": evidence.get("affected_destinations"),
                "affected_merchants": evidence.get("affected_merchants"),
            },
            "log_patterns": evidence.get("log_patterns", []),
            "components": evidence.get("components", []),
            "relevant_log_messages": [
                item.get("message") for item in evidence.get("relevant_logs", [])[:10]
            ],
        }
        message = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            system=(
                "You are a payment incident analysis assistant. Use only supplied synthetic evidence. "
                "Do not invent facts. If evidence is insufficient, state that clearly. Return a concise "
                "technical analysis with probable cause, evidence, missing evidence and next step."
            ),
            messages=[{"role": "user", "content": json.dumps(compact, indent=2)}],
        )
        text = "\n".join(block.text for block in message.content if getattr(block, "type", "") == "text")
        usage = getattr(message, "usage", None)
        return {
            "text": text,
            "model": self.model,
            "input_tokens": getattr(usage, "input_tokens", 0),
            "output_tokens": getattr(usage, "output_tokens", 0),
        }
