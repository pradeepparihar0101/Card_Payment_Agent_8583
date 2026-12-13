import json
from pathlib import Path
from app.services.investigation_service import investigate


def scenarios():
    path = Path(__file__).parents[1] / "app" / "data" / "scenarios.json"
    return json.loads(path.read_text())


def test_issuer_timeout_is_determined():
    result = investigate(scenarios()["issuer_timeout"])
    assert result["conclusion"]["status"] == "determined"
    assert result["conclusion"]["confidence"] == "high"


def test_ambiguous_case_remains_uncertain():
    result = investigate(scenarios()["ambiguous"])
    assert result["conclusion"]["status"] == "uncertain"
