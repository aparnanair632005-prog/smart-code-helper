import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from analyzer.sql_metrics import analyze_sql_metrics
from analyzer.sql_smells import detect_sql_smells
from formatter.sql_formatter import build_markdown_report, format_sql
from templates.sql_templates import get_template, list_templates


def analyze_sql_payload(
    sql_text: str,
    title: str = "SQL Review Report",
    template_name: str | None = None,
) -> dict:
    """Return a JSON-serializable review payload for SQL text."""
    metrics = analyze_sql_metrics(sql_text)
    smells = detect_sql_smells(sql_text)
    formatted_sql = format_sql(sql_text)
    markdown_report = build_markdown_report(sql_text, title=title)

    template_payload = None
    if template_name:
        tpl = get_template(template_name)
        template_payload = asdict(tpl)

    return {
        "title": title,
        "metrics": asdict(metrics),
        "smells": [asdict(item) for item in smells],
        "formatted_sql": formatted_sql,
        "markdown_report": markdown_report,
        "template": template_payload,
        "available_templates": list_templates(),
    }


def analyze_sql_file(
    file_path: str | Path,
    template_name: str | None = None,
) -> dict:
    """Load a SQL file from disk and run the full Smart Code Helper review."""
    path = Path(file_path)
    sql_text = path.read_text(encoding="utf-8")
    return analyze_sql_payload(
        sql_text=sql_text,
        title=f"Review: {path.name}",
        template_name=template_name,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Code Helper (SQL Edition)")
    parser.add_argument(
        "file",
        nargs="?",
        default=str(ROOT_DIR / "examples" / "sample_queries.sql"),
        help="Path to a .sql file to inspect",
    )
    parser.add_argument("--template", help="Optional SQL template name to attach")
    parser.add_argument("--json", action="store_true", help="Print full JSON output")
    args = parser.parse_args()

    payload = analyze_sql_file(args.file, template_name=args.template)
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(payload["markdown_report"])
        if payload["template"]:
            print(f"--- Template: {payload['template']['name']} ---")
            print(payload["template"]["sql"])


if __name__ == "__main__":
    main()