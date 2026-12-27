from pathlib import Path
import re
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from analyzer.sql_metrics import analyze_sql_metrics
from analyzer.sql_smells import detect_sql_smells

_SQL_KEYWORDS = (
    "SELECT",
    "FROM",
    "WHERE",
    "INNER JOIN",
    "LEFT JOIN",
    "RIGHT JOIN",
    "FULL JOIN",
    "JOIN",
    "ON",
    "GROUP BY",
    "ORDER BY",
    "HAVING",
    "LIMIT",
    "INSERT INTO",
    "VALUES",
    "UPDATE",
    "SET",
    "DELETE FROM",
    "CREATE TABLE",
    "CREATE INDEX",
    "DROP TABLE",
    "TRUNCATE",
    "AND",
    "OR",
    "AS",
)

_KEYWORD_RE = re.compile(
    r"\b(" + "|".join(sorted(_SQL_KEYWORDS, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)


def format_sql(sql_text: str) -> str:
    """Normalize SQL keyword casing and trim redundant whitespace while preserving strings."""
    lines = [line.rstrip() for line in sql_text.splitlines()]
    normalized_lines: list[str] = []

    for line in lines:
        # Preserve single- and double-quoted literals by only casing outside quotes
        parts = re.split(r"('[^']*'|\"[^\"]*\")", line)
        for i in range(0, len(parts), 2):
            parts[i] = _KEYWORD_RE.sub(lambda m: m.group(1).upper(), parts[i])
        normalized_lines.append("".join(parts))

    cleaned = "\n".join(normalized_lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return f"{cleaned}\n" if cleaned else ""


def build_markdown_report(sql_text: str, title: str = "SQL Review Report") -> str:
    """Build a Markdown summary containing SQL metrics and detected smells."""
    metrics = analyze_sql_metrics(sql_text)
    smells = detect_sql_smells(sql_text)

    tables_display = ", ".join(metrics.tables_referenced) if metrics.tables_referenced else "None"
    counts_display = ", ".join(
        f"{k}: {v}" for k, v in metrics.statement_counts.items() if v > 0
    ) or "None"

    lines = [
        f"# {title}",
        "",
        "## Metrics",
        f"- **Total lines:** {metrics.total_lines} (non-empty: {metrics.non_empty_lines})",
        f"- **Statements:** {metrics.statement_count} ({counts_display})",
        f"- **Tables referenced:** {tables_display}",
        "",
        "## Smells & Findings",
    ]

    if not smells:
        lines.append("- No SQL smells detected.")
    else:
        for item in smells:
            lines.append(
                f"- **[{item.severity.upper()}]** Statement #{item.statement_index} "
                f"(`{item.rule}`): {item.message}"
            )

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sample_path = ROOT_DIR / "examples" / "sample_queries.sql"
    sample_sql = sample_path.read_text(encoding="utf-8")
    print(build_markdown_report(sample_sql, title="Sample Queries Review"))