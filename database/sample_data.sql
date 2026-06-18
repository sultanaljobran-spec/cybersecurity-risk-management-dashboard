PRAGMA foreign_keys = ON;

INSERT INTO departments (department_name, department_owner, business_function) VALUES
('Information Technology', 'Noura Alhassan', 'Infrastructure and enterprise platforms'),
('Finance', 'Fahad Alotaibi', 'Financial reporting and payments'),
('Human Resources', 'Maha Alrashid', 'Employee lifecycle management'),
('Operations', 'Saad Alqahtani', 'Service delivery and continuity'),
('Customer Experience', 'Lina Almutairi', 'Customer support and digital channels'),
('Legal and Compliance', 'Omar Alsubaie', 'Governance, risk, and regulatory oversight');

INSERT INTO assets (asset_name, asset_type, department_id, criticality, data_classification, status) VALUES
('Identity and Access Platform', 'Application', 1, 'Critical', 'Restricted', 'Active'),
('Core Finance Database', 'Database', 2, 'Critical', 'Restricted', 'Active'),
('HR Employee Records System', 'Application', 3, 'High', 'Confidential', 'Active'),
('Customer Support Portal', 'Cloud Service', 5, 'High', 'Confidential', 'Active'),
('Enterprise Backup Service', 'Cloud Service', 1, 'Critical', 'Confidential', 'Active'),
('Corporate Network Firewall', 'Network Device', 1, 'Critical', 'Internal', 'Active'),
('Vendor Onboarding Process', 'Business Process', 6, 'High', 'Confidential', 'Active'),
('Operations Scheduling Server', 'Server', 4, 'High', 'Internal', 'Active'),
('Board Reporting Workspace', 'Cloud Service', 6, 'Medium', 'Confidential', 'Active'),
('Finance Analyst Laptops', 'Endpoint', 2, 'Medium', 'Confidential', 'Active'),
('Legacy Intranet Server', 'Server', 1, 'Medium', 'Internal', 'Retired');

INSERT INTO risk_categories (category_name) VALUES
('Access Control'),
('Data Protection'),
('Network Security'),
('Cloud Security'),
('Business Continuity'),
('Third-Party Risk'),
('Compliance');

INSERT INTO risks (risk_title, risk_description, asset_id, category_id, likelihood, impact, status, risk_owner, identified_date, target_resolution_date) VALUES
('Privileged access review gaps', 'Quarterly privileged access reviews are inconsistent for administrative roles.', 1, 1, 4, 5, 'Open', 'Noura Alhassan', '2026-01-12', '2026-07-30'),
('Unencrypted finance data extracts', 'Manual exports from the finance database may be stored outside approved encrypted locations.', 2, 2, 3, 5, 'In Progress', 'Fahad Alotaibi', '2026-02-03', '2026-08-15'),
('Incomplete HR retention controls', 'Employee records retention rules are not consistently applied across regional folders.', 3, 7, 3, 4, 'Open', 'Maha Alrashid', '2026-02-20', '2026-09-01'),
('Customer portal configuration drift', 'Cloud configuration baselines are not fully monitored for the customer support portal.', 4, 4, 4, 4, 'Open', 'Lina Almutairi', '2026-03-08', '2026-08-20'),
('Backup restoration testing delay', 'Business continuity restoration tests have not been completed for all critical applications.', 5, 5, 3, 5, 'In Progress', 'Saad Alqahtani', '2026-01-28', '2026-07-15'),
('Firewall rule recertification overdue', 'Network firewall rules require formal owner recertification and cleanup.', 6, 3, 3, 4, 'Open', 'Noura Alhassan', '2026-03-14', '2026-08-30'),
('Vendor security evidence incomplete', 'Critical third-party vendors have partial security evidence for annual due diligence.', 7, 6, 4, 4, 'In Progress', 'Omar Alsubaie', '2026-04-02', '2026-09-10'),
('Operations server patching backlog', 'Several maintenance windows were deferred for operations scheduling servers.', 8, 3, 3, 4, 'Mitigated', 'Saad Alqahtani', '2026-01-18', '2026-06-01'),
('Sensitive board files overshared', 'Board reporting documents may be shared with broad internal groups.', 9, 1, 2, 5, 'Accepted', 'Omar Alsubaie', '2026-04-18', '2026-10-01'),
('Endpoint encryption exceptions', 'A small number of finance laptops have temporary disk encryption exceptions.', 10, 2, 2, 4, 'Open', 'Fahad Alotaibi', '2026-05-02', '2026-07-25'),
('Legacy asset inventory mismatch', 'Retired intranet server metadata is inconsistent between inventory and change records.', 11, 7, 2, 2, 'Closed', 'Noura Alhassan', '2026-01-05', '2026-04-15'),
('Incident response contact list stale', 'Business continuity response contacts have not been validated this quarter.', 5, 5, 3, 3, 'Open', 'Saad Alqahtani', '2026-05-16', '2026-08-05');

INSERT INTO controls (control_name, control_type, control_description, control_owner, effectiveness, status) VALUES
('Quarterly Access Recertification', 'Preventive', 'Formal review and certification of privileged and sensitive application access.', 'Identity Governance Lead', 'Medium', 'Needs Review'),
('Data Loss Prevention Monitoring', 'Detective', 'Monitors sensitive data movement across email, endpoints, and cloud storage.', 'Security Operations Lead', 'High', 'Implemented'),
('Configuration Baseline Monitoring', 'Detective', 'Continuously validates cloud and network configurations against approved baselines.', 'Cloud Security Lead', 'Medium', 'Implemented'),
('Backup Restore Testing', 'Corrective', 'Scheduled restoration exercises for critical systems and data repositories.', 'BCP Manager', 'Medium', 'Planned'),
('Vendor Security Review', 'Preventive', 'Annual assessment and evidence collection for critical suppliers.', 'Third-Party Risk Manager', 'Medium', 'Needs Review'),
('Patch Governance Board', 'Corrective', 'Prioritizes and tracks remediation of infrastructure patching backlog.', 'Infrastructure Manager', 'High', 'Implemented'),
('Encryption Standard', 'Preventive', 'Defines encryption requirements for endpoints, databases, and data exports.', 'Security Architecture Lead', 'High', 'Implemented'),
('Firewall Rule Review', 'Detective', 'Owner review and cleanup of network firewall rules.', 'Network Security Lead', 'Medium', 'Needs Review');

INSERT INTO risk_controls (risk_id, control_id, control_notes) VALUES
(1, 1, 'Expand review scope to emergency administrator groups.'),
(2, 2, 'Tune alerts for spreadsheet exports containing finance data.'),
(2, 7, 'Validate encrypted storage locations for approved extracts.'),
(3, 1, 'Confirm role-based HR access during retention cleanup.'),
(4, 3, 'Add portal configuration checks to weekly governance report.'),
(5, 4, 'Prioritize full restore test for core finance and identity systems.'),
(6, 8, 'Assign business owners to stale firewall rules.'),
(7, 5, 'Escalate missing evidence for tier-one suppliers.'),
(8, 6, 'Patching backlog moved under governance board tracking.'),
(9, 1, 'Restrict workspace sharing to named board report group.'),
(10, 7, 'Remove temporary encryption exceptions.'),
(12, 4, 'Validate response roster in next continuity exercise.');

INSERT INTO mitigation_plans (risk_id, action_plan, owner, due_date, progress_percent, status) VALUES
(1, 'Implement automated privileged access review workflow and owner attestations.', 'Identity Governance Lead', '2026-07-30', 35, 'In Progress'),
(2, 'Move finance exports into approved encrypted workspace and disable local storage paths.', 'Finance Systems Manager', '2026-08-15', 45, 'In Progress'),
(3, 'Map retention rules to HR repositories and archive expired records.', 'HR Systems Manager', '2026-09-01', 15, 'In Progress'),
(4, 'Deploy baseline monitoring policy and exception review for customer portal cloud resources.', 'Cloud Security Lead', '2026-08-20', 20, 'In Progress'),
(5, 'Complete restore tests for identity, finance, and backup service dependencies.', 'BCP Manager', '2026-07-15', 70, 'In Progress'),
(6, 'Complete firewall rule owner campaign and remove unnecessary rules.', 'Network Security Lead', '2026-08-30', 10, 'Not Started'),
(7, 'Collect missing evidence and update vendor risk ratings.', 'Third-Party Risk Manager', '2026-09-10', 40, 'In Progress'),
(10, 'Remediate endpoint encryption exceptions and document approvals.', 'Endpoint Services Lead', '2026-07-25', 60, 'In Progress'),
(12, 'Validate incident response and continuity contact lists with department owners.', 'BCP Manager', '2026-08-05', 0, 'Not Started');

INSERT INTO compliance_requirements (framework, requirement_code, requirement_title, requirement_description) VALUES
('ISO 27001', 'A.5.15', 'Access control', 'Rules to control logical and physical access to information assets.'),
('ISO 27001', 'A.8.24', 'Use of cryptography', 'Cryptographic controls to protect confidentiality, authenticity, and integrity.'),
('ISO 27001', 'A.5.30', 'ICT readiness for business continuity', 'Readiness controls supporting continuity objectives.'),
('NIST CSF', 'PR.AA-01', 'Identity management', 'Identities and credentials are managed for authorized users and services.'),
('NIST CSF', 'PR.DS-01', 'Data-at-rest protection', 'Data-at-rest is protected in line with business risk.'),
('NIST CSF', 'DE.CM-09', 'Configuration monitoring', 'Systems and assets are monitored to detect configuration changes.'),
('Internal Policy', 'SEC-TPRM-01', 'Third-party risk review', 'Critical vendors must complete annual risk review and evidence submission.'),
('Internal Policy', 'BCP-RESTORE-02', 'Restore testing', 'Critical systems must complete planned recovery testing.');

INSERT INTO compliance_mapping (control_id, requirement_id, compliance_status) VALUES
(1, 1, 'Partial'),
(1, 4, 'Partial'),
(2, 5, 'Compliant'),
(3, 6, 'Partial'),
(4, 3, 'Partial'),
(4, 8, 'Partial'),
(5, 7, 'Non-Compliant'),
(6, 6, 'Compliant'),
(7, 2, 'Compliant'),
(7, 5, 'Compliant'),
(8, 6, 'Partial');

INSERT INTO incidents (risk_id, incident_title, incident_date, severity, status) VALUES
(2, 'Finance export stored in unmanaged team folder', '2026-05-26', 'High', 'Resolved'),
(4, 'Customer portal baseline exception detected', '2026-06-03', 'Medium', 'Investigating'),
(6, 'Firewall rule owner not assigned during review', '2026-05-17', 'Medium', 'Closed'),
(10, 'Endpoint encryption exception renewal overdue', '2026-06-10', 'Low', 'Open'),
(1, 'Privileged account review reminder missed', '2026-06-12', 'High', 'Investigating');
