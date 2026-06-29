# Cybersecurity Risk Management Dashboard

Project Type: Information Systems Governance, Risk, and Compliance Portfolio Project

SQL | SQLite | Python | Flask | Chart.js | Cybersecurity Risk Management | IT Governance | Compliance | Excel Export

## Project Overview

The Cybersecurity Risk Management Dashboard is an Information Systems governance and risk tracking application. It focuses on structured risk register workflows, IT asset accountability, control tracking, compliance mapping, mitigation planning, incident visibility, and executive reporting.

The project uses a database-backed Flask application to show how governance data can be captured, organized, analyzed, and exported for management review. It is designed for a mid-sized organization that needs clear visibility into technology risk, ownership, remediation progress, and compliance status.

## Business Problem

IT governance, risk, and compliance teams often manage risk evidence across spreadsheets, emails, and disconnected registers. This creates inconsistent ownership, limited traceability, and weak reporting for management decisions.

This project centralizes risk scoring, asset ownership, mitigation tracking, compliance coverage, incident visibility, and report exports so leaders can review risk posture and prioritize remediation using a single application workflow.

## Relevance to Information Systems and IT Governance

This application demonstrates how Information Systems concepts can be applied to governance, risk, and compliance workflows. It tracks risks, assets, controls, mitigation plans, incidents, and compliance mappings in a structured system rather than relying on disconnected documents.

SQLite supports the project by storing governance data in normalized relational tables. This makes it possible to connect departments to assets, assets to risks, risks to controls, controls to compliance requirements, and risks to mitigation actions or incidents. These relationships reflect common IT governance needs such as ownership, accountability, traceability, and reporting.

The dashboard and export features support management reporting by turning operational records into KPIs, charts, heatmaps, tables, CSV files, and Excel workbooks. This makes the project relevant to business analysts, IT governance teams, GRC coordinators, compliance analysts, and Information Systems roles that connect technology, process, data, and decision-making.

## Features

- Normalized SQLite database for departments, assets, risks, controls, mitigation plans, compliance requirements, mappings, and incidents.
- Risk register workflow with ownership, status, target dates, likelihood, impact, and severity.
- Executive dashboard with KPIs, charts, heatmap, and governance tables.
- Searchable and filterable asset inventory, controls library, mitigation tracker, incident register, and compliance mapping views.
- Compliance mapping for ISO 27001, NIST CSF, and internal policy requirements.
- CSV and Excel exports using openpyxl for management and audit-style reporting.
- Application workflow design across dashboard review, register maintenance, mitigation follow-up, compliance review, and report generation.

## Dashboard

The `/dashboard` page supports executive reporting with total risks, critical risks, open risks, mitigated risks, compliance coverage, average risk score, risk distribution charts, a likelihood-impact heatmap, critical risks, open actions, top assets, recent incidents, and compliance gaps.

## Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Risk Register

![Risk Register](screenshots/risk-register.png)

### Assets

![Assets](screenshots/assets.png)

### Controls

![Controls](screenshots/controls.png)

### Mitigation

![Mitigation](screenshots/mitigation.png)

### Compliance

![Compliance](screenshots/compliance.png)

### Incidents

![Incidents](screenshots/incidents.png)

### Reports

![Reports](screenshots/reports.png)

## Technologies

- Python
- Flask
- SQLite and SQL
- HTML
- CSS
- JavaScript
- Chart.js
- openpyxl

## Database Entities

The database includes departments, assets, risk categories, risks, controls, risk-controls bridge records, mitigation plans, compliance requirements, compliance mappings, and incidents.

## ERD

See `docs/erd.md` for a text-based ERD and relationship explanations.

## Risk Methodology

Likelihood and impact are scored from 1 to 5. Inherent risk score is calculated as likelihood multiplied by impact. Severity is derived as Low for 1-5, Medium for 6-10, High for 11-15, and Critical for 16-25.

## How to Run

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts/create_database.py
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python scripts/create_database.py
```

## Running the Dashboard

Windows:

```bash
python app.py
```

macOS / Linux:

```bash
python3 app.py
```

Open `http://127.0.0.1:5003/dashboard`.

## Export Reports

From the Reports page, export CSV or Excel files for:

- Risk Register Report
- Critical Risks Report
- Mitigation Plan Report
- Compliance Status Report
- Asset Risk Exposure Report
- Control Effectiveness Report

You can also generate CSV files from the command line:

Windows:

```bash
python scripts/export_reports.py
```

macOS / Linux:

```bash
python3 scripts/export_reports.py
```

## Project Structure

```text
cybersecurity-risk-management-dashboard/
|-- app.py
|-- requirements.txt
|-- README.md
|-- database/
|   |-- schema.sql
|   |-- sample_data.sql
|   |-- queries.sql
|-- scripts/
|   |-- create_database.py
|   |-- run_queries.py
|   |-- export_reports.py
|-- templates/
|-- static/
|-- docs/
|-- output/
|-- screenshots/
```

## Future Improvements

- Add authentication and role-based access.
- Add audit logs for risk and control changes.
- Add risk acceptance workflow approvals.
- Add automated evidence attachment tracking.
- Add scheduled report generation.

## Author

Sultan Aljobran

GitHub:
[https://github.com/sultanaljobran-spec](https://github.com/sultanaljobran-spec)
