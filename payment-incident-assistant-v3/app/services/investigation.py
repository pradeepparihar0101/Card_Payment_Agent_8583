from app.analysis.engine import analyse_transactions,analyse_logs,conclude
from app.parsers.uploads import correlate

def investigate(source):
 tx=source.get("transactions",[]);logs=source.get("logs",[])
 evidence={**analyse_transactions(tx),**analyse_logs(logs),**correlate(tx,logs)}
 return {"evidence":evidence,"conclusion":conclude(evidence)}
