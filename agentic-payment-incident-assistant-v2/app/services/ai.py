import json
class AI:
 def __init__(self,key,model):
  from anthropic import Anthropic
  self.c=Anthropic(api_key=key);self.model=model
 def analyse(self,e):
  compact={k:e.get(k) for k in ['total_transactions','failed_transactions','response_codes','affected_destinations','affected_merchants','log_patterns','components']}
  m=self.c.messages.create(model=self.model,max_tokens=500,system="Use only supplied synthetic evidence. Do not invent facts. Give probable cause, evidence, missing evidence and next step.",messages=[{"role":"user","content":json.dumps(compact)}])
  return {'text':'\n'.join(x.text for x in m.content if getattr(x,'type','')=='text'),'model':self.model,'input_tokens':m.usage.input_tokens,'output_tokens':m.usage.output_tokens}
