import csv,io,json
REQ_TX={"transaction_id","correlation_id","response_code"}; REQ_LOG={"correlation_id","message"}
def norm(row):return {str(k).strip().lower():v for k,v in row.items()}
def transactions(data):
 try:text=data.decode("utf-8-sig")
 except UnicodeDecodeError as e:raise ValueError("Transaction CSV must be UTF-8 encoded.") from e
 reader=csv.DictReader(io.StringIO(text)); headers={str(x).strip().lower() for x in (reader.fieldnames or [])}; missing=REQ_TX-headers
 if missing:raise ValueError("Transaction CSV missing: "+", ".join(sorted(missing)))
 rows=[norm(x) for x in reader if any(str(v).strip() for v in x.values())]
 if not rows:raise ValueError("Transaction CSV has no data rows.")
 return rows
def logs(data,name):
 try:text=data.decode("utf-8-sig")
 except UnicodeDecodeError as e:raise ValueError("Log file must be UTF-8 encoded.") from e
 suffix=name.lower().rsplit('.',1)[-1]
 if suffix=='csv':
  reader=csv.DictReader(io.StringIO(text)); headers={str(x).strip().lower() for x in (reader.fieldnames or [])}; missing=REQ_LOG-headers
  if missing:raise ValueError("Log CSV missing: "+", ".join(sorted(missing)))
  rows=[norm(x) for x in reader]
 elif suffix in {'json','jsonl'}:
  payload=[json.loads(x) for x in text.splitlines() if x.strip()] if suffix=='jsonl' else json.loads(text); rows=payload if isinstance(payload,list) else payload.get('logs',[]); rows=[norm(x) for x in rows]
 else:
  rows=[]
  for i,line in enumerate(text.splitlines(),1):
   if not line.strip():continue
   parts=line.split('|',4)
   rows.append(dict(zip(['event_time','level','component','correlation_id','message'],map(str.strip,parts))) if len(parts)==5 else {'event_time':'','level':'UNKNOWN','component':'unknown','correlation_id':f'LINE-{i}','message':line.strip()})
 if not rows:raise ValueError("Log file has no usable records.")
 return rows
def correlate(tx,lg):
 a={str(x.get('correlation_id','')).strip() for x in tx};b={str(x.get('correlation_id','')).strip() for x in lg};m=sorted((a&b)-{''})
 return {'matched_correlation_ids':m,'matched_count':len(m),'unmatched_transaction_ids':sorted((a-b)-{''}),'unmatched_log_ids':sorted((b-a)-{''})}
