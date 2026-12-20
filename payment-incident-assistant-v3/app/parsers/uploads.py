import csv
import io
import json
from typing import Any

REQUIRED_TRANSACTIONS={"transaction_id","correlation_id","response_code"}
REQUIRED_LOGS={"correlation_id","message"}

def _normalise(row:dict[str,Any])->dict[str,Any]:
    return {str(k).strip().lower():v for k,v in row.items()}

def parse_transactions(data:bytes)->list[dict[str,Any]]:
    try:text=data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:raise ValueError("Transaction CSV must be UTF-8 encoded.") from exc
    reader=csv.DictReader(io.StringIO(text))
    headers={str(x).strip().lower() for x in (reader.fieldnames or [])}
    missing=REQUIRED_TRANSACTIONS-headers
    if missing:raise ValueError("Transaction CSV missing columns: "+", ".join(sorted(missing)))
    rows=[_normalise(row) for row in reader if any(str(v).strip() for v in row.values())]
    if not rows:raise ValueError("Transaction CSV contains no data rows.")
    return rows

def parse_logs(data:bytes,filename:str)->list[dict[str,Any]]:
    try:text=data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:raise ValueError("Log file must be UTF-8 encoded.") from exc
    suffix=filename.lower().rsplit(".",1)[-1] if "." in filename else "txt"
    if suffix=="csv":
        reader=csv.DictReader(io.StringIO(text));headers={str(x).strip().lower() for x in (reader.fieldnames or [])}
        missing=REQUIRED_LOGS-headers
        if missing:raise ValueError("Log CSV missing columns: "+", ".join(sorted(missing)))
        rows=[_normalise(row) for row in reader if any(str(v).strip() for v in row.values())]
    elif suffix in {"json","jsonl"}:
        try:
            payload=[json.loads(line) for line in text.splitlines() if line.strip()] if suffix=="jsonl" else json.loads(text)
            rows=payload if isinstance(payload,list) else payload.get("logs",[])
            rows=[_normalise(row) for row in rows]
        except (json.JSONDecodeError,TypeError,AttributeError) as exc:raise ValueError(f"Invalid log JSON: {exc}") from exc
    else:
        rows=[]
        for number,line in enumerate(text.splitlines(),1):
            if not line.strip():continue
            parts=line.split("|",4)
            if len(parts)==5:
                rows.append(dict(zip(["event_time","level","component","correlation_id","message"],map(str.strip,parts))))
            else:
                rows.append({"event_time":"","level":"UNKNOWN","component":"unknown","correlation_id":f"LINE-{number}","message":line.strip()})
    if not rows:raise ValueError("Log file contains no usable records.")
    return rows

def correlate(transactions:list[dict[str,Any]],logs:list[dict[str,Any]])->dict[str,Any]:
    tx={str(x.get("correlation_id","")).strip() for x in transactions};lg={str(x.get("correlation_id","")).strip() for x in logs}
    matched=sorted((tx&lg)-{""})
    return {"matched_correlation_ids":matched,"matched_count":len(matched),"unmatched_transaction_ids":sorted((tx-lg)-{""}),"unmatched_log_ids":sorted((lg-tx)-{""})}
