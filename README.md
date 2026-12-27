# Smart Code Helper (SQL Edition)

A modular, zero-dependency Python CLI and static analysis helper for inspecting, formatting, and templating SQL scripts—built for BCA coursework, database labs, and quick pre-commit reviews without needing a live database connection.

## Features
- **SQL Metrics (`analyzer/sql_metrics.py`)**: Counts lines, non-empty lines, statement types (`SELECT`, `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP`), and extracts referenced table names.
- **Smell Detection (`analyzer/sql_smells.py`)**: Flags `SELECT *`, `UPDATE`/`DELETE` statements missing a `WHERE` clause, destructive DDL (`DROP`/`TRUNCATE`), and leading-wildcard `LIKE '%...'` patterns.
- **Reusable Templates (`templates/sql_templates.py`)**: Ready-to-use SQL snippets (`rbac_users`, `expiry_audit`, `composite_index`, `safe_update`).
- **Formatter & Reports (`formatter/sql_formatter.py`)**: Normalizes SQL keyword casing while preserving quoted string literals and generates a clean Markdown review report.
- **Service & CLI (`app/service.py`)**: Single JSON-serializable entry point combining metrics, smells, formatted SQL, Markdown output, and optional templates.
- **CI & Container Ready**: Automated unit tests via GitHub Actions (`.github/workflows/ci.yml`) and a lightweight `Dockerfile`.

## Project Structure
```text
smart-code-helper/
├── .github/workflows/ci.yml
├── analyzer/
│   ├── sql_metrics.py
│   └── sql_smells.py
├── app/
│   └── service.py
├── examples/
│   └── sample_queries.sql
├── formatter/
│   └── sql_formatter.py
├── templates/
│   └── sql_templates.py
├── tests/
│   ├── test_service.py
│   ├── test_sql_formatter.py
│   ├── test_sql_metrics.py
│   ├── test_sql_smells.py
│   └── test_sql_templates.py
├── Dockerfile
└── README.md