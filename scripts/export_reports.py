import csv
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "database" / "cybersecurity_risk.db"
OUTPUT_DIR = BASE_DIR / "output"

REPORTS = {
    "risk_register_report.csv": """
        SELECT r.risk_id, r.risk_title, a.asset_name, d.department_name, rc.category_name,
               r.likelihood, r.impact, r.inherent_score, r.severity, r.status,
               r.risk_owner, r.identified_date, r.target_resolution_date
        FROM risks r
        JOIN assets a ON r.asset_id = a.asset_id
        JOIN departments d ON a.department_id = d.department_id
        JOIN risk_categories rc ON r.category_id = rc.category_id
        ORDER BY r.inherent_score DESC
    """,
    "critical_risks_report.csv": """
        SELECT r.risk_id, r.risk_title, a.asset_name, d.department_name, r.inherent_score,
               r.status, r.risk_owner, r.target_resolution_date
        FROM risks r
        JOIN assets a ON r.asset_id = a.asset_id
        JOIN departments d ON a.department_id = d.department_id
        WHERE r.severity = 'Critical'
        ORDER BY r.inherent_score DESC
    """,
    "mitigation_plan_report.csv": """
        SELECT m.mitigation_id, r.risk_title, r.severity, m.action_plan, m.owner,
               m.due_date, m.progress_percent, m.status
        FROM mitigation_plans m
        JOIN risks r ON m.risk_id = r.risk_id
        ORDER BY m.due_date
    """,
    "compliance_status_report.csv": """
        SELECT cr.framework, cr.requirement_code, cr.requirement_title, c.control_name,
               c.effectiveness, cm.compliance_status
        FROM compliance_mapping cm
        JOIN compliance_requirements cr ON cm.requirement_id = cr.requirement_id
        JOIN controls c ON cm.control_id = c.control_id
        ORDER BY cr.framework, cr.requirement_code
    """,
    "asset_risk_exposure_report.csv": """
        SELECT d.department_name, a.asset_name, a.asset_type, a.criticality,
               a.data_classification, COUNT(r.risk_id) AS total_risks,
               COALESCE(SUM(r.inherent_score), 0) AS exposure_score
        FROM assets a
        JOIN departments d ON a.department_id = d.department_id
        LEFT JOIN risks r ON a.asset_id = r.asset_id
        GROUP BY a.asset_id
        ORDER BY exposure_score DESC
    """,
    "control_effectiveness_report.csv": """
        SELECT c.control_name, c.control_type, c.effectiveness, c.status,
               COUNT(rc.risk_id) AS linked_risks
        FROM controls c
        LEFT JOIN risk_controls rc ON c.control_id = rc.control_id
        GROUP BY c.control_id
        ORDER BY linked_risks DESC, c.effectiveness
    """,
}


def write_report(conn, filename, query):
    rows = conn.execute(query).fetchall()
    if not rows:
        return
    path = OUTPUT_DIR / filename
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(rows[0].keys())
        for row in rows:
            writer.writerow([row[key] for key in row.keys()])
    print(f"Exported {path}")


def main():
    if not DB_PATH.exists():
        raise SystemExit("Database not found. Run scripts/create_database.py first.")
    OUTPUT_DIR.mkdir(exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        for filename, query in REPORTS.items():
            write_report(conn, filename, query)


if __name__ == "__main__":
    main()
