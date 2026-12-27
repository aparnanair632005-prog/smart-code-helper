from dataclasses import dataclass
import re

STATEMENT_KEYWORDS = ("SELECT", "INSERT", "UPDATE", "DELETE", "CREATE", "ALTER", "DROP")

_COMMENT_LINE_RE = re.compile(r"--[^\r\n]*")
_COMMENT_BLOCK_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_TABLE_REF_RE = re.compile(
    r"\b(?:FROM|JOIN|INTO|UPDATE|TABLE)\s+([`\"\[]?[a-zA-Z_][\w.]*[`\"\]\]]?)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class SqlMetrics:
    total_lines: int
    non_empty_lines: int
    statement_count: int
    statement_counts: dict[str, int]
    tables_referenced: tuple[str, ...]


def _strip_comments(sql_text: str) -> str:
    without_blocks = _COMMENT_BLOCK_RE.sub(" ", sql_text)
    return _COMMENT_LINE_RE.sub(" ", without_blocks)


def _normalize_identifier(raw: str) -> str:
    cleaned = raw.strip().strip("`\"[]")
    return cleaned.lower()


def analyze_sql_metrics(sql_text: str) -> SqlMetrics:
    """Compute statement counts, line totals, and referenced tables for SQL text."""
    lines = sql_text.splitlines()
    non_empty = sum(1 for line in lines if line.strip())

    cleaned = _strip_comments(sql_text)
    counts = {kw: 0 for kw in STATEMENT_KEYWORDS}

    # Split on semicolons to count statements; handle single-statement scripts without ';'
    raw_statements = [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]
    for stmt in raw_statements:
        match = re.search(r"\b(SELECT|INSERT|UPDATE|DELETE|CREATE|ALTER|DROP)\b", stmt, re.IGNORECASE)
        if match:
            kw = match.group(1).upper()
            counts[kw] = counts.get(kw, 0) + 1

    tables: list[str] = []
    seen: set[str] = set()
    for match in _TABLE_REF_RE.finditer(cleaned):
        raw_name = match.group(1)
        if not raw_name:
            continue
        ident = _normalize_identifier(raw_name)
        if ident and ident not in seen:
            seen.add(ident)
            tables.append(ident)

    return SqlMetrics(
        total_lines=len(lines),
        non_empty_lines=non_empty,
        statement_count=sum(counts.values()),
        statement_counts=counts,
        tables_referenced=tuple(tables),
    )


if __name__ == "__main__":
    from pathlib import Path

    sample_path = Path(__file__).resolve().parents[1] / "examples" / "sample_queries.sql"
    metrics = analyze_sql_metrics(sample_path.read_text(encoding="utf-8"))
    print("Statements:", metrics.statement_count, metrics.statement_counts)
    print("Tables:", metrics.tables_referenced)