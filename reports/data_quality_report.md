# Data Quality Audit Report

- **Generated:** 2026-12-03 09:40 UTC
- **Dataset:** IBM HR Analytics Employee Attrition & Performance
- **Source:** OpenML ID 43896 (canonical mirror of IBM Watson Analytics sample dataset WA_Fn-UseC_-HR-Employee-Attrition.csv)
- **License:** Open Database License (ODbL) / Database Contents License (DbCL)
- **Raw Dimensions:** 1,470 rows × 35 columns
- **Cleaned Dimensions (before feature engineering):** 1,470 rows × 35 columns

## 1. Schema & Completeness Checks
- Missing expected columns: `[]`
- Unexpected columns: `[]`
- Total missing values in raw data: `0`
- Exact duplicate rows removed: `0`
- Duplicate `EmployeeNumber` records removed: `0`
- Invalid `EmployeeNumber` values: `0`

## 2. Numeric & Domain Validation
- Numeric range violations detected: `None (0 violations)`
- Invalid categorical values detected: `None (0 violations)`

## 3. Logical Consistency Checks
| Check Rule | Violations |
|---|---:|
| `YearsAtCompany_gt_TotalWorkingYears` | 0 |
| `YearsInCurrentRole_gt_YearsAtCompany` | 0 |
| `YearsSinceLastPromotion_gt_YearsAtCompany` | 0 |
| `YearsWithCurrManager_gt_YearsAtCompany` | 0 |
| `Age_minus_TotalWorkingYears_lt_14` | 0 |

## 4. Constant & Low-Variance Column Investigation
Constant columns were **investigated rather than blindly deleted**:

| Column | Constant Value | Investigation Finding |
|---|---|---|
| `EmployeeCount` | `1` | Always `1` across all records (per-row headcount indicator in IBM HR export). |
| `Over18` | `Y` | Always `'Y'` across all records (minimum observed age is 18). |
| `StandardHours` | `80` | Always `80` across all records (standard biweekly reference schedule). |

- **Low-variance note:** `PerformanceRating` has documented scale 1–4, but only values `[3, 4]` appear in this historical dataset.
- **Identifier note:** `EmployeeNumber` spans `1` to `2068` across `1,470` unique records (non-contiguous IDs consistent with an extracted sample).

## 5. Numeric Summary Statistics (Core Raw Numeric Columns)
| Column | Min | Median | Mean | Max | Std Dev |
|---|---:|---:|---:|---:|---:|
| `Age` | 18 | 36.0 | 36.92 | 60 | 9.14 |
| `MonthlyIncome` | 1009 | 4919.0 | 6502.93 | 19999 | 4707.96 |
| `DailyRate` | 102 | 802.0 | 802.49 | 1499 | 403.51 |
| `HourlyRate` | 30 | 66.0 | 65.89 | 100 | 20.33 |
| `MonthlyRate` | 2094 | 14235.5 | 14313.10 | 26999 | 7117.79 |
| `DistanceFromHome` | 1 | 7.0 | 9.19 | 29 | 8.11 |
| `TotalWorkingYears` | 0 | 10.0 | 11.28 | 40 | 7.78 |
| `YearsAtCompany` | 0 | 5.0 | 7.01 | 40 | 6.13 |
| `YearsInCurrentRole` | 0 | 3.0 | 4.23 | 18 | 3.62 |
| `YearsSinceLastPromotion` | 0 | 1.0 | 2.19 | 15 | 3.22 |
| `YearsWithCurrManager` | 0 | 3.0 | 4.12 | 17 | 3.57 |
| `JobSatisfaction` | 1 | 3.0 | 2.73 | 4 | 1.10 |
| `EnvironmentSatisfaction` | 1 | 3.0 | 2.72 | 4 | 1.09 |
| `RelationshipSatisfaction` | 1 | 3.0 | 2.71 | 4 | 1.08 |
| `WorkLifeBalance` | 1 | 3.0 | 2.76 | 4 | 0.71 |
| `JobInvolvement` | 1 | 3.0 | 2.73 | 4 | 0.71 |
