import json
from dataclasses import dataclass,asdict
from typing import Any
from anthropic import Anthropic

@dataclass
class TokenUsage:
    input_tokens:int
    output_tokens:int
    total_tokens:int
    cache_creation_input_tokens:int=0
    cache_read_input_tokens:int=0
    def to_dict(self):return asdict(self)

class ClaudeIncidentChat:
    def __init__(self,api_key:str,model:str,max_output_tokens:int=600,max_chat_turns:int=4):
        self.client=Anthropic(api_key=api_key);self.model=model;self.max_output_tokens=max_output_tokens;self.max_chat_turns=max_chat_turns
    def _system(self,evidence:dict[str,Any],conclusion:dict[str,Any])->str:
        compact={"transaction_summary":{k:evidence.get(k) for k in ["total_transactions","failed_transactions","response_codes","dominant_response_code","affected_destinations","affected_merchants"]},"log_summary":{k:evidence.get(k) for k in ["log_patterns","affected_components","matched_count","unmatched_transaction_ids"]},"rule_engine_conclusion":conclusion}
        return """You are an AI assistant for a synthetic payment incident investigation portfolio project. Answer only from the supplied evidence. Separate confirmed evidence from interpretation. Do not invent transactions, logs, components, response codes or causes. If evidence is insufficient, say exactly that. Do not recommend executing production actions; provide investigation steps requiring human review. Keep the answer concise and technical.\n\nINCIDENT EVIDENCE:\n"""+json.dumps(compact,indent=2)
    def ask(self,question:str,evidence:dict[str,Any],conclusion:dict[str,Any],history:list[dict[str,str]])->dict[str,Any]:
        recent=history[-(self.max_chat_turns*2):]
        messages=[{"role":x["role"],"content":x["content"]} for x in recent]+[{"role":"user","content":question}]
        response=self.client.messages.create(model=self.model,max_tokens=self.max_output_tokens,system=self._system(evidence,conclusion),messages=messages)
        text="\n".join(block.text for block in response.content if getattr(block,"type","")=="text")
        usage=response.usage
        inp=int(getattr(usage,"input_tokens",0));out=int(getattr(usage,"output_tokens",0))
        token_usage=TokenUsage(input_tokens=inp,output_tokens=out,total_tokens=inp+out,cache_creation_input_tokens=int(getattr(usage,"cache_creation_input_tokens",0) or 0),cache_read_input_tokens=int(getattr(usage,"cache_read_input_tokens",0) or 0))
        return {"answer":text,"model":response.model,"stop_reason":response.stop_reason,"usage":token_usage.to_dict()}
