# System Design

## Architecture

The application uses a Flask web server, a local SQLite database, Jinja templates, static CSS, JavaScript, Chart.js, and openpyxl for Excel export.

## System Modules

- Database module: SQL schema, sample data, and analytical queries.
- Web module: Flask routes for pages, APIs, CRUD actions, and exports.
- Dashboard module: JavaScript fetches API data and renders charts and tables.
- Reporting module: CSV and Excel exports for management and audit reporting.

## Pages

- `/dashboard`: Executive KPIs, charts, heatmap, and tables.
- `/risks`: Risk register with filters and add/delete actions.
- `/assets`: Asset inventory with filters and add/delete actions.
- `/controls`: Controls library with filters and add/delete actions.
- `/mitigation`: Mitigation action tracker with progress bars.
- `/compliance`: Framework mapping and compliance status table.
- `/reports`: CSV and Excel export center.

## User Workflow

Users review dashboard trends, investigate high-priority risks, add or update governance records, track mitigation progress, review compliance gaps, and export reports for leadership or audit use.
