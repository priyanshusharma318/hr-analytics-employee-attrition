# Data Cleaning Log

- **Run Timestamp:** 2026-12-03 09:40 UTC
- **Input Shape:** 1,470 rows × 35 columns
- **Output Shape (pre-feature engineering):** 1,470 rows × 35 columns
- **Raw File Integrity:** Original raw CSV preserved untouched (`read-only` ingestion).

## Chronological Cleaning & Validation Actions
1. Verified string columns: no leading/trailing whitespace or category mismatches found.
2. Verified missing values: 0 missing cells across all 35 columns.
3. Checked exact duplicate rows: 0 found.
4. Validated EmployeeNumber uniqueness: all 1,470 identifiers are unique.
5. Validated all numeric range rules (Age, MonthlyIncome, tenure, and satisfaction scales): 0 violations.
6. Validated categorical domains (Attrition, OverTime, Gender, Department, etc.): 0 invalid values.
7. Investigated constant columns ['EmployeeCount', 'Over18', 'StandardHours']: retained in processed table for schema auditability and explicitly excluded from correlation matrices and variance-based statistical tests.
8. Verified cross-column tenure and career consistency (YearsAtCompany <= TotalWorkingYears, YearsInCurrentRole <= YearsAtCompany, YearsSinceLastPromotion <= YearsAtCompany): 0 anomalies.

## Output Artifacts
- Processed cleaned dataset (with engineered features): `E:\HR-Analytics-Employee-Attrition\data\processed\cleaned_hr_data.csv`
- Data quality report: `E:\HR-Analytics-Employee-Attrition\reports\data_quality_report.md`
