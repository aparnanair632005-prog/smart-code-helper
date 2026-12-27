from dataclasses import dataclass
import re

_COMMENT_LINE_RE = re.compile(r"--[^\r\n]*")
_COMMENT_BLOCK_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_SELECT_STAR_RE = re.compile(r"\bSELECT\s+\*(?:\s|,|$)", re.IGNORECASE)
_DROP_TRUNCATE_RE = re.compile(r"\b(DROP|TRUNCATE)\b", re.IGNORECASE)
_LEADING_WILDCARD_LIKE_RE = re.compile(r"\bLIKE\s+['\"]%", re.IGNORECASE)


@dataclass(frozen=True)
class SqlSmell:
    rule: str
    severity: str  # "warning" | "high"
    statement_index: int
    message: str


def _strip_comments(sql_text: str) -> str:
    without_blocks = _COMMENT_BLOCK_RE.sub(" ", sql_text)
    return _COMMENT_LINE_RE.sub(" ", without_blocks)


def detect_sql_smells(sql_text: str) -> list[SqlSmell]:
    """Detect common static SQL smells and risky query patterns."""
    cleaned = _strip_comments(sql_text)
    statements = [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]
    smells: list[SqlSmell] = []

    for idx, stmt in enumerate(statements, start=1):
        if _SELECT_STAR_RE.search(stmt):
            smells.append(
                SqlSmell(
                    rule="SELECT_STAR",
                    severity="warning",
                    statement_index=idx,
                    message="Avoid SELECT *; specify explicit columns.",
                )
            )

        if re.search(r"\b(UPDATE|DELETE)\b", stmt, re.IGNORECASE) and not re.search(
            r"\bWHERE\b", stmt, re.IGNORECASE
        ):
            smells.append(
                SqlSmell(
                    rule="MISSING_WHERE",
                    severity="high",
                    statement_index=idx,
                    message="UPDATE/DELETE without a WHERE clause can affect all rows.",
                )
            )

        if _DROP_TRUNCATE_RE.search(stmt):
            smells.append(
                SqlSmell(
                    rule="DESTRUCTIVE_DDL",
                    severity="high",
                    statement_index=idx,
                    message="Destructive DDL statement (DROP/TRUNCATE) detected.",
                )
            )

        if _LEADING_WILDCARD_LIKE_RE.search(stmt):
            smells.append(
                SqlSmell(
                    rule="LEADING_WILDCARD_LIKE",
                    severity="warning",
                    statement_index=idx,
                    message="LIKE pattern starts with '%', which can prevent index usage.",
                )
            )

    return smells


if __name__ == "__main__":
    from pathlib import Path

    sample_path = Path(__file__).resolve().parents[1] / "examples" / "sample_queries.sql"
    findings = detect_sql_smells(sample_path.read_text(encoding="utf-8"))
    for item in findings:
        print(f"[{item.severity.upper()}] stmt #{item.statement_index} {item.rule}: {item.message}")