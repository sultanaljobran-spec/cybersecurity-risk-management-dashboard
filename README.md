# Cybersecurity Risk Management Dashboard

Project Type: Information Systems Cybersecurity Portfolio Project

SQL | SQLite | Python | Flask | Chart.js | Cybersecurity Risk Management | IT Governance | Compliance | Excel Export

## Project Overview

The Cybersecurity Risk Management Dashboard is a defensive governance application for tracking technology assets, cybersecurity risks, mitigating controls, compliance mappings, mitigation work, incidents, and executive reporting metrics. It is designed for a mid-sized organization that needs management-level visibility into risk exposure and control posture.

## Business Problem

Security and compliance teams often manage risk evidence across spreadsheets, emails, and disconnected registers. This project centralizes risk scoring, ownership, mitigation tracking, compliance coverage, and reporting so leadership can prioritize remediation and governance decisions.

## Features

- Normalized SQLite database for departments, assets, risks, controls, mitigation plans, compliance requirements, mappings, and incidents.
- Automated inherent risk score and severity calculation.
- Executive dashboard with KPIs, charts, risk heatmap, and governance tables.
- Searchable and filterable risk register, asset inventory, controls library, and mitigation tracker.
- Incident register with severity, status, linked risk, owner, and response visibility.
- Compliance mapping for ISO 27001, NIST CSF, and internal policy requirements.
- CSV and Excel exports using openpyxl.

## Dashboard

The `/dashboard` page includes total risks, critical risks, open risks, mitigated risks, compliance coverage, average risk score, risk distribution charts, a likelihood-impact heatmap, critical risks, open actions, top assets, recent incidents, and compliance gaps.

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

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python scripts/create_database.py
```

## Running the Dashboard

```bash
python app.py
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

```bash
python scripts/export_reports.py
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
