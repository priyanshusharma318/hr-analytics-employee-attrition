"""Tests for HR KPI calculations, grouping aggregations, and feature engineering bins."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from src.hr_metrics import (
    calculate_attrition_by_group,
    calculate_satisfaction_comparison,
    calculate_workforce_kpis,
)


def test_workforce_kpis_calculation(sample_featured_df):
    kpis = calculate_workforce_kpis(sample_featured_df)
    # 4 'Yes' out of 10 rows in conftest fixture
    assert kpis["total_employees"] == 10
    assert kpis["employees_left"] == 4
    assert kpis["employees_stayed"] == 6
    assert kpis["attrition_rate_pct"] == 40.0
    assert kpis["retention_rate_pct"] == 60.0
    assert kpis["overtime_share_pct"] == 40.0


def test_empty_dataframe_kpis_and_grouping(sample_featured_df):
    empty = sample_featured_df.iloc[0:0]
    kpis = calculate_workforce_kpis(empty)
    assert kpis["total_employees"] == 0
    assert kpis["attrition_rate_pct"] == 0.0

    grouped = calculate_attrition_by_group(empty, "Department")
    assert grouped.empty


def test_department_and_job_role_aggregation(sample_featured_df):
    dept = calculate_attrition_by_group(sample_featured_df, "Department", sort_by_rate=True)
    assert dept["total_employees"].sum() == 10
    assert dept["employees_left"].sum() == 4
    sales = dept[dept["Department"] == "Sales"].iloc[0]
    # Sales rows: 101(Yes), 102(No), 108(No), 110(Yes) -> 2/4 = 50%
    assert sales["total_employees"] == 4
    assert sales["employees_left"] == 2
    assert sales["attrition_rate_pct"] == 50.0


def test_feature_engineering_bins_and_zero_tenure_handling(sample_featured_df):
    df = sample_featured_df.set_index("EmployeeNumber")

    # Age groups
    assert df.loc[101, "AgeGroup"] == "Under 25"       # Age 22
    assert df.loc[102, "AgeGroup"] == "25–34"          # Age 28
    assert df.loc[103, "AgeGroup"] == "35–44"          # Age 35
    assert df.loc[105, "AgeGroup"] == "45–54"          # Age 48
    assert df.loc[108, "AgeGroup"] == "55+"            # Age 56

    # Tenure groups
    assert df.loc[101, "TenureGroup"] == "Less than 1 year"    # 0 yrs
    assert df.loc[103, "TenureGroup"] == "1–2 years"           # 2 yrs
    assert df.loc[110, "TenureGroup"] == "3–5 years"           # 5 yrs
    assert df.loc[104, "TenureGroup"] == "6–10 years"          # 9 yrs
    assert df.loc[105, "TenureGroup"] == "More than 10 years"  # 14 yrs

    # Salary bands
    assert df.loc[101, "SalaryBand"] == "Low"            # 2200
    assert df.loc[107, "SalaryBand"] == "Lower-Middle"   # 4800
    assert df.loc[104, "SalaryBand"] == "Upper-Middle"   # 7800
    assert df.loc[105, "SalaryBand"] == "High"           # 15500

    # Zero-tenure handling: YearsAtCompany == 0 -> NaN (no ZeroDivisionError / inf)
    assert math.isnan(df.loc[101, "IncomePerYearTenure"])
    assert df.loc[102, "IncomePerYearTenure"] == pytest.approx(5500 / 4, rel=1e-3)


def test_satisfaction_comparison_structure(sample_featured_df):
    sat = calculate_satisfaction_comparison(sample_featured_df)
    assert len(sat) == 5
    assert set(sat["metric"]) == {
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "RelationshipSatisfaction",
        "WorkLifeBalance",
        "JobInvolvement",
    }
    js = sat[sat["metric"] == "JobSatisfaction"].iloc[0]
    assert js["left_mean"] < js["stayed_mean"]
