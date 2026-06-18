# Data Dictionary

## departments

- `department_id`: Primary key.
- `department_name`: Business or technology department name.
- `department_owner`: Accountable leader.
- `business_function`: Department purpose.

## assets

- `asset_id`: Primary key.
- `asset_name`: Name of system, platform, device, or process.
- `asset_type`: Application, Database, Server, Network Device, Endpoint, Cloud Service, or Business Process.
- `department_id`: Owning department.
- `criticality`: Low, Medium, High, or Critical.
- `data_classification`: Public, Internal, Confidential, or Restricted.
- `status`: Active or Retired.

## risk_categories

- `category_id`: Primary key.
- `category_name`: Governance risk category.

## risks

- `risk_id`: Primary key.
- `risk_title`: Short risk name.
- `risk_description`: Risk statement.
- `asset_id`: Related asset.
- `category_id`: Related category.
- `likelihood`: Probability score from 1 to 5.
- `impact`: Business impact score from 1 to 5.
- `inherent_score`: Generated likelihood multiplied by impact.
- `severity`: Generated severity.
- `status`: Open, In Progress, Mitigated, Accepted, or Closed.
- `risk_owner`: Accountable owner.
- `identified_date`: Date identified.
- `target_resolution_date`: Target remediation date.

## controls

- `control_id`: Primary key.
- `control_name`: Control name.
- `control_type`: Preventive, Detective, or Corrective.
- `control_description`: Control purpose.
- `control_owner`: Accountable owner.
- `effectiveness`: Low, Medium, or High.
- `status`: Implemented, Planned, or Needs Review.

## risk_controls

- `risk_control_id`: Primary key.
- `risk_id`: Related risk.
- `control_id`: Related control.
- `control_notes`: Notes about the relationship.

## mitigation_plans

- `mitigation_id`: Primary key.
- `risk_id`: Related risk.
- `action_plan`: Mitigation action.
- `owner`: Action owner.
- `due_date`: Target completion date.
- `progress_percent`: Completion percentage.
- `status`: Not Started, In Progress, Completed, or Delayed.

## compliance_requirements

- `requirement_id`: Primary key.
- `framework`: ISO 27001, NIST CSF, or Internal Policy.
- `requirement_code`: Requirement identifier.
- `requirement_title`: Requirement title.
- `requirement_description`: Requirement description.

## compliance_mapping

- `mapping_id`: Primary key.
- `control_id`: Related control.
- `requirement_id`: Related requirement.
- `compliance_status`: Compliant, Partial, Non-Compliant, or Not Reviewed.

## incidents

- `incident_id`: Primary key.
- `risk_id`: Related risk.
- `incident_title`: Incident summary.
- `incident_date`: Incident date.
- `severity`: Low, Medium, High, or Critical.
- `status`: Open, Investigating, Resolved, or Closed.
