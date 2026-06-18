import csv
import io
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, Response, abort, flash, jsonify, redirect, render_template, request, send_file, url_for
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "database" / "cybersecurity_risk.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "portfolio-dev-key"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def rows(query, params=()):
    with get_db() as conn:
        return conn.execute(query, params).fetchall()


def one(query, params=()):
    with get_db() as conn:
        return conn.execute(query, params).fetchone()


def execute(query, params=()):
    with get_db() as conn:
        conn.execute(query, params)
        conn.commit()


def severity_order():
    return "CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END"


def report_query(report_name):
    reports = {
        "risk-register": (
            "Risk Register Report",
            """
            SELECT r.risk_id, r.risk_title, a.asset_name, d.department_name, rc.category_name,
                   r.likelihood, r.impact, r.inherent_score, r.severity, r.status,
                   r.risk_owner, r.identified_date, r.target_resolution_date
            FROM risks r
            JOIN assets a ON r.asset_id = a.asset_id
            JOIN departments d ON a.department_id = d.department_id
            JOIN risk_categories rc ON r.category_id = rc.category_id
            ORDER BY r.inherent_score DESC
            """,
        ),
        "critical-risks": (
            "Critical Risks Report",
            """
            SELECT r.risk_id, r.risk_title, a.asset_name, d.department_name, r.inherent_score,
                   r.status, r.risk_owner, r.target_resolution_date
            FROM risks r
            JOIN assets a ON r.asset_id = a.asset_id
            JOIN departments d ON a.department_id = d.department_id
            WHERE r.severity = 'Critical'
            ORDER BY r.inherent_score DESC
            """,
        ),
        "mitigation-plan": (
            "Mitigation Plan Report",
            """
            SELECT m.mitigation_id, r.risk_title, r.severity, m.action_plan, m.owner,
                   m.due_date, m.progress_percent, m.status
            FROM mitigation_plans m
            JOIN risks r ON m.risk_id = r.risk_id
            ORDER BY m.due_date
            """,
        ),
        "compliance-status": (
            "Compliance Status Report",
            """
            SELECT cr.framework, cr.requirement_code, cr.requirement_title, c.control_name,
                   c.effectiveness, cm.compliance_status
            FROM compliance_mapping cm
            JOIN compliance_requirements cr ON cm.requirement_id = cr.requirement_id
            JOIN controls c ON cm.control_id = c.control_id
            ORDER BY cr.framework, cr.requirement_code
            """,
        ),
        "asset-risk-exposure": (
            "Asset Risk Exposure Report",
            """
            SELECT d.department_name, a.asset_name, a.asset_type, a.criticality,
                   a.data_classification, COUNT(r.risk_id) AS total_risks,
                   COALESCE(SUM(r.inherent_score), 0) AS exposure_score
            FROM assets a
            JOIN departments d ON a.department_id = d.department_id
            LEFT JOIN risks r ON a.asset_id = r.asset_id
            GROUP BY a.asset_id
            ORDER BY exposure_score DESC
            """,
        ),
        "control-effectiveness": (
            "Control Effectiveness Report",
            """
            SELECT c.control_name, c.control_type, c.effectiveness, c.status,
                   COUNT(rc.risk_id) AS linked_risks
            FROM controls c
            LEFT JOIN risk_controls rc ON c.control_id = rc.control_id
            GROUP BY c.control_id
            ORDER BY linked_risks DESC, c.effectiveness
            """,
        ),
    }
    if report_name not in reports:
        abort(404)
    return reports[report_name]


def dataset(report_name):
    title, query = report_query(report_name)
    data = rows(query)
    headers = data[0].keys() if data else []
    return title, headers, data


def export_csv(report_name):
    title, headers, data = dataset(report_name)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(headers)
    for row in data:
        writer.writerow([row[h] for h in headers])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={report_name}.csv"},
    )


def export_xlsx(report_name):
    title, headers, data = dataset(report_name)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = title[:31]
    header_fill = PatternFill("solid", fgColor="1F4E79")
    for col, header in enumerate(headers, start=1):
        cell = sheet.cell(row=1, column=col, value=header.replace("_", " ").title())
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = header_fill
    for row_idx, row in enumerate(data, start=2):
        for col_idx, header in enumerate(headers, start=1):
            sheet.cell(row=row_idx, column=col_idx, value=row[header])
    for col_idx, header in enumerate(headers, start=1):
        max_len = max([len(str(header))] + [len(str(row[header])) for row in data])
        sheet.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 3, 45)
    stream = io.BytesIO()
    workbook.save(stream)
    stream.seek(0)
    return send_file(
        stream,
        as_attachment=True,
        download_name=f"{report_name}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.context_processor
def inject_reference_data():
    if not DATABASE.exists():
        return {}
    return {
        "departments": rows("SELECT * FROM departments ORDER BY department_name"),
        "assets_ref": rows("SELECT asset_id, asset_name FROM assets WHERE status='Active' ORDER BY asset_name"),
        "categories": rows("SELECT * FROM risk_categories ORDER BY category_name"),
        "risks_ref": rows("SELECT risk_id, risk_title FROM risks ORDER BY risk_title"),
        "last_refresh": datetime.now().strftime("%b %d, %Y %I:%M %p"),
    }


@app.route("/")
def index():
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", active_page="dashboard")


@app.route("/risks", methods=["GET", "POST"])
def risks():
    if request.method == "POST":
        form = request.form
        execute(
            """
            INSERT INTO risks (risk_title, risk_description, asset_id, category_id, likelihood, impact,
                               status, risk_owner, identified_date, target_resolution_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                form["risk_title"], form["risk_description"], form["asset_id"], form["category_id"],
                form["likelihood"], form["impact"], form["status"], form["risk_owner"],
                form["identified_date"], form["target_resolution_date"],
            ),
        )
        flash("Risk added successfully.", "success")
        return redirect(url_for("risks"))
    query = request.args.get("q", "").strip()
    filters = {
        "severity": request.args.get("severity", ""),
        "status": request.args.get("status", ""),
        "department_id": request.args.get("department_id", ""),
        "category_id": request.args.get("category_id", ""),
    }
    sql = f"""
        SELECT r.*, a.asset_name, d.department_name, rc.category_name
        FROM risks r
        JOIN assets a ON r.asset_id = a.asset_id
        JOIN departments d ON a.department_id = d.department_id
        JOIN risk_categories rc ON r.category_id = rc.category_id
        WHERE 1=1
    """
    params = []
    if query:
        sql += " AND (r.risk_title LIKE ? OR r.risk_description LIKE ? OR r.risk_owner LIKE ?)"
        params.extend([f"%{query}%"] * 3)
    for key, value in filters.items():
        if value:
            column = "d.department_id" if key == "department_id" else f"r.{key}"
            if key == "category_id":
                column = "rc.category_id"
            sql += f" AND {column} = ?"
            params.append(value)
    sql += f" ORDER BY {severity_order()}, r.inherent_score DESC"
    return render_template("risks.html", risks=rows(sql, params), active_page="risks", filters=filters, query=query)


@app.post("/risks/<int:risk_id>/delete")
def delete_risk(risk_id):
    execute("DELETE FROM risks WHERE risk_id = ?", (risk_id,))
    flash("Risk deleted.", "success")
    return redirect(url_for("risks"))


@app.post("/risks/<int:risk_id>/edit")
def edit_risk(risk_id):
    form = request.form
    execute(
        """
        UPDATE risks
        SET risk_title=?, risk_description=?, asset_id=?, category_id=?, likelihood=?, impact=?,
            status=?, risk_owner=?, identified_date=?, target_resolution_date=?
        WHERE risk_id=?
        """,
        (
            form["risk_title"], form["risk_description"], form["asset_id"], form["category_id"],
            form["likelihood"], form["impact"], form["status"], form["risk_owner"],
            form["identified_date"], form["target_resolution_date"], risk_id,
        ),
    )
    flash("Risk updated.", "success")
    return redirect(url_for("risks"))


@app.route("/assets", methods=["GET", "POST"])
def assets():
    if request.method == "POST":
        form = request.form
        execute(
            """
            INSERT INTO assets (asset_name, asset_type, department_id, criticality, data_classification, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (form["asset_name"], form["asset_type"], form["department_id"], form["criticality"], form["data_classification"], form["status"]),
        )
        flash("Asset added successfully.", "success")
        return redirect(url_for("assets"))
    query = request.args.get("q", "").strip()
    asset_type = request.args.get("asset_type", "")
    criticality = request.args.get("criticality", "")
    department_id = request.args.get("department_id", "")
    sql = """
        SELECT a.*, d.department_name, COUNT(r.risk_id) AS linked_risks
        FROM assets a
        JOIN departments d ON a.department_id = d.department_id
        LEFT JOIN risks r ON a.asset_id = r.asset_id
        WHERE 1=1
    """
    params = []
    if query:
        sql += " AND (a.asset_name LIKE ? OR a.asset_type LIKE ?)"
        params.extend([f"%{query}%"] * 2)
    if asset_type:
        sql += " AND a.asset_type = ?"
        params.append(asset_type)
    if criticality:
        sql += " AND a.criticality = ?"
        params.append(criticality)
    if department_id:
        sql += " AND a.department_id = ?"
        params.append(department_id)
    sql += " GROUP BY a.asset_id ORDER BY a.criticality DESC, linked_risks DESC"
    return render_template("assets.html", assets=rows(sql, params), active_page="assets")


@app.post("/assets/<int:asset_id>/delete")
def delete_asset(asset_id):
    execute("DELETE FROM assets WHERE asset_id = ?", (asset_id,))
    flash("Asset deleted.", "success")
    return redirect(url_for("assets"))


@app.post("/assets/<int:asset_id>/edit")
def edit_asset(asset_id):
    form = request.form
    execute(
        """
        UPDATE assets
        SET asset_name=?, asset_type=?, department_id=?, criticality=?, data_classification=?, status=?
        WHERE asset_id=?
        """,
        (form["asset_name"], form["asset_type"], form["department_id"], form["criticality"], form["data_classification"], form["status"], asset_id),
    )
    flash("Asset updated.", "success")
    return redirect(url_for("assets"))


@app.route("/controls", methods=["GET", "POST"])
def controls():
    if request.method == "POST":
        form = request.form
        execute(
            """
            INSERT INTO controls (control_name, control_type, control_description, control_owner, effectiveness, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (form["control_name"], form["control_type"], form["control_description"], form["control_owner"], form["effectiveness"], form["status"]),
        )
        flash("Control added successfully.", "success")
        return redirect(url_for("controls"))
    sql = """
        SELECT c.*, COUNT(rc.risk_id) AS linked_risks
        FROM controls c LEFT JOIN risk_controls rc ON c.control_id = rc.control_id
        WHERE (? = '' OR c.control_type = ?)
          AND (? = '' OR c.effectiveness = ?)
          AND (? = '' OR c.status = ?)
        GROUP BY c.control_id
        ORDER BY c.control_type, c.control_name
    """
    params = (
        request.args.get("control_type", ""), request.args.get("control_type", ""),
        request.args.get("effectiveness", ""), request.args.get("effectiveness", ""),
        request.args.get("status", ""), request.args.get("status", ""),
    )
    return render_template("controls.html", controls=rows(sql, params), active_page="controls")


@app.post("/controls/<int:control_id>/delete")
def delete_control(control_id):
    execute("DELETE FROM controls WHERE control_id = ?", (control_id,))
    flash("Control deleted.", "success")
    return redirect(url_for("controls"))


@app.post("/controls/<int:control_id>/edit")
def edit_control(control_id):
    form = request.form
    execute(
        """
        UPDATE controls
        SET control_name=?, control_type=?, control_description=?, control_owner=?, effectiveness=?, status=?
        WHERE control_id=?
        """,
        (form["control_name"], form["control_type"], form["control_description"], form["control_owner"], form["effectiveness"], form["status"], control_id),
    )
    flash("Control updated.", "success")
    return redirect(url_for("controls"))


@app.route("/mitigation", methods=["GET", "POST"])
def mitigation():
    if request.method == "POST":
        form = request.form
        execute(
            """
            INSERT INTO mitigation_plans (risk_id, action_plan, owner, due_date, progress_percent, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (form["risk_id"], form["action_plan"], form["owner"], form["due_date"], form["progress_percent"], form["status"]),
        )
        flash("Mitigation action added successfully.", "success")
        return redirect(url_for("mitigation"))
    status = request.args.get("status", "")
    owner = request.args.get("owner", "")
    due_before = request.args.get("due_before", "")
    sql = """
        SELECT m.*, r.risk_title, r.severity
        FROM mitigation_plans m JOIN risks r ON m.risk_id = r.risk_id
        WHERE (? = '' OR m.status = ?)
          AND (? = '' OR m.owner LIKE ?)
          AND (? = '' OR m.due_date <= ?)
        ORDER BY m.due_date
    """
    params = (status, status, owner, f"%{owner}%", due_before, due_before)
    return render_template("mitigation.html", mitigations=rows(sql, params), active_page="mitigation")


@app.route("/compliance")
def compliance():
    mappings = rows(
        """
        SELECT cm.*, cr.framework, cr.requirement_code, cr.requirement_title,
               c.control_name, c.effectiveness
        FROM compliance_mapping cm
        JOIN compliance_requirements cr ON cm.requirement_id = cr.requirement_id
        JOIN controls c ON cm.control_id = c.control_id
        ORDER BY cr.framework, cr.requirement_code
        """
    )
    score = one(
        "SELECT ROUND(100.0 * SUM(CASE WHEN compliance_status='Compliant' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct FROM compliance_mapping"
    )["pct"]
    gaps = one("SELECT COUNT(*) AS count FROM compliance_mapping WHERE compliance_status IN ('Partial','Non-Compliant','Not Reviewed')")["count"]
    return render_template("compliance.html", mappings=mappings, compliance_score=score or 0, compliance_gaps=gaps, active_page="compliance")


@app.route("/incidents")
def incidents():
    query = request.args.get("q", "").strip()
    severity = request.args.get("severity", "")
    status = request.args.get("status", "")
    sql = """
        SELECT i.*, r.risk_title, r.risk_owner AS incident_owner
        FROM incidents i
        JOIN risks r ON i.risk_id = r.risk_id
        WHERE 1=1
    """
    params = []
    if query:
        sql += " AND (i.incident_title LIKE ? OR r.risk_title LIKE ? OR r.risk_owner LIKE ?)"
        params.extend([f"%{query}%"] * 3)
    if severity:
        sql += " AND i.severity = ?"
        params.append(severity)
    if status:
        sql += " AND i.status = ?"
        params.append(status)
    sql += " ORDER BY i.incident_date DESC"
    summary = {
        "total": one("SELECT COUNT(*) AS count FROM incidents")["count"],
        "open": one("SELECT COUNT(*) AS count FROM incidents WHERE status IN ('Open','Investigating')")["count"],
        "high": one("SELECT COUNT(*) AS count FROM incidents WHERE severity IN ('High','Critical')")["count"],
        "resolved": one("SELECT COUNT(*) AS count FROM incidents WHERE status IN ('Resolved','Closed')")["count"],
    }
    return render_template(
        "incidents.html",
        incidents=rows(sql, params),
        summary=summary,
        query=query,
        active_page="incidents",
    )


@app.route("/reports")
def reports():
    descriptions = {
        "risk-register": "Complete enterprise risk register with ownership, scoring, severity, and target dates.",
        "critical-risks": "Executive list of critical risks requiring focused governance attention.",
        "mitigation-plan": "Open and planned remediation actions with owners, due dates, and progress.",
        "compliance-status": "Control-to-framework mapping across ISO 27001, NIST CSF, and internal policy.",
        "asset-risk-exposure": "Risk exposure by business and technology asset for prioritization.",
        "control-effectiveness": "Control library effectiveness and linked-risk coverage summary.",
    }
    report_cards = [
        {"slug": slug, "title": title, "description": descriptions[slug], "count": len(dataset(slug)[2]), "date": datetime.now().strftime("%b %d, %Y")}
        for slug, title in [
            ("risk-register", "Risk Register Report"),
            ("critical-risks", "Critical Risks Report"),
            ("mitigation-plan", "Mitigation Plan Report"),
            ("compliance-status", "Compliance Status Report"),
            ("asset-risk-exposure", "Asset Risk Exposure Report"),
            ("control-effectiveness", "Control Effectiveness Report"),
        ]
    ]
    return render_template("reports.html", report_cards=report_cards, active_page="reports")


@app.get("/api/kpis")
def api_kpis():
    total = one("SELECT COUNT(*) AS count FROM risks")["count"]
    critical = one("SELECT COUNT(*) AS count FROM risks WHERE severity='Critical'")["count"]
    high = one("SELECT COUNT(*) AS count FROM risks WHERE severity='High'")["count"]
    open_risks = one("SELECT COUNT(*) AS count FROM risks WHERE status='Open'")["count"]
    mitigated = one("SELECT COUNT(*) AS count FROM risks WHERE status='Mitigated'")["count"]
    avg_score = one("SELECT ROUND(AVG(inherent_score), 1) AS avg_score FROM risks")["avg_score"]
    compliance = one(
        "SELECT ROUND(100.0 * SUM(CASE WHEN compliance_status='Compliant' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct FROM compliance_mapping"
    )["pct"]
    critical_assets = one("SELECT COUNT(*) AS count FROM assets WHERE criticality='Critical'")["count"]
    open_mitigations = one("SELECT COUNT(*) AS count FROM mitigation_plans WHERE status != 'Completed'")["count"]
    compliance_gaps = one("SELECT COUNT(*) AS count FROM compliance_mapping WHERE compliance_status IN ('Partial','Non-Compliant','Not Reviewed')")["count"]
    return jsonify({
        "totalRisks": total, "criticalRisks": critical, "highRisks": high,
        "openRisks": open_risks, "mitigatedRisks": mitigated,
        "complianceCoverage": compliance or 0, "averageRiskScore": avg_score or 0,
        "criticalAssets": critical_assets, "openMitigations": open_mitigations,
        "complianceGaps": compliance_gaps,
    })


@app.get("/api/risk-severity")
def api_risk_severity():
    return jsonify([dict(r) for r in rows("SELECT severity AS label, COUNT(*) AS value FROM risks GROUP BY severity")])


@app.get("/api/risks-by-department")
def api_risks_by_department():
    return jsonify([dict(r) for r in rows("""
        SELECT d.department_name AS label, COUNT(*) AS value
        FROM risks r JOIN assets a ON r.asset_id=a.asset_id JOIN departments d ON a.department_id=d.department_id
        GROUP BY d.department_name ORDER BY value DESC
    """)])


@app.get("/api/risks-by-category")
def api_risks_by_category():
    return jsonify([dict(r) for r in rows("""
        SELECT rc.category_name AS label, COUNT(*) AS value
        FROM risks r JOIN risk_categories rc ON r.category_id=rc.category_id
        GROUP BY rc.category_name ORDER BY value DESC
    """)])


@app.get("/api/risk-status")
def api_risk_status():
    return jsonify([dict(r) for r in rows("SELECT status AS label, COUNT(*) AS value FROM risks GROUP BY status")])


@app.get("/api/risk-heatmap")
def api_risk_heatmap():
    return jsonify([dict(r) for r in rows("SELECT likelihood, impact, COUNT(*) AS value FROM risks GROUP BY likelihood, impact")])


@app.get("/api/control-effectiveness")
def api_control_effectiveness():
    return jsonify([dict(r) for r in rows("SELECT effectiveness AS label, COUNT(*) AS value FROM controls GROUP BY effectiveness")])


@app.get("/api/mitigation-progress")
def api_mitigation_progress():
    return jsonify([dict(r) for r in rows("SELECT status AS label, ROUND(AVG(progress_percent), 1) AS value FROM mitigation_plans GROUP BY status")])


@app.get("/api/compliance-status")
def api_compliance_status():
    return jsonify([dict(r) for r in rows("""
        SELECT cr.framework, cm.compliance_status AS status, COUNT(*) AS value
        FROM compliance_mapping cm JOIN compliance_requirements cr ON cm.requirement_id=cr.requirement_id
        GROUP BY cr.framework, cm.compliance_status
    """)])


@app.get("/api/critical-risks")
def api_critical_risks():
    return jsonify([dict(r) for r in rows(report_query("critical-risks")[1])])


@app.get("/api/open-mitigations")
def api_open_mitigations():
    return jsonify([dict(r) for r in rows("""
        SELECT m.action_plan, m.owner, m.due_date, m.progress_percent, m.status, r.risk_title, r.severity
        FROM mitigation_plans m JOIN risks r ON m.risk_id=r.risk_id
        WHERE m.status != 'Completed'
        ORDER BY m.due_date
    """)])


@app.get("/api/top-critical-assets")
def api_top_critical_assets():
    return jsonify([dict(r) for r in rows("""
        SELECT a.asset_name, a.criticality, d.department_name, COUNT(r.risk_id) AS total_risks,
               COALESCE(SUM(r.inherent_score), 0) AS exposure_score
        FROM assets a JOIN departments d ON a.department_id=d.department_id
        LEFT JOIN risks r ON a.asset_id=r.asset_id
        WHERE a.criticality IN ('High','Critical')
        GROUP BY a.asset_id
        ORDER BY exposure_score DESC
        LIMIT 8
    """)])


@app.get("/api/recent-incidents")
def api_recent_incidents():
    return jsonify([dict(r) for r in rows("""
        SELECT i.incident_date, i.incident_title, i.severity, i.status, r.risk_title
        FROM incidents i JOIN risks r ON i.risk_id = r.risk_id
        ORDER BY i.incident_date DESC LIMIT 8
    """)])


@app.get("/api/compliance-gaps")
def api_compliance_gaps():
    return jsonify([dict(r) for r in rows("""
        SELECT cr.framework, cr.requirement_code, cr.requirement_title, c.control_name, cm.compliance_status
        FROM compliance_mapping cm
        JOIN compliance_requirements cr ON cm.requirement_id = cr.requirement_id
        JOIN controls c ON cm.control_id = c.control_id
        WHERE cm.compliance_status IN ('Partial','Non-Compliant','Not Reviewed')
        ORDER BY cr.framework, cm.compliance_status
    """)])


@app.get("/export/<report_name>/csv")
def export_report_csv(report_name):
    return export_csv(report_name)


@app.get("/export/<report_name>/xlsx")
def export_report_xlsx(report_name):
    return export_xlsx(report_name)


if __name__ == "__main__":
    app.run(debug=True, port=5003)
