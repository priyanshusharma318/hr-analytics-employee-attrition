"""Descriptive attrition analysis modules across departments, roles, pay, tenure, and demographics."""

from __future__ import annotations

import pandas as pd

from config.settings import SMALL_GROUP_THRESHOLD
from src.hr_metrics import (
    calculate_attrition_by_group,
    calculate_satisfaction_comparison,
    calculate_workforce_kpis,
)


def analyze_department_attrition(df: pd.DataFrame) -> pd.DataFrame:
    """Compare headcount, attrition rates, salary, tenure, and satisfaction by department."""
    base = calculate_attrition_by_group(df, "Department", sort_by_rate=True)
    if base.empty:
        return base

    extra = (
        df.groupby("Department", observed=False)
        .agg(
            avg_monthly_income=("MonthlyIncome", "mean"),
            median_monthly_income=("MonthlyIncome", "median"),
            avg_years_at_company=("YearsAtCompany", "mean"),
            avg_job_satisfaction=("JobSatisfaction", "mean"),
            overtime_rate_pct=("OverTime", lambda s: (s == "Yes").mean() * 100.0),
        )
        .reset_index()
    )
    merged = base.merge(extra, on="Department", how="left")
    for col in ("avg_monthly_income", "median_monthly_income", "avg_years_at_company", "avg_job_satisfaction", "overtime_rate_pct"):
        merged[col] = merged[col].round(2)
    return merged


def analyze_job_role_attrition(
    df: pd.DataFrame,
    small_group_threshold: int = SMALL_GROUP_THRESHOLD,
) -> pd.DataFrame:
    """Rank job roles by attrition rate while surfacing sample sizes and small-group flags."""
    base = calculate_attrition_by_group(df, "JobRole", sort_by_rate=True)
    if base.empty:
        return base

    extra = (
        df.groupby("JobRole", observed=False)
        .agg(
            avg_monthly_income=("MonthlyIncome", "mean"),
            median_monthly_income=("MonthlyIncome", "median"),
            avg_years_at_company=("YearsAtCompany", "mean"),
            avg_job_satisfaction=("JobSatisfaction", "mean"),
            overtime_rate_pct=("OverTime", lambda s: (s == "Yes").mean() * 100.0),
        )
        .reset_index()
    )
    merged = base.merge(extra, on="JobRole", how="left")
    for col in ("avg_monthly_income", "median_monthly_income", "avg_years_at_company", "avg_job_satisfaction", "overtime_rate_pct"):
        merged[col] = merged[col].round(2)
    merged["small_sample_flag"] = merged["total_employees"] < small_group_threshold
    return merged


def analyze_overtime_attrition(df: pd.DataFrame) -> pd.DataFrame:
    """Compare attrition metrics for employees with vs without overtime."""
    return calculate_attrition_by_group(df, "OverTime", sort_by_rate=True)


def analyze_salary_attrition(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Analyze attrition across salary bands and stayed vs left income distributions."""
    by_band = calculate_attrition_by_group(df, "SalaryBand", sort_by_rate=False)
    by_status = (
        df.groupby("Attrition", observed=False)
        .agg(
            employee_count=("EmployeeNumber", "count"),
            mean_monthly_income=("MonthlyIncome", "mean"),
            median_monthly_income=("MonthlyIncome", "median"),
            q25_monthly_income=("MonthlyIncome", lambda s: s.quantile(0.25)),
            q75_monthly_income=("MonthlyIncome", lambda s: s.quantile(0.75)),
        )
        .reset_index()
    )
    for col in ("mean_monthly_income", "median_monthly_income", "q25_monthly_income", "q75_monthly_income"):
        if col in by_status.columns:
            by_status[col] = by_status[col].round(2)
    return {"by_salary_band": by_band, "by_attrition_status": by_status}


def analyze_tenure_attrition(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Analyze attrition across TenureGroup, ExperienceCategory, and PromotionWaitCategory."""
    return {
        "by_tenure_group": calculate_attrition_by_group(df, "TenureGroup", sort_by_rate=False),
        "by_experience_category": calculate_attrition_by_group(df, "ExperienceCategory", sort_by_rate=False),
        "by_promotion_wait": calculate_attrition_by_group(df, "PromotionWaitCategory", sort_by_rate=False),
    }


def analyze_demographics_attrition(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Aggregate attrition across demographic dimensions responsibly."""
    dims = ["AgeGroup", "Gender", "MaritalStatus", "EducationLabel", "EducationField"]
    return {
        dim: calculate_attrition_by_group(df, dim, sort_by_rate=(dim in {"MaritalStatus", "EducationField"}))
        for dim in dims
        if dim in df.columns
    }


def generate_analysis_bundle(df: pd.DataFrame) -> dict[str, object]:
    """Produce a comprehensive descriptive analytics bundle for reporting and dashboards."""
    return {
        "kpis": calculate_workforce_kpis(df),
        "department": analyze_department_attrition(df),
        "job_role": analyze_job_role_attrition(df),
        "overtime": analyze_overtime_attrition(df),
        "salary": analyze_salary_attrition(df),
        "tenure": analyze_tenure_attrition(df),
        "satisfaction": calculate_satisfaction_comparison(df),
        "demographics": analyze_demographics_attrition(df),
    }
