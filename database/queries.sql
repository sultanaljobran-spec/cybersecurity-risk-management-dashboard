-- Total risks by severity
SELECT severity, COUNT(*) AS total_risks
FROM risks
GROUP BY severity
ORDER BY CASE severity WHEN 'Critical' THEN 1 WHEN 'High' THEN 2 WHEN 'Medium' THEN 3 ELSE 4 END;

-- Open risks by department
SELECT d.department_name, COUNT(*) AS open_risks
FROM risks r
JOIN assets a ON r.asset_id = a.asset_id
JOIN departments d ON a.department_id = d.department_id
WHERE r.status IN ('Open', 'In Progress')
GROUP BY d.department_name
ORDER BY open_risks DESC;

-- Critical risks by asset
SELECT a.asset_name, r.risk_title, r.inherent_score, r.risk_owner
FROM risks r
JOIN assets a ON r.asset_id = a.asset_id
WHERE r.severity = 'Critical'
ORDER BY r.inherent_score DESC;

-- Average risk score by department
SELECT d.department_name, ROUND(AVG(r.inherent_score), 2) AS average_score
FROM risks r
JOIN assets a ON r.asset_id = a.asset_id
JOIN departments d ON a.department_id = d.department_id
GROUP BY d.department_name
ORDER BY average_score DESC;

-- Control effectiveness summary
SELECT effectiveness, COUNT(*) AS total_controls
FROM controls
GROUP BY effectiveness;

-- Mitigation progress summary
SELECT status, COUNT(*) AS total_actions, ROUND(AVG(progress_percent), 2) AS average_progress
FROM mitigation_plans
GROUP BY status;

-- Compliance status summary
SELECT cr.framework, cm.compliance_status, COUNT(*) AS total_mappings
FROM compliance_mapping cm
JOIN compliance_requirements cr ON cm.requirement_id = cr.requirement_id
GROUP BY cr.framework, cm.compliance_status
ORDER BY cr.framework, cm.compliance_status;

-- Top critical assets
SELECT a.asset_name, a.criticality, d.department_name, COUNT(r.risk_id) AS total_risks, MAX(r.inherent_score) AS highest_score
FROM assets a
JOIN departments d ON a.department_id = d.department_id
LEFT JOIN risks r ON a.asset_id = r.asset_id
WHERE a.criticality IN ('High', 'Critical')
GROUP BY a.asset_id
ORDER BY highest_score DESC, total_risks DESC;

-- Recent incidents
SELECT i.incident_date, i.incident_title, i.severity, i.status, r.risk_title
FROM incidents i
JOIN risks r ON i.risk_id = r.risk_id
ORDER BY i.incident_date DESC
LIMIT 10;

-- Risk heatmap query
SELECT likelihood, impact, COUNT(*) AS total_risks
FROM risks
GROUP BY likelihood, impact
ORDER BY likelihood, impact;

-- Asset exposure report
SELECT d.department_name, a.asset_name, a.asset_type, a.criticality, COUNT(r.risk_id) AS total_risks,
       COALESCE(SUM(r.inherent_score), 0) AS exposure_score
FROM assets a
JOIN departments d ON a.department_id = d.department_id
LEFT JOIN risks r ON a.asset_id = r.asset_id
GROUP BY a.asset_id
ORDER BY exposure_score DESC;

-- Compliance gap analysis
SELECT cr.framework, cr.requirement_code, cr.requirement_title, c.control_name, cm.compliance_status
FROM compliance_mapping cm
JOIN compliance_requirements cr ON cm.requirement_id = cr.requirement_id
JOIN controls c ON cm.control_id = c.control_id
WHERE cm.compliance_status IN ('Partial', 'Non-Compliant', 'Not Reviewed')
ORDER BY cr.framework, cm.compliance_status;
