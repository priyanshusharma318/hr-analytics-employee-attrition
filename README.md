# HR Analytics & Employee Attrition Intelligence Platform

An end-to-end, reproducible **HR Analytics & Employee Attrition Intelligence Platform** built with **Python 3.12, Pandas, NumPy, SciPy, SQLite, SQLAlchemy, Matplotlib, Plotly, Streamlit, Power BI (star-schema exports + DAX guide), and Pytest**.

> **Analytical & Ethical Scope:** This project analyzes an observational, cross-sectional historical benchmark dataset (`n = 1,470`). All findings describe **statistical associations and descriptive patterns**, not causal proof or live workforce headcount. This platform does **not** perform automated hiring, promotion, termination, or individual employee risk scoring.

---

## 1. Project Overview
Employee turnover disrupts team continuity, institutional knowledge, and recruiting budgets. This platform ingests raw HR workforce records, validates and audits data quality, engineers domain-grounded HR features, builds a normalized SQLite relational warehouse with 22 analytical SQL queries, runs hypothesis tests and confidence intervals, generates static publication-ready figures and Markdown reports, exports a Power BI-ready star schema, and serves an interactive 8-page Streamlit intelligence dashboard.

## 2. Business Problem
HR leadership needs clear, defensible answers to core descriptive workforce questions:
- What is the overall historical employee attrition rate?
- Which departments and job roles exhibit the highest turnover, accounting for sample sizes?
- How strongly does overtime associate with employee attrition?
- How do compensation bands, tenure, age groups, and satisfaction scores differ between employees who stayed and those who left?
- Which operational areas warrant qualitative HR investigation (exit interviews, workload reviews, onboarding audits)?

## 3. Dataset Source and Limitations
- **Dataset:** IBM HR Analytics Employee Attrition & Performance (`WA_Fn-UseC_-HR-Employee-Attrition.csv`)
- **Legitimate Sources:**
  - Kaggle: [IBM HR Analytics Employee Attrition & Performance](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)
  - OpenML: [Dataset ID 43896 (`ibm-employee-attrition`)](https://www.openml.org/d/43896)
- **License:** Open Database License (ODbL) / Database Contents License (DbCL)
- **Dimensions:** `1,470` employee records × `35` raw columns (`1,470 × 53` after feature engineering)
- **Repository Data Policy:** Raw (`data/raw/*.csv`), processed (`data/processed/*.csv`), and local SQLite (`data/hr_analytics.sqlite`) files are ignored in `.gitignore` to keep the Git repository lightweight; a `100`-row stratified preview is included in [`data/sample/sample_hr_data.csv`](data/sample/sample_hr_data.csv). Place the downloaded raw CSV in `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv` and run `python main.py` to regenerate all processed outputs locally.
- **Limitations:**
  - Cross-sectional snapshot (no hire or termination dates; no longitudinal trend claims).
  - Fictional benchmark dataset rather than live HRIS records.
  - Constant administrative columns (`EmployeeCount = 1`, `StandardHours = 80`, `Over18 = 'Y'`) have zero variance; `PerformanceRating` contains only values `3` and `4`.

## 4. Technology Stack
- **Language:** Python 3.12
- **Data Processing & Statistics:** Pandas, NumPy, SciPy
- **Database & SQL:** SQLite, SQLAlchemy (`PRAGMA foreign_keys=ON`)
- **Visualization & Dashboard:** Plotly, Matplotlib, Streamlit (`st.navigation` multi-page app)
- **BI Integration:** Power BI Desktop CSV Star Schema + DAX Measure Library
- **Testing:** Pytest

## 5. Project Architecture
```text
HR-Analytics-Employee-Attrition/
├── app.py                        # Streamlit 8-page navigation entry point
├── main.py                       # End-to-end ETL, SQL, report, and Power BI pipeline
├── run_app.bat                   # Windows one-click launcher
├── requirements.txt
├── LICENSE
├── .gitignore
├── config/
│   └── settings.py               # Paths, schema rules, documented bin boundaries
├── data/
│   ├── raw/                      # Place WA_Fn-UseC_-HR-Employee-Attrition.csv here (gitignored)
│   ├── processed/                # Generated cleaned_hr_data.csv (gitignored)
│   ├── sample/                   # 100-row stratified sample_hr_data.csv (tracked)
│   └── hr_analytics.sqlite       # Generated normalized SQLite DB (gitignored)
├── src/
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── feature_engineering.py
│   ├── hr_metrics.py
│   ├── attrition_analysis.py
│   ├── statistical_analysis.py
│   ├── database.py
│   ├── sql_queries.py
│   └── report_generator.py
├── app/
│   ├── components.py             # Enterprise styling, KPI cards, Plotly helpers
│   ├── filters.py                # 10-filter sidebar with reset & empty-state guard
│   └── data_service.py           # @st.cache_data loaders and pure filter logic
├── pages/
│   ├── 1_Executive_Overview.py
│   ├── 2_Attrition_Analysis.py
│   ├── 3_Department_Job_Analysis.py
│   ├── 4_Compensation_Overtime.py
│   ├── 5_Employee_Satisfaction.py
│   ├── 6_Tenure_Experience.py
│   ├── 7_Workforce_Demographics.py
│   └── 8_Data_Explorer.py
├── sql/
│   └── analytics_queries.sql     # 22 documented analytical SQL queries
├── powerbi/
│   ├── dax_measures.md
│   ├── dashboard_design.md
│   └── *.csv                     # 10 star-schema & summary CSV exports
├── reports/
│   ├── figures/                  # 10 static Matplotlib figures (PNG)
│   ├── executive_summary.md
│   ├── attrition_analysis.md
│   ├── data_quality_report.md
│   ├── data_cleaning_log.md
│   └── sql_analysis_summary.md
└── tests/
    ├── conftest.py
    ├── test_data_cleaning.py
    ├── test_hr_metrics.py
    ├── test_attrition.py
    ├── test_database.py
    ├── test_sql.py
    └── test_streamlit_data.py
```

## 6. Data Cleaning Process
Implemented in [`src/data_cleaning.py`](src/data_cleaning.py):
1. Validates all 35 expected columns against [`config/settings.py`](config/settings.py).
2. Strips whitespace and standardizes categorical variants while leaving the original raw CSV untouched.
3. Audits missing values (`0` missing cells found in raw dataset).
4. Verifies exact duplicates (`0`) and `EmployeeNumber` uniqueness (`1,470` unique IDs).
5. Enforces numeric range rules (`Age`, `MonthlyIncome`, tenure fields, and 1–4 satisfaction scales).
6. Checks cross-column career consistency (`YearsAtCompany <= TotalWorkingYears`, `YearsInCurrentRole <= YearsAtCompany`, `YearsSinceLastPromotion <= YearsAtCompany`).
7. Investigates constant columns (`EmployeeCount`, `StandardHours`, `Over18`) rather than blindly deleting them, documenting findings in [`reports/data_quality_report.md`](reports/data_quality_report.md) and [`reports/data_cleaning_log.md`](reports/data_cleaning_log.md).

## 7. Feature Engineering & HR KPIs
[`src/feature_engineering.py`](src/feature_engineering.py) adds **18 documented analytical fields**:
- `AgeGroup`: `Under 25`, `25–34`, `35–44`, `45–54`, `55+`
- `TenureGroup`: `Less than 1 year` (`0`), `1–2 years`, `3–5 years`, `6–10 years`, `More than 10 years`
- `SalaryBand`: `Low` (`< $3,000`), `Lower-Middle` (`$3,000–$4,999`), `Upper-Middle` (`$5,000–$8,999`), `High` (`≥ $9,000`)
- `ExperienceCategory`: `Early Career (0–2 yrs)`, `Developing (3–7 yrs)`, `Experienced (8–15 yrs)`, `Veteran (16+ yrs)`
- `IncomePerYearTenure`: `MonthlyIncome / YearsAtCompany` (`NaN` when `YearsAtCompany == 0` to avoid division-by-zero distortion)
- `CompanyTenureRatio`, `RoleTenureRatio`, `PromotionWaitCategory`, `OverTimeFlag`, `AttritionFlag`, `OverallSatisfactionScore`, and 7 human-readable scale labels.

**Attrition Rate Definition** ([`src/hr_metrics.py`](src/hr_metrics.py)):
$$\text{Attrition Rate (\%)} = \frac{\text{Employees with Attrition = Yes}}{\text{Total Employees in Group}} \times 100$$
All KPI summaries report both numerator (`employees_left`) and denominator (`total_employees`) alongside percentages.

## 8. Statistical Analysis
[`src/statistical_analysis.py`](src/statistical_analysis.py) computes:
- 95% Wilson score confidence intervals for group attrition proportions.
- Pearson Chi-square tests of independence with Cramér's *V* effect sizes and expected-frequency (`>= 5`) assumption verification.
- Mann-Whitney *U* tests and Cohen's *d* for numeric comparisons between Stayed and Left groups.
- Pearson correlation matrix excluding zero-variance constants and identifier columns.

## 9. SQL Database Design & Queries
[`src/database.py`](src/database.py) builds a normalized 5-table SQLite schema (`dim_department`, `dim_job`, `dim_employee`, `dim_compensation`, `fact_employee_snapshot`) with primary/foreign keys, `CHECK` constraints, 7 analytical indexes, and 3 views (`vw_employee_analytics`, `vw_department_attrition`, `vw_job_role_attrition`).  
All **22 analytical SQL queries** are stored in [`sql/analytics_queries.sql`](sql/analytics_queries.sql) and summarized in [`reports/sql_analysis_summary.md`](reports/sql_analysis_summary.md).

## 10. Streamlit Dashboard (8 Pages)
1. **1. Executive HR Overview** ([`pages/1_Executive_Overview.py`](pages/1_Executive_Overview.py)) — Headline KPIs, department/age/overtime attrition, workforce composition, and dynamic executive summary.
2. **2. Attrition Deep Dive** ([`pages/2_Attrition_Analysis.py`](pages/2_Attrition_Analysis.py)) — Department, job role (with sample sizes), age, marital status, education field, Chi-square & Wilson CI tables.
3. **3. Department & Job Roles** ([`pages/3_Department_Job_Analysis.py`](pages/3_Department_Job_Analysis.py)) — Headcount, attrition, average salary, tenure, satisfaction, and role positioning bubble chart.
4. **4. Compensation & Overtime** ([`pages/4_Compensation_Overtime.py`](pages/4_Compensation_Overtime.py)) — Income histograms, salary bands, overtime splits, role boxplots, and tenure-income scatter.
5. **5. Employee Satisfaction** ([`pages/5_Employee_Satisfaction.py`](pages/5_Employee_Satisfaction.py)) — Stayed vs Left comparisons across all 5 satisfaction/involvement scales.
6. **6. Tenure & Experience** ([`pages/6_Tenure_Experience.py`](pages/6_Tenure_Experience.py)) — Exact years and grouped tenure/experience turnover, promotion wait bands, and age-tenure relationships.
7. **7. Workforce Demographics** ([`pages/7_Workforce_Demographics.py`](pages/7_Workforce_Demographics.py)) — Aggregated responsible workforce auditing across age, gender, marital status, education, and department.
8. **8. Data Explorer & Quality Audit** ([`pages/8_Data_Explorer.py`](pages/8_Data_Explorer.py)) — Schema profiling, cleaning logs, SQLite table/query browser, and permitted aggregated CSV downloads.

## 11. Power BI Integration
Power BI-ready star-schema CSV exports (`10` files), DAX measure definitions ([`powerbi/dax_measures.md`](powerbi/dax_measures.md)), and a 5-page report design guide ([`powerbi/dashboard_design.md`](powerbi/dashboard_design.md)) are located in `powerbi/`.  
*(Note: No compiled `.pbix` binary is included; import `powerbi/*.csv` into Power BI Desktop using the model guide.)*

## 12. Visual Reports (Generated Figures)
Static Matplotlib figures generated by `python main.py` in `reports/figures/`:

| Department Attrition | Job Role Attrition |
|---|---|
| ![Department Attrition](reports/figures/department_attrition.png) | ![Job Role Attrition](reports/figures/job_role_attrition.png) |

| Overtime Comparison | Correlation Heatmap |
|---|---|
| ![Overtime Comparison](reports/figures/overtime_comparison.png) | ![Correlation Heatmap](reports/figures/correlation_heatmap.png) |

Additional generated figures: `age_distribution.png`, `salary_distribution.png`, `satisfaction_comparison.png`, `tenure_analysis.png`, `department_workforce_composition.png`, `salary_band_comparison.png`.

## 13. Installation & Execution Instructions
1. Place the raw IBM HR CSV at `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv` (see Section 3 for official Kaggle / OpenML links).
2. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
3. Run the end-to-end pipeline (cleaning, feature engineering, SQLite DB, SQL queries, figures, Markdown reports, Power BI CSV exports):
   ```powershell
   python main.py
   ```
4. Launch the 8-page Streamlit dashboard:
   ```powershell
   python -m streamlit run app.py
   ```
   Or on Windows, run [`run_app.bat`](run_app.bat).

## 14. Testing Instructions
Run the automated Pytest suite:
```powershell
python -m pytest tests/ -v
```
Verified test run: `22 passed` across `tests/test_data_cleaning.py`, `tests/test_hr_metrics.py`, `tests/test_attrition.py`, `tests/test_database.py`, `tests/test_sql.py`, and `tests/test_streamlit_data.py`.

## 15. Actual Project Findings (`n = 1,470`)
- **Overall Attrition:** **16.12%** (**237** left / **1,470** total; **1,233** stayed / **83.88%**).
- **Overtime Association:** Employees working overtime had **30.53%** attrition (`127/416`, 95% CI `26.30%–35.12%`) vs **10.44%** (`110/1,054`, 95% CI `8.73%–12.43%`) without overtime — a **20.09 percentage-point** gap ($\chi^2 = 87.56, p = 8.16 \times 10^{-21}$, Cramér's $V = 0.24$).
- **Department & Role Patterns:** **Sales** recorded **20.63%** (`92/446`), **Human Resources** **19.05%** (`12/63`), and **Research & Development** **13.84%** (`133/961`). At the role level, **Sales Representative** (`39.76%`, `33/83`), **Laboratory Technician** (`23.94%`, `62/259`), and **Human Resources** (`23.08%`, `12/52`) experienced the highest turnover.
- **Compensation & Tenure:** **Low** salary band (`< $3,000`) experienced **28.61%** attrition (`113/395`) vs **10.21%** (`34/333`) in **High** (`≥ $9,000`). Mean monthly income was `$4,787.09` (median `$3,202`) for departures vs `$6,832.74` (median `$5,204`) for retained staff. Employees under **1 year** tenure had **36.36%** attrition (`16/44`) vs **8.13%** (`20/246`) for **More than 10 years**.
- **Non-Significant Dimensions:** Neither **Gender** ($\chi^2 = 1.12, p = 0.29$) nor **Education Level** ($\chi^2 = 3.07, p = 0.55$) showed a statistically significant association with attrition at $\alpha = 0.05$.

## 16. Limitations & Future Improvements
- **Limitations:** Observational cross-sectional snapshot cannot isolate causal mechanisms; `PerformanceRating` lacks variance (`3` and `4` only); `EducationField` Chi-square check has one small expected cell (`4.35 < 5`), flagged in [`reports/attrition_analysis.md`](reports/attrition_analysis.md).
- **Ethical Guardrails:** Aggregated demographic reporting is strictly for workforce equity and retention auditing, never for adverse individual employment actions.
- **Future Improvements:** Add longitudinal hire/exit cohort tracking if dated HRIS records become available, analyze qualitative exit-interview themes, and save a `.pbix` template built from `powerbi/*.csv`.
