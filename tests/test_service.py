import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.service import analyze_sql_file, analyze_sql_payload


def test_analyze_sql_payload_with_template_is_json_serializable() -> None:
    sql = "select * from users; delete from sessions;"
    payload = analyze_sql_payload(sql, title="Auth Check", template_name="safe_update")

    encoded = json.dumps(payload)
    decoded = json.loads(encoded)

    assert decoded["metrics"]["statement_count"] == 2
    assert len(decoded["smells"]) >= 2
    assert decoded["template"]["name"] == "safe_update"


def test_analyze_sample_file() -> None:
    sample = ROOT_DIR / "examples" / "sample_queries.sql"
    payload = analyze_sql_file(sample)
    assert payload["metrics"]["statement_count"] == 3
    assert "Review: sample_queries.sql" == payload["title"]


if __name__ == "__main__":
    test_analyze_sql_payload_with_template_is_json_serializable()
    test_analyze_sample_file()
    print("All 2 service tests passed!")