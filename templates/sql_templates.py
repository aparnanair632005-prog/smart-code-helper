from dataclasses import dataclass


@dataclass(frozen=True)
class SqlTemplate:
    name: str
    category: str
    description: str
    sql: str


SQL_TEMPLATES: dict[str, SqlTemplate] = {
    "rbac_users": SqlTemplate(
        name="rbac_users",
        category="schema",
        description="Users table with role-based access control and timestamps.",
        sql=(
            "CREATE TABLE users (\n"
            "    id INT PRIMARY KEY,\n"
            "    email VARCHAR(255) NOT NULL UNIQUE,\n"
            "    role VARCHAR(32) NOT NULL CHECK (role IN ('admin', 'staff', 'viewer')),\n"
            "    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n"
            ");"
        ),
    ),
    "expiry_audit": SqlTemplate(
        name="expiry_audit",
        category="query",
        description="Parameterized-style query to list items expiring within a window.",
        sql=(
            "SELECT id, item_name, expiry_date\n"
            "FROM inventory_batches\n"
            "WHERE expiry_date <= :cutoff_date\n"
            "ORDER BY expiry_date ASC;"
        ),
    ),
    "composite_index": SqlTemplate(
        name="composite_index",
        category="index",
        description="Index to speed up filtered lookups and status reports.",
        sql=(
            "CREATE INDEX idx_records_status_date\n"
            "ON records (status, created_at);"
        ),
    ),
    "safe_update": SqlTemplate(
        name="safe_update",
        category="dml",
        description="Targeted UPDATE skeleton with an explicit WHERE predicate.",
        sql=(
            "UPDATE target_table\n"
            "SET status = :new_status\n"
            "WHERE id = :record_id;"
        ),
    ),
}


def list_templates() -> list[dict[str, str]]:
    """Return metadata for all available SQL templates."""
    return [
        {
            "name": tpl.name,
            "category": tpl.category,
            "description": tpl.description,
        }
        for tpl in SQL_TEMPLATES.values()
    ]


def get_template(name: str) -> SqlTemplate:
    """Fetch a SQL template by name, raising KeyError if unknown."""
    key = name.strip().lower()
    if key not in SQL_TEMPLATES:
        available = ", ".join(sorted(SQL_TEMPLATES))
        raise KeyError(f"Unknown SQL template '{name}'. Available: {available}")
    return SQL_TEMPLATES[key]


if __name__ == "__main__":
    for meta in list_templates():
        print(f"- {meta['name']} ({meta['category']}): {meta['description']}")