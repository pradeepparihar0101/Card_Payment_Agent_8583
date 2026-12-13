from app.analysers.core import analyse_transactions,analyse_logs,root_cause
from app.parsers.uploads import correlate
def run(s):
 tx=s.get("transactions",[]);lg=s.get("logs",[]);e={**analyse_transactions(tx),**analyse_logs(lg),**correlate(tx,lg)};return {"evidence":e,"conclusion":root_cause(e)}
