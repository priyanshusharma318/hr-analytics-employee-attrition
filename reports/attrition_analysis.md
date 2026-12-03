# Detailed Attrition & Statistical Analysis Report

- **Generated:** 2026-12-03 09:40 UTC
- **Sample Size:** 1,470 records

## 1. Statistical Methodology & Limitations
- **Study Design:** Observational, cross-sectional benchmark dataset (`n = 1,470`).
- **Causation Caveat:** Statistical tests measure association (`Chi-square`, `Cramér's V`, `Mann-Whitney U`, `Cohen's d`, `Pearson r`), **not causation**.
- **Small Group Threshold:** Job roles or segments with fewer than `50` employees are flagged to prevent over-interpreting noisy percentages.
- **Chi-Square Assumption:** Expected cell count ≥ 5 in all contingency table cells is explicitly checked and reported.

## 2. Job Role Attrition Ranking (with Sample Sizes)
| JobRole | total_employees | employees_left | employees_stayed | attrition_rate_pct | workforce_share_pct | avg_monthly_income | median_monthly_income | avg_years_at_company | avg_job_satisfaction | overtime_rate_pct | small_sample_flag |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sales Representative | 83 | 33 | 50 | 39.76 | 5.65 | 2,626.00 | 2,579.00 | 2.92 | 2.73 | 28.92 | False |
| Laboratory Technician | 259 | 62 | 197 | 23.94 | 17.62 | 3,237.17 | 2,886.00 | 5.02 | 2.69 | 23.94 | False |
| Human Resources | 52 | 12 | 40 | 23.08 | 3.54 | 4,235.75 | 3,093.00 | 5.33 | 2.56 | 25.00 | False |
| Sales Executive | 326 | 57 | 269 | 17.48 | 22.18 | 6,924.28 | 6,231.00 | 7.50 | 2.75 | 28.83 | False |
| Research Scientist | 292 | 47 | 245 | 16.10 | 19.86 | 3,239.97 | 2,887.50 | 5.11 | 2.77 | 33.22 | False |
| Manufacturing Director | 145 | 10 | 135 | 6.90 | 9.86 | 7,295.14 | 6,447.00 | 7.60 | 2.68 | 26.90 | False |
| Healthcare Representative | 131 | 9 | 122 | 6.87 | 8.91 | 7,528.76 | 6,811.00 | 8.37 | 2.79 | 28.24 | False |
| Manager | 102 | 5 | 97 | 4.90 | 6.94 | 17,181.68 | 17,454.50 | 14.43 | 2.71 | 26.47 | False |
| Research Director | 80 | 2 | 78 | 2.50 | 5.44 | 16,033.55 | 16,510.00 | 10.94 | 2.70 | 28.75 | False |

## 3. Overtime Attrition with 95% Wilson Confidence Intervals
| OverTime | total_employees | employees_left | attrition_rate_pct | ci_95_lower_pct | ci_95_upper_pct |
| --- | --- | --- | --- | --- | --- |
| Yes | 416 | 127 | 30.53 | 26.30 | 35.12 |
| No | 1054 | 110 | 10.44 | 8.73 | 12.43 |

## 4. Salary Band & Income Comparison
| SalaryBand | total_employees | employees_left | employees_stayed | attrition_rate_pct | workforce_share_pct |
| --- | --- | --- | --- | --- | --- |
| Low | 395 | 113 | 282 | 28.61 | 26.87 |
| Lower-Middle | 354 | 50 | 304 | 14.12 | 24.08 |
| Upper-Middle | 388 | 40 | 348 | 10.31 | 26.39 |
| High | 333 | 34 | 299 | 10.21 | 22.65 |

| Attrition | employee_count | mean_monthly_income | median_monthly_income | q25_monthly_income | q75_monthly_income |
| --- | --- | --- | --- | --- | --- |
| No | 1233 | 6,832.74 | 5,204.00 | 3,211.00 | 8,834.00 |
| Yes | 237 | 4,787.09 | 3,202.00 | 2,373.00 | 5,916.00 |

## 5. Tenure & Experience Breakdown
| TenureGroup | total_employees | employees_left | employees_stayed | attrition_rate_pct | workforce_share_pct |
| --- | --- | --- | --- | --- | --- |
| Less than 1 year | 44 | 16 | 28 | 36.36 | 2.99 |
| 1–2 years | 298 | 86 | 212 | 28.86 | 20.27 |
| 3–5 years | 434 | 60 | 374 | 13.82 | 29.52 |
| 6–10 years | 448 | 55 | 393 | 12.28 | 30.48 |
| More than 10 years | 246 | 20 | 226 | 8.13 | 16.73 |

## 6. Satisfaction & Involvement: Stayed vs Left
| metric | overall_mean | stayed_mean | left_mean | mean_diff_left_minus_stayed | stayed_median | left_median | stayed_low_pct | left_low_pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EnvironmentSatisfaction | 2.72 | 2.77 | 2.46 | -0.31 | 3.00 | 3.00 | 17.19 | 30.38 |
| JobInvolvement | 2.73 | 2.77 | 2.52 | -0.25 | 3.00 | 3.00 | 4.46 | 11.81 |
| JobSatisfaction | 2.73 | 2.78 | 2.47 | -0.31 | 3.00 | 3.00 | 18.09 | 27.85 |
| RelationshipSatisfaction | 2.71 | 2.73 | 2.60 | -0.14 | 3.00 | 3.00 | 17.76 | 24.05 |
| WorkLifeBalance | 2.76 | 2.78 | 2.66 | -0.12 | 3.00 | 3.00 | 4.46 | 10.55 |

## 7. Demographic Aggregations (Age Group & Marital Status)
| AgeGroup | total_employees | employees_left | employees_stayed | attrition_rate_pct | workforce_share_pct |
| --- | --- | --- | --- | --- | --- |
| Under 25 | 97 | 38 | 59 | 39.18 | 6.60 |
| 25–34 | 554 | 112 | 442 | 20.22 | 37.69 |
| 35–44 | 505 | 51 | 454 | 10.10 | 34.35 |
| 45–54 | 245 | 25 | 220 | 10.20 | 16.67 |
| 55+ | 69 | 11 | 58 | 15.94 | 4.69 |

| MaritalStatus | total_employees | employees_left | employees_stayed | attrition_rate_pct | workforce_share_pct |
| --- | --- | --- | --- | --- | --- |
| Single | 470 | 120 | 350 | 25.53 | 31.97 |
| Married | 673 | 84 | 589 | 12.48 | 45.78 |
| Divorced | 327 | 33 | 294 | 10.09 | 22.24 |

## 8. Chi-Square Tests of Independence vs Attrition
| feature | chi2_statistic | p_value | dof | cramers_v | min_expected_freq | assumption_met | n_observations | significant_at_0_05 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OverTime | 87.56 | 8.158e-21 | 1 | 0.24 | 67.07 | True | 1470 | True |
| JobRole | 86.19 | 2.752e-15 | 8 | 0.24 | 8.38 | True | 1470 | True |
| JobLevel | 72.53 | 6.635e-15 | 4 | 0.22 | 11.12 | True | 1470 | True |
| TenureGroup | 67.29 | 8.461e-14 | 4 | 0.21 | 7.09 | True | 1470 | True |
| AgeGroup | 64.88 | 2.724e-13 | 4 | 0.21 | 11.12 | True | 1470 | True |
| SalaryBand | 64.88 | 5.323e-14 | 3 | 0.21 | 53.69 | True | 1470 | True |
| StockOptionLevel | 60.60 | 4.379e-13 | 3 | 0.20 | 13.70 | True | 1470 | True |
| MaritalStatus | 46.16 | 9.456e-11 | 2 | 0.18 | 52.72 | True | 1470 | True |
| BusinessTravel | 24.18 | 5.609e-06 | 2 | 0.13 | 24.18 | True | 1470 | True |
| EducationField | 16.02 | 0.006774 | 5 | 0.10 | 4.35 | False | 1470 | True |
| Department | 10.80 | 0.004526 | 2 | 0.09 | 10.16 | True | 1470 | True |
| EducationLabel | 3.07 | 0.55 | 4 | 0.05 | 7.74 | True | 1470 | False |
| Gender | 1.12 | 0.29 | 1 | 0.03 | 94.80 | True | 1470 | False |

## 9. Non-Parametric Numeric Comparisons (Mann-Whitney U & Cohen's d)
| feature | stayed_n | left_n | stayed_mean | left_mean | stayed_median | left_median | mean_diff_left_minus_stayed | mann_whitney_u | p_value | cohens_d | significant_at_0_05 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TotalWorkingYears | 1233 | 237 | 11.86 | 8.24 | 10.00 | 7.00 | -3.62 | 100,567.00 | 2.4e-14 | -0.47 | True |
| YearsInCurrentRole | 1233 | 237 | 4.48 | 2.90 | 3.00 | 2.00 | -1.58 | 105,214.00 | 4.43e-12 | -0.44 | True |
| MonthlyIncome | 1233 | 237 | 6,832.74 | 4,787.09 | 5,204.00 | 3,202.00 | -2,045.65 | 100,620.50 | 2.951e-14 | -0.44 | True |
| Age | 1233 | 237 | 37.56 | 33.61 | 36.00 | 32.00 | -3.95 | 106,859.00 | 5.304e-11 | -0.44 | True |
| OverallSatisfactionScore | 1233 | 237 | 2.77 | 2.55 | 2.75 | 2.50 | -0.22 | 112,592.50 | 1.5e-08 | -0.44 | True |
| YearsWithCurrManager | 1233 | 237 | 4.37 | 2.85 | 3.00 | 2.00 | -1.52 | 106,361.50 | 1.807e-11 | -0.43 | True |
| YearsAtCompany | 1233 | 237 | 7.37 | 5.13 | 6.00 | 3.00 | -2.24 | 102,582.00 | 2.916e-13 | -0.37 | True |
| JobInvolvement | 1233 | 237 | 2.77 | 2.52 | 3.00 | 3.00 | -0.25 | 121,957.00 | 4.652e-06 | -0.36 | True |
| JobSatisfaction | 1233 | 237 | 2.78 | 2.47 | 3.00 | 3.00 | -0.31 | 123,362.50 | 7.958e-05 | -0.28 | True |
| EnvironmentSatisfaction | 1233 | 237 | 2.77 | 2.46 | 3.00 | 3.00 | -0.31 | 124,787.00 | 0.0002173 | -0.28 | True |
| DistanceFromHome | 1233 | 237 | 8.92 | 10.63 | 7.00 | 9.00 | 1.72 | 164,225.50 | 0.002387 | 0.21 | True |
| WorkLifeBalance | 1233 | 237 | 2.78 | 2.66 | 3.00 | 3.00 | -0.12 | 135,709.50 | 0.05 | -0.17 | True |
| RelationshipSatisfaction | 1233 | 237 | 2.73 | 2.60 | 3.00 | 3.00 | -0.13 | 136,678.50 | 0.10 | -0.12 | False |
| YearsSinceLastPromotion | 1233 | 237 | 2.23 | 1.95 | 1.00 | 1.00 | -0.29 | 134,374.00 | 0.04 | -0.09 | True |
