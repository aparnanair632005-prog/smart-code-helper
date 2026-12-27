import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from analyzer.sql_metrics import analyze_sql_metrics


def test_metrics_counts_and_tables() -> None:
    sql = """
    -- comment
    SELECT * FROM users;
    UPDATE users SET active = 1 WHERE id = 5;
    """
    metrics = analyze_sql_metrics(sql)
    assert metrics.statement_count == 2
    assert metrics.statement_counts["SELECT"] == 1
    assert metrics.statement_counts["UPDATE"] == 1
    assert "users" in metrics.tables_referenced


def test_ignores_comments_for_statements() -> None:
    sql = "-- DELETE FROM audit_log;\nSELECT id FROM audit_log;"
    metrics = analyze_sql_metrics(sql)
    assert metrics.statement_counts["DELETE"] == 0
    assert metrics.statement_counts["SELECT"] == 1


if __name__ == "__main__":
    test_metrics_counts_and_tables()
    test_ignores_comments_for_statements()
    print("All 2 SQL metrics tests passed!")