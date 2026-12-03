"""Statistical analysis helpers: confidence intervals, chi-square tests, group comparisons, and correlations."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats

from config.settings import CONSTANT_COLUMNS


def wilson_confidence_interval(
    successes: int,
    trials: int,
    confidence: float = 0.95,
) -> tuple[float, float]:
    """Compute Wilson score confidence interval (in %) for a binomial proportion."""
    if trials <= 0:
        return (0.0, 0.0)
    z = float(stats.norm.ppf(1.0 - (1.0 - confidence) / 2.0))
    p = successes / trials
    denom = 1.0 + (z**2) / trials
    center = (p + (z**2) / (2.0 * trials)) / denom
    half_width = (z * math.sqrt((p * (1.0 - p) + (z**2) / (4.0 * trials)) / trials)) / denom
    lower = max(0.0, (center - half_width) * 100.0)
    upper = min(100.0, (center + half_width) * 100.0)
    return (round(lower, 2), round(upper, 2))


def compute_group_attrition_cis(
    df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """Compute attrition rate (%) with 95% Wilson confidence intervals per category."""
    if df.empty or group_col not in df.columns:
        return pd.DataFrame(
            columns=[
                group_col,
                "total_employees",
                "employees_left",
                "attrition_rate_pct",
                "ci_95_lower_pct",
                "ci_95_upper_pct",
            ]
        )

    rows = []
    for group_val, sub in df.groupby(group_col, dropna=False, observed=False):
        n = int(len(sub))
        k = int((sub["Attrition"] == "Yes").sum())
        rate = round((k / n) * 100.0, 2) if n > 0 else 0.0
        lo, hi = wilson_confidence_interval(k, n)
        rows.append(
            {
                group_col: group_val,
                "total_employees": n,
                "employees_left": k,
                "attrition_rate_pct": rate,
                "ci_95_lower_pct": lo,
                "ci_95_upper_pct": hi,
            }
        )
    return pd.DataFrame(rows).sort_values("attrition_rate_pct", ascending=False).reset_index(drop=True)


def chi_square_attrition_test(df: pd.DataFrame, feature_col: str) -> dict[str, object]:
    """Run Pearson Chi-square test of independence between a categorical column and Attrition."""
    if df.empty or feature_col not in df.columns or "Attrition" not in df.columns:
        return {
            "feature": feature_col,
            "chi2_statistic": np.nan,
            "p_value": np.nan,
            "dof": 0,
            "cramers_v": np.nan,
            "min_expected_freq": 0.0,
            "assumption_met": False,
            "n_observations": 0,
            "significant_at_0_05": False,
        }

    contingency = pd.crosstab(df[feature_col], df["Attrition"])
    if contingency.shape[0] < 2 or contingency.shape[1] < 2:
        return {
            "feature": feature_col,
            "chi2_statistic": np.nan,
            "p_value": np.nan,
            "dof": 0,
            "cramers_v": np.nan,
            "min_expected_freq": 0.0,
            "assumption_met": False,
            "n_observations": int(len(df)),
            "significant_at_0_05": False,
        }

    chi2, p_val, dof, expected = stats.chi2_contingency(contingency)
    n = int(contingency.to_numpy().sum())
    min_dim = min(contingency.shape[0] - 1, contingency.shape[1] - 1)
    cramers_v = math.sqrt(chi2 / (n * min_dim)) if n > 0 and min_dim > 0 else 0.0
    min_expected = float(expected.min())

    return {
        "feature": feature_col,
        "chi2_statistic": round(float(chi2), 4),
        "p_value": float(p_val),
        "dof": int(dof),
        "cramers_v": round(float(cramers_v), 4),
        "min_expected_freq": round(min_expected, 2),
        "assumption_met": bool(min_expected >= 5.0),
        "n_observations": n,
        "significant_at_0_05": bool(p_val < 0.05),
    }


def run_categorical_association_suite(
    df: pd.DataFrame,
    categorical_cols: list[str] | None = None,
) -> pd.DataFrame:
    """Run Chi-square association tests across key workforce categorical features."""
    cols = categorical_cols or [
        "OverTime",
        "Department",
        "JobRole",
        "MaritalStatus",
        "AgeGroup",
        "SalaryBand",
        "TenureGroup",
        "BusinessTravel",
        "EducationField",
        "EducationLabel",
        "Gender",
        "JobLevel",
        "StockOptionLevel",
    ]
    results = [chi_square_attrition_test(df, col) for col in cols if col in df.columns]
    res_df = pd.DataFrame(results)
    if not res_df.empty:
        res_df = res_df.sort_values("cramers_v", ascending=False, na_position="last").reset_index(drop=True)
    return res_df


def compare_numeric_by_attrition(
    df: pd.DataFrame,
    numeric_cols: list[str] | None = None,
) -> pd.DataFrame:
    """Compare numeric features between Left and Stayed using means, medians, Mann-Whitney U, and Cohen's d."""
    cols = numeric_cols or [
        "Age",
        "MonthlyIncome",
        "YearsAtCompany",
        "TotalWorkingYears",
        "YearsInCurrentRole",
        "YearsSinceLastPromotion",
        "YearsWithCurrManager",
        "DistanceFromHome",
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "RelationshipSatisfaction",
        "WorkLifeBalance",
        "JobInvolvement",
        "OverallSatisfactionScore",
    ]
    left = df[df["Attrition"] == "Yes"]
    stayed = df[df["Attrition"] == "No"]
    rows = []

    for col in cols:
        if col not in df.columns:
            continue
        s_vals = stayed[col].dropna().to_numpy(dtype=float)
        l_vals = left[col].dropna().to_numpy(dtype=float)
        if len(s_vals) < 2 or len(l_vals) < 2:
            continue

        u_stat, mw_p = stats.mannwhitneyu(l_vals, s_vals, alternative="two-sided")
        # Pooled SD for Cohen's d (Left - Stayed)
        s_var = np.var(s_vals, ddof=1)
        l_var = np.var(l_vals, ddof=1)
        pooled_sd = math.sqrt(((len(l_vals) - 1) * l_var + (len(s_vals) - 1) * s_var) / (len(l_vals) + len(s_vals) - 2))
        cohens_d = (float(np.mean(l_vals)) - float(np.mean(s_vals))) / pooled_sd if pooled_sd > 0 else 0.0

        rows.append(
            {
                "feature": col,
                "stayed_n": len(s_vals),
                "left_n": len(l_vals),
                "stayed_mean": round(float(np.mean(s_vals)), 2),
                "left_mean": round(float(np.mean(l_vals)), 2),
                "stayed_median": round(float(np.median(s_vals)), 2),
                "left_median": round(float(np.median(l_vals)), 2),
                "mean_diff_left_minus_stayed": round(float(np.mean(l_vals) - np.mean(s_vals)), 2),
                "mann_whitney_u": round(float(u_stat), 1),
                "p_value": float(mw_p),
                "cohens_d": round(float(cohens_d), 3),
                "significant_at_0_05": bool(mw_p < 0.05),
            }
        )

    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.reindex(out["cohens_d"].abs().sort_values(ascending=False).index).reset_index(drop=True)
    return out


def compute_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Compute Pearson correlation matrix on informative numeric columns (excluding constants and IDs)."""
    exclude = set(CONSTANT_COLUMNS) | {"EmployeeNumber", "IncomePerYearTenure"}
    numeric_cols = [
        col
        for col in df.select_dtypes(include="number").columns
        if col not in exclude and df[col].nunique(dropna=True) > 1
    ]
    if not numeric_cols:
        return pd.DataFrame()
    return df[numeric_cols].corr(method="pearson").round(3)
