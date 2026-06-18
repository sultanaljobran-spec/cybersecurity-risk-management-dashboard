# Entity Relationship Diagram

```text
departments 1--many assets
assets 1--many risks
risk_categories 1--many risks
risks many--many controls through risk_controls
risks 1--many mitigation_plans
risks 1--many incidents
controls many--many compliance_requirements through compliance_mapping
```

## Relationships

Departments own assets through `assets.department_id`. Assets carry business criticality and data classification, and each risk belongs to one asset and one risk category.

## risk_controls Bridge Table

The `risk_controls` table supports many-to-many relationships between risks and controls. A single control can mitigate several risks, and a single risk can have several related controls.

## compliance_mapping Table

The `compliance_mapping` table connects controls to ISO 27001, NIST CSF, and internal policy requirements. Each mapping stores the compliance status for governance reporting.
