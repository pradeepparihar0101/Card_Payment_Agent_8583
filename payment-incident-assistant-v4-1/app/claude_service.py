import os
from pathlib import Path
from dotenv import load_dotenv
ENV=Path(__file__).resolve().parents[1]/'.env'
def config():
 load_dotenv(ENV,override=True)
 return os.getenv('ANTHROPIC_API_KEY','').strip(),os.getenv('CLAUDE_MODEL','').strip(),int(os.getenv('MAX_OUTPUT_TOKENS','500'))
def check_authentication():
 key,_,_=config()
 if not key:raise ValueError('ANTHROPIC_API_KEY is missing from .env')
 import anthropic
 client=anthropic.Anthropic(api_key=key)
 client.models.list(limit=1)
 return True
def explain(incident,question):
 key,model,tokens=config()
 if not key:raise ValueError('ANTHROPIC_API_KEY is missing from .env')
 if not model:raise ValueError('CLAUDE_MODEL is missing from .env')
 import anthropic
 client=anthropic.Anthropic(api_key=key)
 prompt=f'Analyse only the synthetic evidence. Separate observed facts from hypotheses. Do not invent counts. Incident: {incident.incident_key}; category: {incident.category}; evidence: {incident.evidence}. User question: {question}. Provide concise RCA and investigation steps.'
 m=client.messages.create(model=model,max_tokens=tokens,messages=[{'role':'user','content':prompt}])
 return '\n'.join(x.text for x in m.content if x.type=='text'),m.usage.input_tokens,m.usage.output_tokens
