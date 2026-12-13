import re
from collections import Counter

def analyse_transactions(rows):
 codes=Counter(str(x.get("response_code","UNKNOWN")) for x in rows); failed=[x for x in rows if str(x.get("response_code"))!="00"]
 return {"total_transactions":len(rows),"failed_transactions":len(failed),"response_codes":dict(codes),"dominant_response_code":codes.most_common(1)[0][0] if codes else None,"affected_destinations":sorted({str(x.get("destination")) for x in failed if x.get("destination")}),"affected_merchants":sorted({str(x.get("merchant_id")) for x in failed if x.get("merchant_id")})}
PATTERNS={"issuer_timeout":re.compile(r"issuer.*(?:timeout|timed out)|(?:timeout|timed out).*issuer",re.I),"database_error":re.compile(r"database.*(?:error|pool exhausted)|connection pool exhausted",re.I),"invalid_message":re.compile(r"(?:invalid|missing).*(?:field|bitmap|mti)",re.I)}
def analyse_logs(rows):
 matched=[]; relevant=[]
 for x in rows:
  names=[n for n,p in PATTERNS.items() if p.search(str(x.get("message","")))]
  if names: matched+=names; relevant.append(x)
 return {"log_patterns":sorted(set(matched)),"relevant_logs":relevant[:20],"components":sorted({str(x.get("component")) for x in relevant if x.get("component")})}
def root_cause(e):
 p=set(e["log_patterns"]); d=e["affected_destinations"]
 if e["dominant_response_code"]=="91" and "issuer_timeout" in p and len(d)==1:return {"status":"determined","root_cause":"Issuer destination unavailable or timing out.","confidence":"high","next_step":"Check connector health, network reachability, timeout and reversal handling."}
 if "database_error" in p:return {"status":"determined","root_cause":"Database connection pool exhausted or unavailable.","confidence":"high","next_step":"Inspect pool utilisation, database sessions and connection failures."}
 if "invalid_message" in p:return {"status":"determined","root_cause":"Payment message failed validation.","confidence":"high","next_step":"Validate MTI, bitmap and required data elements."}
 return {"status":"uncertain","root_cause":None,"confidence":"low","next_step":"Collect more evidence or use optional AI analysis."}
