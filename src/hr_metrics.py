"""Core HR Workforce KPIs, Attrition KPIs, Composition, and Satisfaction metrics."""

from __future__ import annotations

import pandas as pd

from config.settings import (
    AGE_LABELS,
    SALARY_LABELS,
    SATISFACTION_SCALE_COLUMNS,
    TENURE_LABELS,
)

CATEGORY_ORDERS: dict[str, list[str]] = {
    "AgeGroup": AGE_LABELS,
    "TenureGroup": TENURE_LABELS,
    "SalaryBand": SALARY_LABELS,
    "EducationLabel": ["Below College", "College", "Bachelor", "Master", "Doctor"],
}


def calculate_workforce_kpis(df: pd.DataFrame) -> dict[str, float | int]:
    """Calculate headline workforce and attrition KPIs from a filtered or full DataFrame."""
    total = int(len(df))
    if total == 0:
        return {
            "total_employees": 0,
            "employees_stayed": 0,
            "employees_left": 0,
            "attrition_rate_pct": 0.0,
            "retention_rate_pct": 0.0,
            "avg_age": 0.0,
            "avg_monthly_income": 0.0,
            "median_monthly_income": 0.0,
            "avg_years_at_company": 0.0,
            "avg_total_working_years": 0.0,
            "overtime_share_pct": 0.0,
        }

    left = int((df["Attrition"] == "Yes").sum())
    stayed = int((df["Attrition"] == "No").sum())
    attrition_rate = round((left / total) * 100.0, 2)
    retention_rate = round((stayed / total) * 100.0, 2)
    overtime_count = int((df["OverTime"] == "Yes").sum()) if "OverTime" in df.columns else 0

    return {
        "total_employees": total,
        "employees_stayed": stayed,
        "employees_left": left,
        "attrition_rate_pct": attrition_rate,
        "retention_rate_pct": retention_rate,
        "avg_age": round(float(df["Age"].mean()), 2),
        "avg_monthly_income": round(float(df["MonthlyIncome"].mean()), 2),
        "median_monthly_income": round(float(df["MonthlyIncome"].median()), 2),
        "avg_years_at_company": round(float(df["YearsAtCompany"].mean()), 2),
        "avg_total_working_years": round(float(df["TotalWorkingYears"].mean()), 2),
        "overtime_share_pct": round((overtime_count / total) * 100.0, 2),
    }


def calculate_attrition_by_group(
    df: pd.DataFrame,
    group_col: str,
    sort_by_rate: bool = False,
) -> pd.DataFrame:
    """Compute numerator, denominator, and attrition rate (%) grouped by a dimension."""
    columns = [
        group_col,
        "total_employees",
        "employees_left",
        "employees_stayed",
        "attrition_rate_pct",
        "workforce_share_pct",
    ]
    if df.empty or group_col not in df.columns:
        return pd.DataFrame(columns=columns)

    total_all = len(df)
    work = df.copy()
    work["_is_left"] = (work["Attrition"] == "Yes").astype(int)
    work["_is_stayed"] = (work["Attrition"] == "No").astype(int)

    grouped = (
        work.groupby(group_col, dropna=False, observed=False)
        .agg(
            total_employees=("EmployeeNumber", "count"),
            employees_left=("_is_left", "sum"),
            employees_stayed=("_is_stayed", "sum"),
        )
        .reset_index()
    )
    grouped["attrition_rate_pct"] = (
        (grouped["employees_left"] / grouped["total_employees"]) * 100.0
    ).round(2)
    grouped["workforce_share_pct"] = (
        (grouped["total_employees"] / total_all) * 100.0
    ).round(2)

    if sort_by_rate:
        grouped = grouped.sort_values(
            ["attrition_rate_pct", "total_employees"],
            ascending=[False, False],
        )
    elif group_col in CATEGORY_ORDERS:
        order = CATEGORY_ORDERS[group_col]
        cat_type = pd.CategoricalDtype(categories=order, ordered=True)
        grouped["_order"] = grouped[group_col].astype(cat_type)
        grouped = grouped.sort_values("_order").drop(columns="_order")
    else:
        grouped = grouped.sort_values("total_employees", ascending=False)

    return grouped.reset_index(drop=True)


def calculate_workforce_composition(
    df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """Return headcount and percentage share for a workforce attribute."""
    if df.empty or group_col not in df.columns:
        return pd.DataFrame(columns=[group_col, "employee_count", "share_pct"])

    counts = (
        df.groupby(group_col, dropna=False, observed=False)
        .agg(employee_count=("EmployeeNumber", "count"))
        .reset_index()
    )
    counts["share_pct"] = ((counts["employee_count"] / len(df)) * 100.0).round(2)

    if group_col in CATEGORY_ORDERS:
        order = CATEGORY_ORDERS[group_col]
        cat_type = pd.CategoricalDtype(categories=order, ordered=True)
        counts["_order"] = counts[group_col].astype(cat_type)
        counts = counts.sort_values("_order").drop(columns="_order")
    else:
        counts = counts.sort_values("employee_count", ascending=False)

    return counts.reset_index(drop=True)


def calculate_satisfaction_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Compare satisfaction and involvement scores between employees who stayed vs left."""
    cols = [c for c in SATISFACTION_SCALE_COLUMNS if c in df.columns]
    if df.empty or not cols:
        return pd.DataFrame(
            columns=[
                "metric",
                "overall_mean",
                "stayed_mean",
                "left_mean",
                "mean_diff_left_minus_stayed",
                "stayed_median",
                "left_median",
                "stayed_low_pct",
                "left_low_pct",
            ]
        )

    stayed_df = df[df["Attrition"] == "No"]
    left_df = df[df["Attrition"] == "Yes"]
    rows = []
    for metric in cols:
        s_mean = round(float(stayed_df[metric].mean()), 3) if not stayed_df.empty else 0.0
        l_mean = round(float(left_df[metric].mean()), 3) if not left_df.empty else 0.0
        s_med = round(float(stayed_df[metric].median()), 2) if not stayed_df.empty else 0.0
        l_med = round(float(left_df[metric].median()), 2) if not left_df.empty else 0.0
        s_low = round(float((stayed_df[metric] == 1).mean() * 100.0), 2) if not stayed_df.empty else 0.0
        l_low = round(float((left_df[metric] == 1).mean() * 100.0), 2) if not left_df.empty else 0.0
        rows.append(
            {
                "metric": metric,
                "overall_mean": round(float(df[metric].mean()), 3),
                "stayed_mean": s_mean,
                "left_mean": l_mean,
                "mean_diff_left_minus_stayed": round(l_mean - s_mean, 3),
                "stayed_median": s_med,
                "left_median": l_med,
                "stayed_low_pct": s_low,
                "left_low_pct": l_low,
            }
        )
    return pd.DataFrame(rows)
