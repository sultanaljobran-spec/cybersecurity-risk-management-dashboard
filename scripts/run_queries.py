import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "database" / "cybersecurity_risk.db"
QUERIES_PATH = BASE_DIR / "database" / "queries.sql"


def split_queries(sql_text):
    blocks = []
    current_title = "Query"
    current_sql = []
    for line in sql_text.splitlines():
        if line.startswith("-- "):
            if current_sql:
                blocks.append((current_title, "\n".join(current_sql).strip()))
                current_sql = []
            current_title = line[3:].strip()
        elif line.strip():
            current_sql.append(line)
    if current_sql:
        blocks.append((current_title, "\n".join(current_sql).strip()))
    return blocks


def main():
    if not DB_PATH.exists():
        raise SystemExit("Database not found. Run scripts/create_database.py first.")
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        for title, query in split_queries(QUERIES_PATH.read_text(encoding="utf-8")):
            print(f"\n=== {title} ===")
            for row in conn.execute(query):
                print(dict(row))


if __name__ == "__main__":
    main()
