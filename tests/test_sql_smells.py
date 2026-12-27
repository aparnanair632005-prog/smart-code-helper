import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from analyzer.sql_smells import detect_sql_smells


def test_detects_select_star_and_missing_where() -> None:
    sql = """
    SELECT * FROM prescriptions;
    UPDATE prescriptions SET status = 'EXPIRED';
    """
    smells = detect_sql_smells(sql)
    rules = {s.rule for s in smells}
    assert "SELECT_STAR" in rules
    assert "MISSING_WHERE" in rules


def test_clean_query_has_no_smells() -> None:
    sql = "SELECT id, status FROM prescriptions WHERE status = 'ACTIVE' AND name LIKE 'Paracetamol%';"
    assert detect_sql_smells(sql) == []


def test_detects_destructive_ddl_and_leading_wildcard() -> None:
    sql = """
    SELECT name FROM medicines WHERE name LIKE '%mg';
    DROP TABLE temp_batches;
    """
    smells = detect_sql_smells(sql)
    rules = {s.rule for s in smells}
    assert "LEADING_WILDCARD_LIKE" in rules
    assert "DESTRUCTIVE_DDL" in rules


if __name__ == "__main__":
    test_detects_select_star_and_missing_where()
    test_clean_query_has_no_smells()
    test_detects_destructive_ddl_and_leading_wildcard()
    print("All 3 SQL smell tests passed!")