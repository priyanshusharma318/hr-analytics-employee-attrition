# Executive HR Analytics & Attrition Summary

- **Generated:** 2026-12-03 09:40 UTC
- **Dataset:** IBM HR Analytics Employee Attrition & Performance
- **Source:** OpenML ID 43896 (canonical mirror of IBM Watson Analytics sample dataset WA_Fn-UseC_-HR-Employee-Attrition.csv)
- **License:** Open Database License (ODbL) / Database Contents License (DbCL)

> **Analytical Scope & Ethics Notice:** Historical, observational, cross-sectional fictional benchmark dataset (1,470 employee records). Findings represent statistical associations and descriptive patterns, not causal proof or live workforce headcount. Not intended for automated hiring, promotion, termination, or individual scoring.

## 1. Headline Workforce KPIs (Historical Snapshot)
- **Total Employee Records:** 1,470
- **Employees Stayed (`Attrition = No`):** 1,233 (83.88%)
- **Employees Left (`Attrition = Yes`):** 237 (16.12%)
- **Average Age:** 36.92 years
- **Average Monthly Income:** \$6,502.93 (Median: \$4,919.00)
- **Average Company Tenure:** 7.01 years
- **Average Total Experience:** 11.28 years

## 2. Primary Descriptive Findings (Associations, Not Causal Proof)
1. **Overtime Association:** Employees working overtime show an attrition rate of **30.53%** (127/416) versus **10.44%** (110/1054) among non-overtime staff — a **20.09 percentage-point** difference.
2. **Department Concentration:** **Sales** records the highest department attrition rate at **20.63%** (92/446).
3. **Job Role Concentration:** **Sales Representative** has the highest role-level attrition rate at **39.76%** (33/83).
4. **Compensation Tier Pattern:** The **Low** salary band (< \$3,000/month) exhibits **28.61%** attrition (113/395) compared with **10.21%** (34/333) in the **High** band (≥ \$9,000/month).
5. **Early-Tenure Turnover:** Employees with **Less than 1 year** tenure exhibit **36.36%** attrition (16/44).

## 3. Recommended Areas for Qualitative HR Investigation
- Audit workload allocation and overtime scheduling in **Sales** and **Laboratory Technician / Sales Representative** roles.
- Review first-year onboarding, role clarity, and manager check-ins for employees under 2 years of tenure.
- Benchmark early-career compensation bands and career progression paths for entry-level roles.
- Conduct structured exit interviews and stay surveys focusing on job satisfaction and environment satisfaction.

## 4. Department Summary Table
| Department | total_employees | employees_left | employees_stayed | attrition_rate_pct | workforce_share_pct | avg_monthly_income | median_monthly_income | avg_years_at_company | avg_job_satisfaction | overtime_rate_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sales | 446 | 92 | 354 | 20.63 | 30.34 | 6,959.17 | 5,754.50 | 7.28 | 2.75 | 28.70 |
| Human Resources | 63 | 12 | 51 | 19.05 | 4.29 | 6,654.51 | 3,886.00 | 7.24 | 2.60 | 26.98 |
| Research & Development | 961 | 133 | 828 | 13.84 | 65.37 | 6,281.25 | 4,374.00 | 6.86 | 2.73 | 28.20 |
