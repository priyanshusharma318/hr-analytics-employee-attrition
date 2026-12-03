# Power BI DAX Measures Reference

> **Important Scope Note:** This folder contains Power BI-ready CSV exports (`*.csv`), DAX measure definitions, and the star-schema design specification for building the report in **Power BI Desktop**. No compiled `.pbix` binary file is claimed or included in this repository.

## Star Schema Table Names (After Importing `powerbi/*.csv`)
- Fact table: `employee_snapshot_fact`
- Dimension tables:
  - `employee_dimension`
  - `department_dimension`
  - `job_dimension`
  - `compensation_dimension`

---

## Core Workforce & Attrition DAX Measures

```dax
Total Employees =
COUNTROWS ( employee_snapshot_fact )
```

```dax
Employees Left =
CALCULATE (
    COUNTROWS ( employee_snapshot_fact ),
    employee_snapshot_fact[Attrition] = "Yes"
)
```

```dax
Employees Stayed =
CALCULATE (
    COUNTROWS ( employee_snapshot_fact ),
    employee_snapshot_fact[Attrition] = "No"
)
```

```dax
Attrition Rate =
DIVIDE ( [Employees Left], [Total Employees], 0 )
```

```dax
Retention Rate =
DIVIDE ( [Employees Stayed], [Total Employees], 0 )
```

```dax
Average Monthly Income =
AVERAGE ( compensation_dimension[MonthlyIncome] )
```

```dax
Median Monthly Income =
MEDIAN ( compensation_dimension[MonthlyIncome] )
```

```dax
Average Employee Age =
AVERAGE ( employee_dimension[Age] )
```

```dax
Average Tenure =
AVERAGE ( employee_snapshot_fact[YearsAtCompany] )
```

---

## Departmental, Role & Overtime Measures

```dax
Employee Count by Department =
CALCULATE (
    [Total Employees],
    ALLEXCEPT ( department_dimension, department_dimension[DepartmentName] )
)
```

```dax
Department Attrition Rate =
CALCULATE (
    [Attrition Rate],
    ALLEXCEPT ( department_dimension, department_dimension[DepartmentName] )
)
```

```dax
Job Role Attrition Rate =
CALCULATE (
    [Attrition Rate],
    ALLEXCEPT ( job_dimension, job_dimension[JobRole] )
)
```

```dax
Overtime Employees =
CALCULATE (
    [Total Employees],
    employee_snapshot_fact[OverTime] = "Yes"
)
```

```dax
Overtime Share =
DIVIDE ( [Overtime Employees], [Total Employees], 0 )
```

```dax
Overtime Attrition Rate =
CALCULATE (
    [Attrition Rate],
    employee_snapshot_fact[OverTime] = "Yes"
)
```

```dax
Non-Overtime Attrition Rate =
CALCULATE (
    [Attrition Rate],
    employee_snapshot_fact[OverTime] = "No"
)
```

```dax
Overtime Attrition Gap (pp) =
( [Overtime Attrition Rate] - [Non-Overtime Attrition Rate] ) * 100
```

---

## Employee Satisfaction Measures

```dax
Average Job Satisfaction =
AVERAGE ( employee_snapshot_fact[JobSatisfaction] )
```

```dax
Average Environment Satisfaction =
AVERAGE ( employee_snapshot_fact[EnvironmentSatisfaction] )
```

```dax
Average WorkLife Balance =
AVERAGE ( employee_snapshot_fact[WorkLifeBalance] )
```

```dax
Average Relationship Satisfaction =
AVERAGE ( employee_snapshot_fact[RelationshipSatisfaction] )
```

```dax
Average Satisfaction =
AVERAGE ( employee_snapshot_fact[OverallSatisfactionScore] )
```

```dax
Average Satisfaction (Stayed) =
CALCULATE (
    [Average Satisfaction],
    employee_snapshot_fact[Attrition] = "No"
)
```

```dax
Average Satisfaction (Left) =
CALCULATE (
    [Average Satisfaction],
    employee_snapshot_fact[Attrition] = "Yes"
)
```

---

## Formatting Recommendations in Power BI Desktop
- Format `[Attrition Rate]`, `[Retention Rate]`, `[Department Attrition Rate]`, `[Job Role Attrition Rate]`, `[Overtime Attrition Rate]`, and `[Overtime Share]` as **Percentage (`0.0%`)**.
- Format `[Average Monthly Income]` and `[Median Monthly Income]` as **Currency (`$#,##0`)**.
- Format `[Average Tenure]`, `[Average Employee Age]`, and `[Average Satisfaction]` as **Decimal (`0.00`)**.
- Format `[Total Employees]`, `[Employees Left]`, and `[Employees Stayed]` as **Whole Number (`#,##0`)**.
