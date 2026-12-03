"""Tests for descriptive attrition modules and statistical edge cases."""

from __future__ import annotations

import math

import pandas as pd

from src.attrition_analysis import (
    analyze_department_attrition,
    analyze_job_role_attrition,
    analyze_overtime_attrition,
    analyze_salary_attrition,
)
from src.statistical_analysis import (
    chi_square_attrition_test,
    compare_numeric_by_attrition,
    compute_correlation_matrix,
    wilson_confidence_interval,
)


def test_wilson_confidence_interval_edge_cases():
    assert wilson_confidence_interval(0, 0) == (0.0, 0.0)
    lo_zero, hi_zero = wilson_confidence_interval(0, 50)
    assert lo_zero == 0.0 and 0.0 < hi_zero < 10.0

    lo_full, hi_full = wilson_confidence_interval(50, 50)
    assert 90.0 < lo_full < 100.0 and hi_full == 100.0


def test_chi_square_edge_cases(sample_featured_df):
    # Single unique category -> degenerate contingency table
    single_cat = sample_featured_df.copy()
    single_cat["Department"] = "Sales"
    res = chi_square_attrition_test(single_cat, "Department")
    assert math.isnan(res["chi2_statistic"])
    assert res["significant_at_0_05"] is False

    # Normal Overtime check
    ot_res = chi_square_attrition_test(sample_featured_df, "OverTime")
    assert ot_res["n_observations"] == 10
    assert ot_res["chi2_statistic"] > 0


def test_numeric_comparison_and_correlation_excludes_constants(sample_featured_df):
    comp = compare_numeric_by_attrition(sample_featured_df, ["MonthlyIncome", "Age"])
    assert len(comp) == 2
    assert set(comp["feature"]) == {"MonthlyIncome", "Age"}

    corr = compute_correlation_matrix(sample_featured_df)
    assert "EmployeeCount" not in corr.columns
    assert "StandardHours" not in corr.columns
    assert "EmployeeNumber" not in corr.columns
    assert "MonthlyIncome" in corr.columns


def test_attrition_analysis_modules(sample_featured_df):
    dept = analyze_department_attrition(sample_featured_df)
    assert "avg_monthly_income" in dept.columns

    roles = analyze_job_role_attrition(sample_featured_df, small_group_threshold=5)
    assert "small_sample_flag" in roles.columns
    assert bool(roles["small_sample_flag"].all()) is True

    ot = analyze_overtime_attrition(sample_featured_df)
    assert ot[ot["OverTime"] == "Yes"]["attrition_rate_pct"].iloc[0] == 100.0

    sal = analyze_salary_attrition(sample_featured_df)
    assert "by_salary_band" in sal and "by_attrition_status" in sal
