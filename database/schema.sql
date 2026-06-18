PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS incidents;
DROP TABLE IF EXISTS compliance_mapping;
DROP TABLE IF EXISTS compliance_requirements;
DROP TABLE IF EXISTS mitigation_plans;
DROP TABLE IF EXISTS risk_controls;
DROP TABLE IF EXISTS controls;
DROP TABLE IF EXISTS risks;
DROP TABLE IF EXISTS risk_categories;
DROP TABLE IF EXISTS assets;
DROP TABLE IF EXISTS departments;

CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_name TEXT NOT NULL UNIQUE,
    department_owner TEXT NOT NULL,
    business_function TEXT NOT NULL
);

CREATE TABLE assets (
    asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_name TEXT NOT NULL,
    asset_type TEXT NOT NULL CHECK (asset_type IN ('Application', 'Database', 'Server', 'Network Device', 'Endpoint', 'Cloud Service', 'Business Process')),
    department_id INTEGER NOT NULL,
    criticality TEXT NOT NULL CHECK (criticality IN ('Low', 'Medium', 'High', 'Critical')),
    data_classification TEXT NOT NULL CHECK (data_classification IN ('Public', 'Internal', 'Confidential', 'Restricted')),
    status TEXT NOT NULL CHECK (status IN ('Active', 'Retired')),
    FOREIGN KEY (department_id) REFERENCES departments(department_id)
);

CREATE TABLE risk_categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT NOT NULL UNIQUE
);

CREATE TABLE risks (
    risk_id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_title TEXT NOT NULL,
    risk_description TEXT NOT NULL,
    asset_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    likelihood INTEGER NOT NULL CHECK (likelihood BETWEEN 1 AND 5),
    impact INTEGER NOT NULL CHECK (impact BETWEEN 1 AND 5),
    inherent_score INTEGER GENERATED ALWAYS AS (likelihood * impact) STORED,
    severity TEXT GENERATED ALWAYS AS (
        CASE
            WHEN likelihood * impact BETWEEN 1 AND 5 THEN 'Low'
            WHEN likelihood * impact BETWEEN 6 AND 10 THEN 'Medium'
            WHEN likelihood * impact BETWEEN 11 AND 15 THEN 'High'
            ELSE 'Critical'
        END
    ) STORED,
    status TEXT NOT NULL CHECK (status IN ('Open', 'In Progress', 'Mitigated', 'Accepted', 'Closed')),
    risk_owner TEXT NOT NULL,
    identified_date TEXT NOT NULL,
    target_resolution_date TEXT NOT NULL,
    FOREIGN KEY (asset_id) REFERENCES assets(asset_id),
    FOREIGN KEY (category_id) REFERENCES risk_categories(category_id)
);

CREATE TABLE controls (
    control_id INTEGER PRIMARY KEY AUTOINCREMENT,
    control_name TEXT NOT NULL,
    control_type TEXT NOT NULL CHECK (control_type IN ('Preventive', 'Detective', 'Corrective')),
    control_description TEXT NOT NULL,
    control_owner TEXT NOT NULL,
    effectiveness TEXT NOT NULL CHECK (effectiveness IN ('Low', 'Medium', 'High')),
    status TEXT NOT NULL CHECK (status IN ('Implemented', 'Planned', 'Needs Review'))
);

CREATE TABLE risk_controls (
    risk_control_id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_id INTEGER NOT NULL,
    control_id INTEGER NOT NULL,
    control_notes TEXT,
    FOREIGN KEY (risk_id) REFERENCES risks(risk_id) ON DELETE CASCADE,
    FOREIGN KEY (control_id) REFERENCES controls(control_id) ON DELETE CASCADE,
    UNIQUE (risk_id, control_id)
);

CREATE TABLE mitigation_plans (
    mitigation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_id INTEGER NOT NULL,
    action_plan TEXT NOT NULL,
    owner TEXT NOT NULL,
    due_date TEXT NOT NULL,
    progress_percent INTEGER NOT NULL CHECK (progress_percent BETWEEN 0 AND 100),
    status TEXT NOT NULL CHECK (status IN ('Not Started', 'In Progress', 'Completed', 'Delayed')),
    FOREIGN KEY (risk_id) REFERENCES risks(risk_id) ON DELETE CASCADE
);

CREATE TABLE compliance_requirements (
    requirement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    framework TEXT NOT NULL,
    requirement_code TEXT NOT NULL,
    requirement_title TEXT NOT NULL,
    requirement_description TEXT NOT NULL
);

CREATE TABLE compliance_mapping (
    mapping_id INTEGER PRIMARY KEY AUTOINCREMENT,
    control_id INTEGER NOT NULL,
    requirement_id INTEGER NOT NULL,
    compliance_status TEXT NOT NULL CHECK (compliance_status IN ('Compliant', 'Partial', 'Non-Compliant', 'Not Reviewed')),
    FOREIGN KEY (control_id) REFERENCES controls(control_id) ON DELETE CASCADE,
    FOREIGN KEY (requirement_id) REFERENCES compliance_requirements(requirement_id) ON DELETE CASCADE,
    UNIQUE (control_id, requirement_id)
);

CREATE TABLE incidents (
    incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
    risk_id INTEGER NOT NULL,
    incident_title TEXT NOT NULL,
    incident_date TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('Low', 'Medium', 'High', 'Critical')),
    status TEXT NOT NULL CHECK (status IN ('Open', 'Investigating', 'Resolved', 'Closed')),
    FOREIGN KEY (risk_id) REFERENCES risks(risk_id) ON DELETE CASCADE
);

CREATE INDEX idx_risks_asset ON risks(asset_id);
CREATE INDEX idx_risks_category ON risks(category_id);
CREATE INDEX idx_risks_status ON risks(status);
CREATE INDEX idx_risks_dates ON risks(identified_date, target_resolution_date);
CREATE INDEX idx_assets_department ON assets(department_id);
CREATE INDEX idx_mitigation_status ON mitigation_plans(status);
CREATE INDEX idx_compliance_framework ON compliance_requirements(framework);
