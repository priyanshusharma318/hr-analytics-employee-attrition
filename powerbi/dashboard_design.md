# Power BI 5-Page Dashboard Architecture & Data Model Guide

> **Note:** This document specifies the Power BI Desktop data model, relationships, slicers, and 5-page report blueprint built on the CSV datasets exported in `powerbi/`. A `.pbix` file is **not** shipped in this repository; users import `powerbi/*.csv` into Power BI Desktop following this guide.

---

## 1. Star-Schema Data Model & Relationships

Import the five core model CSVs (`employee_snapshot_fact.csv`, `employee_dimension.csv`, `department_dimension.csv`, `job_dimension.csv`, `compensation_dimension.csv`), plus optionally the pre-aggregated summary tables (`department_summary.csv`, `job_role_summary.csv`, `attrition_summary.csv`, `satisfaction_summary.csv`, `workforce_summary.csv`) for QA validation.

| From Table (Column) | To Table (Column) | Cardinality | Cross-Filter Direction | Active |
|---|---|---|---|---|
| `department_dimension[DepartmentID]` | `employee_snapshot_fact[DepartmentID]` | `One-to-Many (1:*)` | `Single` (`department_dimension` -> `fact`) | Yes |
| `job_dimension[JobID]` | `employee_snapshot_fact[JobID]` | `One-to-Many (1:*)` | `Single` (`job_dimension` -> `fact`) | Yes |
| `employee_dimension[EmployeeNumber]` | `employee_snapshot_fact[EmployeeNumber]` | `One-to-One (1:1)` | `Both` (or `Single` if modeling attributes on dim) | Yes |
| `employee_dimension[EmployeeNumber]` | `compensation_dimension[EmployeeNumber]` | `One-to-One (1:1)` | `Both` | Yes |

> **Modeling Tip:** Because `employee_dimension`, `compensation_dimension`, and `employee_snapshot_fact` share `EmployeeNumber` as a 1:1 key in this cross-sectional snapshot, setting `employee_dimension` <-> `employee_snapshot_fact` and `employee_dimension` <-> `compensation_dimension` with `Both` cross-filtering (or merging `compensation_dimension` / `employee_dimension` columns only when needed) allows slicers on `SalaryBand` or `AgeGroup` to filter fact measures cleanly without ambiguous paths.

---

## 2. Global Slicers (Synced Across Pages)
- `department_dimension[DepartmentName]` (Dropdown / Tile)
- `job_dimension[JobRole]` (Dropdown with search)
- `employee_dimension[AgeGroup]` (Sorted list)
- `compensation_dimension[SalaryBand]` (Sorted list)
- `employee_snapshot_fact[OverTime]` (Tile: Yes / No)
- `employee_snapshot_fact[TenureGroup]` (Dropdown)
- `employee_snapshot_fact[Attrition]` (Tile: Yes / No — used on exploratory visuals)

---

## 3. Five-Page Report Design

### Page 1: Executive HR Overview
- **Top KPI Cards:** `[Total Employees]`, `[Employees Stayed]`, `[Employees Left]`, `[Attrition Rate]`, `[Average Monthly Income]`, `[Average Tenure]`
- **Visuals:**
  - Clustered Bar Chart: `[Attrition Rate]` by `DepartmentName` (with constant reference line at overall `[Attrition Rate]`)
  - Stacked Column Chart: `[Employees Stayed]` & `[Employees Left]` by `DepartmentName`
  - Column Chart: `[Attrition Rate]` by `AgeGroup`
  - Donut / Bar Comparison: `[Attrition Rate]` by `OverTime`
- **Footer Banner:** Historical benchmark disclaimer (associations only; no causal inference or individual scoring).

### Page 2: Attrition Analysis
- **KPI Strip:** `[Attrition Rate]`, `[Overtime Attrition Rate]`, `[Non-Overtime Attrition Rate]`, `[Overtime Attrition Gap (pp)]`
- **Visuals:**
  - Horizontal Bar Chart: `[Job Role Attrition Rate]` by `JobRole` with `[Total Employees]` in tooltips and data labels
  - Matrix Table: `JobRole`, `[Total Employees]`, `[Employees Left]`, `[Attrition Rate]`, `[Average Monthly Income]`
  - Clustered Bar Chart: `[Attrition Rate]` by `MaritalStatus`
  - Clustered Bar Chart: `[Attrition Rate]` by `EducationField`

### Page 3: Department & Job Role Analysis
- **Slicers:** `DepartmentName`, `JobLevel`, `OverTime`
- **Visuals:**
  - Stacked Bar Chart: `[Total Employees]` by `JobRole` segmented by `DepartmentName`
  - Scatter / Bubble Chart: `Average Tenure` (X) vs `Average Monthly Income` (Y), bubble size = `[Total Employees]`, color = `[Attrition Rate]` by `JobRole`
  - Clustered Column Chart: `[Average Job Satisfaction]` and `[Average Environment Satisfaction]` by `DepartmentName`
  - Decomposition Tree: `[Employees Left]` broken down by `DepartmentName` -> `JobRole` -> `OverTime`

### Page 4: Compensation & Satisfaction
- **KPI Cards:** `[Average Monthly Income]`, `[Median Monthly Income]`, `[Average Satisfaction (Stayed)]`, `[Average Satisfaction (Left)]`
- **Visuals:**
  - Clustered Column Chart: `[Attrition Rate]` and `[Total Employees]` by `SalaryBand`
  - Clustered Bar Chart: `[Average Monthly Income]` by `JobRole` split by `Attrition`
  - Grouped Bar Chart: Mean scores for `JobSatisfaction`, `EnvironmentSatisfaction`, `WorkLifeBalance`, `RelationshipSatisfaction` comparing `Attrition = No` vs `Attrition = Yes`
  - Stacked Bar (100%): `OverTime` split by `SalaryBand` and `Attrition`

### Page 5: Workforce Demographics
- **Governance Note:** Aggregated workforce auditing view only; individual `EmployeeNumber` rows are not surfaced.
- **Visuals:**
  - Histogram / Column Chart: `[Total Employees]` and `[Attrition Rate]` by `AgeGroup`
  - Stacked Bar Chart: `[Total Employees]` by `Gender` and `Attrition`
  - Funnel / Bar Chart: `[Total Employees]` by `EducationLabel`
  - Clustered Bar Chart: `[Total Employees]` by `TenureGroup` and `MaritalStatus`
