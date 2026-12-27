import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from formatter.sql_formatter import build_markdown_report, format_sql


def test_format_sql_normalizes_keywords_and_preserves_literals() -> None:
    sql = "select id, name from users where status = 'active'   \n\n\n"
    formatted = format_sql(sql)
    assert "SELECT id, name FROM users WHERE status = 'active'" in formatted
    assert "\n\n\n" not in formatted


def test_markdown_report_includes_metrics_and_smells() -> None:
    sql = "SELECT * FROM prescriptions;\nUPDATE prescriptions SET status = 'EXPIRED';"
    report = build_markdown_report(sql, title="Lab 4 Check")
    assert "# Lab 4 Check" in report
    assert "SELECT_STAR" in report
    assert "MISSING_WHERE" in report


if __name__ == "__main__":
    test_format_sql_normalizes_keywords_and_preserves_literals()
    test_markdown_report_includes_metrics_and_smells()
    print("All 2 SQL formatter tests passed!")