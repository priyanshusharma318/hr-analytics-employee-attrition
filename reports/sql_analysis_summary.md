# SQL Database & Analytical Query Summary

- **Generated:** 2026-12-03 09:40 UTC
- **Queries Executed:** 22
- **Relational Schema:** `dim_employee`, `dim_department`, `dim_job`, `dim_compensation`, `fact_employee_snapshot` + 3 analytical views (`vw_employee_analytics`, `vw_department_attrition`, `vw_job_role_attrition`).

## Query 1: Overall Attrition Summary
- **Rows returned:** 1

| total_employees | employees_left | employees_stayed | attrition_rate_pct |
| --- | --- | --- | --- |
| 1,470.00 | 237.00 | 1,233.00 | 16.12 |

## Query 2: Department Attrition Comparison
- **Rows returned:** 3

| department | total_employees | employees_left | employees_stayed | attrition_rate_pct |
| --- | --- | --- | --- | --- |
| Sales | 446 | 92 | 354 | 20.63 |
| Human Resources | 63 | 12 | 51 | 19.05 |
| Research & Development | 961 | 133 | 828 | 13.84 |

## Query 3: Job Role Attrition Analysis
- **Rows returned:** 9

| job_role | total_employees | employees_left | employees_stayed | attrition_rate_pct |
| --- | --- | --- | --- | --- |
| Sales Representative | 83 | 33 | 50 | 39.76 |
| Laboratory Technician | 259 | 62 | 197 | 23.94 |
| Human Resources | 52 | 12 | 40 | 23.08 |
| Sales Executive | 326 | 57 | 269 | 17.48 |
| Research Scientist | 292 | 47 | 245 | 16.10 |
| Manufacturing Director | 145 | 10 | 135 | 6.90 |
| Healthcare Representative | 131 | 9 | 122 | 6.87 |
| Manager | 102 | 5 | 97 | 4.90 |
| Research Director | 80 | 2 | 78 | 2.50 |

## Query 4: Overtime vs Attrition Analysis
- **Rows returned:** 2

| overtime | total_employees | employees_left | employees_stayed | attrition_rate_pct | avg_monthly_income |
| --- | --- | --- | --- | --- | --- |
| Yes | 416 | 127 | 289 | 30.53 | 6,548.55 |
| No | 1054 | 110 | 944 | 10.44 | 6,484.93 |

## Query 5: Salary Band Attrition Analysis
- **Rows returned:** 4

| salary_band | total_employees | employees_left | attrition_rate_pct | avg_monthly_income |
| --- | --- | --- | --- | --- |
| Low | 395 | 113 | 28.61 | 2,394.07 |
| Lower-Middle | 354 | 50 | 14.12 | 4,077.16 |
| Upper-Middle | 388 | 40 | 10.31 | 6,451.39 |
| High | 333 | 34 | 10.21 | 14,015.61 |

## Query 6: Age Group Attrition Analysis
- **Rows returned:** 5

| age_group | total_employees | employees_left | attrition_rate_pct | avg_monthly_income |
| --- | --- | --- | --- | --- |
| Under 25 | 97 | 38 | 39.18 | 2,658.77 |
| 25–34 | 554 | 112 | 20.22 | 4,785.82 |
| 35–44 | 505 | 51 | 10.10 | 6,787.71 |
| 45–54 | 245 | 25 | 10.20 | 10,201.99 |
| 55+ | 69 | 11 | 15.94 | 10,475.12 |

## Query 7: Tenure Group Attrition Analysis
- **Rows returned:** 5

| tenure_group | total_employees | employees_left | attrition_rate_pct | avg_years_at_company |
| --- | --- | --- | --- | --- |
| Less than 1 year | 44 | 16 | 36.36 | 0.00 |
| 1–2 years | 298 | 86 | 28.86 | 1.43 |
| 3–5 years | 434 | 60 | 13.82 | 4.16 |
| 6–10 years | 448 | 55 | 12.28 | 8.18 |
| More than 10 years | 246 | 20 | 8.13 | 17.92 |

## Query 8: Satisfaction Comparisons (Stayed vs Left)
- **Rows returned:** 2

| attrition_status | employee_count | avg_job_satisfaction | avg_environment_satisfaction | avg_relationship_satisfaction | avg_work_life_balance | avg_job_involvement | avg_overall_satisfaction |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Yes | 237 | 2.47 | 2.46 | 2.60 | 2.66 | 2.52 | 2.55 |
| No | 1233 | 2.78 | 2.77 | 2.73 | 2.78 | 2.77 | 2.77 |

## Query 9: Average Income by Department and Attrition Status
- **Rows returned:** 6

| department | attrition_status | employee_count | avg_monthly_income | min_monthly_income | max_monthly_income |
| --- | --- | --- | --- | --- | --- |
| Human Resources | Yes | 12 | 3,715.75 | 1555 | 10482 |
| Human Resources | No | 51 | 7,345.98 | 2064 | 19717 |
| Research & Development | Yes | 133 | 4,108.08 | 1009 | 19859 |
| Research & Development | No | 828 | 6,630.33 | 1051 | 19999 |
| Sales | Yes | 92 | 5,908.46 | 1081 | 19845 |
| Sales | No | 354 | 7,232.24 | 1052 | 19847 |

## Query 10: Employee Distribution and Attrition by Education Level
- **Rows returned:** 5

| education_code | education_level | total_employees | employees_left | attrition_rate_pct | workforce_share_pct |
| --- | --- | --- | --- | --- | --- |
| 1 | Below College | 170 | 31 | 18.24 | 11.56 |
| 2 | College | 282 | 44 | 15.60 | 19.18 |
| 3 | Bachelor | 572 | 99 | 17.31 | 38.91 |
| 4 | Master | 398 | 58 | 14.57 | 27.07 |
| 5 | Doctor | 48 | 5 | 10.42 | 3.27 |

## Query 11: Highest Attrition Job Roles with Sample Sizes and Reliability Flag
- **Rows returned:** 9

| job_role | sample_size | employees_left | attrition_rate_pct | sample_size_note |
| --- | --- | --- | --- | --- |
| Sales Representative | 83 | 33 | 39.76 | Adequate (>=50) |
| Laboratory Technician | 259 | 62 | 23.94 | Adequate (>=50) |
| Human Resources | 52 | 12 | 23.08 | Adequate (>=50) |
| Sales Executive | 326 | 57 | 17.48 | Adequate (>=50) |
| Research Scientist | 292 | 47 | 16.10 | Adequate (>=50) |
| Manufacturing Director | 145 | 10 | 6.90 | Adequate (>=50) |
| Healthcare Representative | 131 | 9 | 6.87 | Adequate (>=50) |
| Manager | 102 | 5 | 4.90 | Adequate (>=50) |
| Research Director | 80 | 2 | 2.50 | Adequate (>=50) |

## Query 12: Department Workforce Composition and Share
- **Rows returned:** 3

| department | employee_count | workforce_share_pct | female_count | male_count | avg_age |
| --- | --- | --- | --- | --- | --- |
| Research & Development | 961 | 65.37 | 379 | 582 | 37.04 |
| Sales | 446 | 30.34 | 189 | 257 | 36.54 |
| Human Resources | 63 | 4.29 | 20 | 43 | 37.81 |

## Query 13: Average Tenure and Experience by Department
- **Rows returned:** 3

| department | employee_count | avg_years_at_company | avg_total_working_years | avg_years_in_current_role | avg_years_with_curr_manager |
| --- | --- | --- | --- | --- | --- |
| Sales | 446 | 7.28 | 11.11 | 4.49 | 4.27 |
| Human Resources | 63 | 7.24 | 11.56 | 3.54 | 3.67 |
| Research & Development | 961 | 6.86 | 11.34 | 4.16 | 4.08 |

## Query 14: Top 15 Longest-Tenured Records (Aggregated/De-identified Attributes)
- **Rows returned:** 15

| employee_number | department | job_role | years_at_company | total_working_years | years_in_current_role | attrition_status |
| --- | --- | --- | --- | --- | --- | --- |
| 165 | Research & Development | Healthcare Representative | 40 | 40 | 10 | Yes |
| 131 | Sales | Sales Executive | 37 | 38 | 10 | No |
| 374 | Research & Development | Manager | 36 | 37 | 10 | No |
| 1578 | Sales | Manager | 36 | 36 | 6 | No |
| 776 | Sales | Manager | 34 | 34 | 6 | No |
| 259 | Research & Development | Manager | 33 | 34 | 18 | No |
| 1278 | Research & Development | Healthcare Representative | 33 | 34 | 9 | No |
| 1572 | Research & Development | Manufacturing Director | 33 | 34 | 7 | Yes |
| 329 | Sales | Manager | 33 | 33 | 7 | No |
| 1352 | Human Resources | Manager | 33 | 33 | 9 | No |
| 1038 | Sales | Manager | 32 | 33 | 14 | Yes |
| 644 | Human Resources | Manager | 32 | 32 | 5 | No |
| 1539 | Research & Development | Research Director | 32 | 32 | 6 | No |
| 825 | Research & Development | Research Director | 31 | 40 | 15 | Yes |
| 638 | Research & Development | Research Director | 31 | 31 | 9 | No |

## Query 15: Attrition by Marital Status
- **Rows returned:** 3

| marital_status | total_employees | employees_left | employees_stayed | attrition_rate_pct |
| --- | --- | --- | --- | --- |
| Single | 470 | 120 | 350 | 25.53 |
| Married | 673 | 84 | 589 | 12.48 |
| Divorced | 327 | 33 | 294 | 10.09 |

## Query 16: Attrition by Job Level
- **Rows returned:** 5

| job_level | total_employees | employees_left | attrition_rate_pct | avg_monthly_income |
| --- | --- | --- | --- | --- |
| 1.00 | 543.00 | 143.00 | 26.34 | 2,786.92 |
| 2.00 | 534.00 | 52.00 | 9.74 | 5,502.28 |
| 3.00 | 218.00 | 32.00 | 14.68 | 9,817.25 |
| 4.00 | 106.00 | 5.00 | 4.72 | 15,503.78 |
| 5.00 | 69.00 | 5.00 | 7.25 | 19,191.83 |

## Query 17: Average Income and Salary Hike by Job Role
- **Rows returned:** 9

| job_role | employee_count | avg_monthly_income | min_monthly_income | max_monthly_income | avg_percent_salary_hike |
| --- | --- | --- | --- | --- | --- |
| Manager | 102 | 17,181.68 | 11244 | 19999 | 15.14 |
| Research Director | 80 | 16,033.55 | 11031 | 19973 | 14.95 |
| Healthcare Representative | 131 | 7,528.76 | 4000 | 13966 | 15.45 |
| Manufacturing Director | 145 | 7,295.14 | 4011 | 13973 | 15.59 |
| Sales Executive | 326 | 6,924.28 | 4001 | 13872 | 14.89 |
| Human Resources | 52 | 4,235.75 | 1555 | 10725 | 14.81 |
| Research Scientist | 292 | 3,239.97 | 1009 | 9724 | 15.45 |
| Laboratory Technician | 259 | 3,237.17 | 1102 | 7403 | 15.05 |
| Sales Representative | 83 | 2,626.00 | 1052 | 6632 | 15.67 |

## Query 18: Promotion Wait and Tenure Attrition Analysis
- **Rows returned:** 4

| promotion_wait_band | total_employees | employees_left | attrition_rate_pct | avg_years_at_company |
| --- | --- | --- | --- | --- |
| 0 years | 581 | 110 | 18.93 | 4.40 |
| 1–2 years | 516 | 76 | 14.73 | 5.75 |
| 3–5 years | 158 | 16 | 10.13 | 11.46 |
| 6+ years | 215 | 35 | 16.28 | 13.80 |

## Query 19: Department Satisfaction Breakdown
- **Rows returned:** 3

| department | employee_count | avg_job_satisfaction | avg_environment_satisfaction | avg_relationship_satisfaction | avg_work_life_balance | avg_overall_satisfaction |
| --- | --- | --- | --- | --- | --- | --- |
| Human Resources | 63 | 2.60 | 2.68 | 2.89 | 2.92 | 2.77 |
| Sales | 446 | 2.75 | 2.68 | 2.69 | 2.82 | 2.73 |
| Research & Development | 961 | 2.73 | 2.74 | 2.71 | 2.73 | 2.73 |

## Query 20: Overall Workforce Executive Summary
- **Rows returned:** 1

| total_employees | employees_left | employees_stayed | overall_attrition_rate_pct | avg_age | avg_monthly_income | avg_years_at_company | avg_total_working_years | overtime_pct | avg_overall_satisfaction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1,470.00 | 237.00 | 1,233.00 | 16.12 | 36.92 | 6,502.93 | 7.01 | 11.28 | 28.30 | 2.73 |

## Query 21: Department x Overtime Cross-Tabulation
- **Rows returned:** 6

| department | overtime | total_employees | employees_left | attrition_rate_pct |
| --- | --- | --- | --- | --- |
| Human Resources | Yes | 17 | 5 | 29.41 |
| Human Resources | No | 46 | 7 | 15.22 |
| Research & Development | Yes | 271 | 74 | 27.31 |
| Research & Development | No | 690 | 59 | 8.55 |
| Sales | Yes | 128 | 48 | 37.50 |
| Sales | No | 318 | 44 | 13.84 |

## Query 22: Business Travel Frequency Attrition Analysis
- **Rows returned:** 3

| business_travel | total_employees | employees_left | attrition_rate_pct |
| --- | --- | --- | --- |
| Travel_Frequently | 277 | 69 | 24.91 |
| Travel_Rarely | 1043 | 156 | 14.96 |
| Non-Travel | 150 | 12 | 8.00 |

