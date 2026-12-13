from app.analysers.log_analyser import analyse_logs


def test_timeout_pattern():
    logs = [{"component": "connector", "message": "Issuer connector timeout while waiting"}]
    result = analyse_logs(logs)
    assert "issuer_timeout" in result["log_patterns"]


def test_database_pattern():
    logs = [{"component": "service", "message": "Database connection pool exhausted"}]
    result = analyse_logs(logs)
    assert "database_error" in result["log_patterns"]
