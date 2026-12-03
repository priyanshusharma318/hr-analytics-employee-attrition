-- ============================================================================
-- HR Analytics & Employee Attrition Intelligence Platform
-- Normalized SQLite Analytical Queries (22 Queries)
-- ============================================================================

-- QUERY 1: Overall Attrition Summary
SELECT
    COUNT(*) AS total_employees,
    SUM(AttritionFlag) AS employees_left,
    COUNT(*) - SUM(AttritionFlag) AS employees_stayed,
    ROUND(AVG(AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_snapshot;

-- QUERY 2: Department Attrition Comparison
SELECT
    d.DepartmentName AS department,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    COUNT(*) - SUM(f.AttritionFlag) AS employees_stayed,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_snapshot f
JOIN dim_department d ON f.DepartmentID = d.DepartmentID
GROUP BY d.DepartmentName
ORDER BY attrition_rate_pct DESC, total_employees DESC;

-- QUERY 3: Job Role Attrition Analysis
SELECT
    j.JobRole AS job_role,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    COUNT(*) - SUM(f.AttritionFlag) AS employees_stayed,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_snapshot f
JOIN dim_job j ON f.JobID = j.JobID
GROUP BY j.JobRole
ORDER BY attrition_rate_pct DESC, total_employees DESC;

-- QUERY 4: Overtime vs Attrition Analysis
SELECT
    f.OverTime AS overtime,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    COUNT(*) - SUM(f.AttritionFlag) AS employees_stayed,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income
FROM fact_employee_snapshot f
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY f.OverTime
ORDER BY attrition_rate_pct DESC;

-- QUERY 5: Salary Band Attrition Analysis
SELECT
    c.SalaryBand AS salary_band,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income
FROM fact_employee_snapshot f
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY c.SalaryBand
ORDER BY
    CASE c.SalaryBand
        WHEN 'Low' THEN 1
        WHEN 'Lower-Middle' THEN 2
        WHEN 'Upper-Middle' THEN 3
        WHEN 'High' THEN 4
        ELSE 5
    END;

-- QUERY 6: Age Group Attrition Analysis
SELECT
    e.AgeGroup AS age_group,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income
FROM fact_employee_snapshot f
JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY e.AgeGroup
ORDER BY
    CASE e.AgeGroup
        WHEN 'Under 25' THEN 1
        WHEN '25–34' THEN 2
        WHEN '35–44' THEN 3
        WHEN '45–54' THEN 4
        WHEN '55+' THEN 5
        ELSE 6
    END;

-- QUERY 7: Tenure Group Attrition Analysis
SELECT
    f.TenureGroup AS tenure_group,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(f.YearsAtCompany), 2) AS avg_years_at_company
FROM fact_employee_snapshot f
GROUP BY f.TenureGroup
ORDER BY
    CASE f.TenureGroup
        WHEN 'Less than 1 year' THEN 1
        WHEN '1–2 years' THEN 2
        WHEN '3–5 years' THEN 3
        WHEN '6–10 years' THEN 4
        WHEN 'More than 10 years' THEN 5
        ELSE 6
    END;

-- QUERY 8: Satisfaction Comparisons (Stayed vs Left)
SELECT
    f.Attrition AS attrition_status,
    COUNT(*) AS employee_count,
    ROUND(AVG(f.JobSatisfaction), 3) AS avg_job_satisfaction,
    ROUND(AVG(f.EnvironmentSatisfaction), 3) AS avg_environment_satisfaction,
    ROUND(AVG(f.RelationshipSatisfaction), 3) AS avg_relationship_satisfaction,
    ROUND(AVG(f.WorkLifeBalance), 3) AS avg_work_life_balance,
    ROUND(AVG(f.JobInvolvement), 3) AS avg_job_involvement,
    ROUND(AVG(f.OverallSatisfactionScore), 3) AS avg_overall_satisfaction
FROM fact_employee_snapshot f
GROUP BY f.Attrition
ORDER BY f.Attrition DESC;

-- QUERY 9: Average Income by Department and Attrition Status
SELECT
    d.DepartmentName AS department,
    f.Attrition AS attrition_status,
    COUNT(*) AS employee_count,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income,
    MIN(c.MonthlyIncome) AS min_monthly_income,
    MAX(c.MonthlyIncome) AS max_monthly_income
FROM fact_employee_snapshot f
JOIN dim_department d ON f.DepartmentID = d.DepartmentID
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY d.DepartmentName, f.Attrition
ORDER BY d.DepartmentName, f.Attrition DESC;

-- QUERY 10: Employee Distribution and Attrition by Education Level
SELECT
    e.Education AS education_code,
    e.EducationLabel AS education_level,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM dim_employee), 2) AS workforce_share_pct
FROM fact_employee_snapshot f
JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY e.Education, e.EducationLabel
ORDER BY e.Education;

-- QUERY 11: Highest Attrition Job Roles with Sample Sizes and Reliability Flag
SELECT
    j.JobRole AS job_role,
    COUNT(*) AS sample_size,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    CASE WHEN COUNT(*) < 50 THEN 'Small Sample (<50)' ELSE 'Adequate (>=50)' END AS sample_size_note
FROM fact_employee_snapshot f
JOIN dim_job j ON f.JobID = j.JobID
GROUP BY j.JobRole
ORDER BY attrition_rate_pct DESC, sample_size DESC;

-- QUERY 12: Department Workforce Composition and Share
SELECT
    d.DepartmentName AS department,
    COUNT(*) AS employee_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM fact_employee_snapshot), 2) AS workforce_share_pct,
    SUM(CASE WHEN e.Gender = 'Female' THEN 1 ELSE 0 END) AS female_count,
    SUM(CASE WHEN e.Gender = 'Male' THEN 1 ELSE 0 END) AS male_count,
    ROUND(AVG(e.Age), 2) AS avg_age
FROM fact_employee_snapshot f
JOIN dim_department d ON f.DepartmentID = d.DepartmentID
JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY d.DepartmentName
ORDER BY employee_count DESC;

-- QUERY 13: Average Tenure and Experience by Department
SELECT
    d.DepartmentName AS department,
    COUNT(*) AS employee_count,
    ROUND(AVG(f.YearsAtCompany), 2) AS avg_years_at_company,
    ROUND(AVG(e.TotalWorkingYears), 2) AS avg_total_working_years,
    ROUND(AVG(f.YearsInCurrentRole), 2) AS avg_years_in_current_role,
    ROUND(AVG(f.YearsWithCurrManager), 2) AS avg_years_with_curr_manager
FROM fact_employee_snapshot f
JOIN dim_department d ON f.DepartmentID = d.DepartmentID
JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY d.DepartmentName
ORDER BY avg_years_at_company DESC;

-- QUERY 14: Top 15 Longest-Tenured Records (Aggregated/De-identified Attributes)
SELECT
    f.EmployeeNumber AS employee_number,
    d.DepartmentName AS department,
    j.JobRole AS job_role,
    f.YearsAtCompany AS years_at_company,
    e.TotalWorkingYears AS total_working_years,
    f.YearsInCurrentRole AS years_in_current_role,
    f.Attrition AS attrition_status
FROM fact_employee_snapshot f
JOIN dim_department d ON f.DepartmentID = d.DepartmentID
JOIN dim_job j ON f.JobID = j.JobID
JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
ORDER BY f.YearsAtCompany DESC, e.TotalWorkingYears DESC, f.EmployeeNumber ASC
LIMIT 15;

-- QUERY 15: Attrition by Marital Status
SELECT
    e.MaritalStatus AS marital_status,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    COUNT(*) - SUM(f.AttritionFlag) AS employees_stayed,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_snapshot f
JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY e.MaritalStatus
ORDER BY attrition_rate_pct DESC;

-- QUERY 16: Attrition by Job Level
SELECT
    j.JobLevel AS job_level,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income
FROM fact_employee_snapshot f
JOIN dim_job j ON f.JobID = j.JobID
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY j.JobLevel
ORDER BY j.JobLevel ASC;

-- QUERY 17: Average Income and Salary Hike by Job Role
SELECT
    j.JobRole AS job_role,
    COUNT(*) AS employee_count,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income,
    MIN(c.MonthlyIncome) AS min_monthly_income,
    MAX(c.MonthlyIncome) AS max_monthly_income,
    ROUND(AVG(c.PercentSalaryHike), 2) AS avg_percent_salary_hike
FROM fact_employee_snapshot f
JOIN dim_job j ON f.JobID = j.JobID
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
GROUP BY j.JobRole
ORDER BY avg_monthly_income DESC;

-- QUERY 18: Promotion Wait and Tenure Attrition Analysis
SELECT
    CASE
        WHEN f.YearsSinceLastPromotion = 0 THEN '0 years'
        WHEN f.YearsSinceLastPromotion BETWEEN 1 AND 2 THEN '1–2 years'
        WHEN f.YearsSinceLastPromotion BETWEEN 3 AND 5 THEN '3–5 years'
        ELSE '6+ years'
    END AS promotion_wait_band,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
    ROUND(AVG(f.YearsAtCompany), 2) AS avg_years_at_company
FROM fact_employee_snapshot f
GROUP BY promotion_wait_band
ORDER BY
    CASE promotion_wait_band
        WHEN '0 years' THEN 1
        WHEN '1–2 years' THEN 2
        WHEN '3–5 years' THEN 3
        ELSE 4
    END;

-- QUERY 19: Department Satisfaction Breakdown
SELECT
    d.DepartmentName AS department,
    COUNT(*) AS employee_count,
    ROUND(AVG(f.JobSatisfaction), 3) AS avg_job_satisfaction,
    ROUND(AVG(f.EnvironmentSatisfaction), 3) AS avg_environment_satisfaction,
    ROUND(AVG(f.RelationshipSatisfaction), 3) AS avg_relationship_satisfaction,
    ROUND(AVG(f.WorkLifeBalance), 3) AS avg_work_life_balance,
    ROUND(AVG(f.OverallSatisfactionScore), 3) AS avg_overall_satisfaction
FROM fact_employee_snapshot f
JOIN dim_department d ON f.DepartmentID = d.DepartmentID
GROUP BY d.DepartmentName
ORDER BY avg_overall_satisfaction DESC;

-- QUERY 20: Overall Workforce Executive Summary
SELECT
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    COUNT(*) - SUM(f.AttritionFlag) AS employees_stayed,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS overall_attrition_rate_pct,
    ROUND(AVG(e.Age), 2) AS avg_age,
    ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income,
    ROUND(AVG(f.YearsAtCompany), 2) AS avg_years_at_company,
    ROUND(AVG(e.TotalWorkingYears), 2) AS avg_total_working_years,
    ROUND(AVG(f.OverTimeFlag) * 100.0, 2) AS overtime_pct,
    ROUND(AVG(f.OverallSatisfactionScore), 3) AS avg_overall_satisfaction
FROM fact_employee_snapshot f
JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber;

-- QUERY 21: Department x Overtime Cross-Tabulation
SELECT
    d.DepartmentName AS department,
    f.OverTime AS overtime,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_snapshot f
JOIN dim_department d ON f.DepartmentID = d.DepartmentID
GROUP BY d.DepartmentName, f.OverTime
ORDER BY d.DepartmentName, f.OverTime DESC;

-- QUERY 22: Business Travel Frequency Attrition Analysis
SELECT
    f.BusinessTravel AS business_travel,
    COUNT(*) AS total_employees,
    SUM(f.AttritionFlag) AS employees_left,
    ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct
FROM fact_employee_snapshot f
GROUP BY f.BusinessTravel
ORDER BY attrition_rate_pct DESC;
