"""Generate static Matplotlib figures, markdown analytical reports, and Power BI CSV exports."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config.settings import (
    DATASET_DISCLAIMER,
    DATASET_LICENSE,
    DATASET_NAME,
    DATASET_SOURCE,
    FIGURES_DIR,
    POWERBI_DIR,
    REPORTS_DIR,
    SMALL_GROUP_THRESHOLD,
)
from src.attrition_analysis import (
    analyze_demographics_attrition,
    analyze_department_attrition,
    analyze_job_role_attrition,
    analyze_overtime_attrition,
    analyze_salary_attrition,
    analyze_tenure_attrition,
)
from src.hr_metrics import (
    calculate_attrition_by_group,
    calculate_satisfaction_comparison,
    calculate_workforce_kpis,
)
from src.statistical_analysis import (
    compare_numeric_by_attrition,
    compute_correlation_matrix,
    compute_group_attrition_cis,
    run_categorical_association_suite,
)

logger = logging.getLogger(__name__)

PALETTE = {
    "primary": "#1E3A8A",
    "accent": "#DC2626",
    "stayed": "#2563EB",
    "left": "#EF4444",
    "neutral": "#64748B",
    "teal": "#0D9488",
    "amber": "#D97706",
}


def _configure_matplotlib() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CBD5E1",
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.alpha": 0.7,
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
        }
    )


def _save_fig(fig: plt.Figure, out_path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out_path


def generate_all_figures(
    df: pd.DataFrame,
    figures_dir: Path | str | None = None,
) -> list[Path]:
    """Generate the 10 portfolio-grade Matplotlib figures from real processed data."""
    _configure_matplotlib()
    out_dir = Path(figures_dir) if figures_dir is not None else FIGURES_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    overall_rate = (df["Attrition"] == "Yes").mean() * 100.0

    # 1. Department attrition chart
    dept_df = analyze_department_attrition(df).sort_values("attrition_rate_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.barh(dept_df["Department"], dept_df["attrition_rate_pct"], color=PALETTE["primary"])
    ax.axvline(overall_rate, color=PALETTE["accent"], linestyle="--", linewidth=1.4, label=f"Overall ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, dept_df.iterrows()):
        ax.text(
            bar.get_width() + 0.4,
            bar.get_y() + bar.get_height() / 2,
            f"{row['attrition_rate_pct']:.1f}% ({int(row['employees_left'])}/{int(row['total_employees'])})",
            va="center",
            fontsize=9,
        )
    ax.set_xlim(0, max(dept_df["attrition_rate_pct"].max() * 1.32, 25))
    ax.set_xlabel("Attrition Rate (%)")
    ax.set_title("Employee Attrition Rate by Department")
    ax.legend(loc="lower right")
    saved.append(_save_fig(fig, out_dir / "department_attrition.png"))

    # 2. Job role attrition chart
    role_df = analyze_job_role_attrition(df).sort_values("attrition_rate_pct", ascending=True)
    colors = [PALETTE["left"] if r >= overall_rate else PALETTE["stayed"] for r in role_df["attrition_rate_pct"]]
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    bars = ax.barh(role_df["JobRole"], role_df["attrition_rate_pct"], color=colors)
    ax.axvline(overall_rate, color="#0F172A", linestyle="--", linewidth=1.3, label=f"Overall ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, role_df.iterrows()):
        ax.text(
            bar.get_width() + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{row['attrition_rate_pct']:.1f}% (n={int(row['total_employees'])})",
            va="center",
            fontsize=9,
        )
    ax.set_xlim(0, max(role_df["attrition_rate_pct"].max() * 1.28, 45))
    ax.set_xlabel("Attrition Rate (%)")
    ax.set_title("Attrition Rate by Job Role (with Sample Sizes)")
    ax.legend(loc="lower right")
    saved.append(_save_fig(fig, out_dir / "job_role_attrition.png"))

    # 3. Age distribution
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bins = range(18, 63, 3)
    ax.hist(
        [df.loc[df["Attrition"] == "No", "Age"], df.loc[df["Attrition"] == "Yes", "Age"]],
        bins=bins,
        stacked=True,
        color=[PALETTE["stayed"], PALETTE["left"]],
        label=["Stayed (No)", "Left (Yes)"],
        edgecolor="white",
    )
    ax.set_xlabel("Age (Years)")
    ax.set_ylabel("Employee Count")
    ax.set_title("Workforce Age Distribution by Attrition Status")
    ax.legend()
    saved.append(_save_fig(fig, out_dir / "age_distribution.png"))

    # 4. Salary distribution
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.5))
    stayed_inc = df.loc[df["Attrition"] == "No", "MonthlyIncome"]
    left_inc = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"]
    axes[0].hist(
        [stayed_inc, left_inc],
        bins=20,
        color=[PALETTE["stayed"], PALETTE["left"]],
        label=["Stayed (No)", "Left (Yes)"],
        alpha=0.85,
        edgecolor="white",
    )
    axes[0].set_xlabel("Monthly Income (USD)")
    axes[0].set_ylabel("Employee Count")
    axes[0].set_title("Monthly Income Distribution")
    axes[0].legend()

    bp = axes[1].boxplot(
        [stayed_inc, left_inc],
        tick_labels=["Stayed (No)", "Left (Yes)"],
        patch_artist=True,
    )
    for patch, color in zip(bp["boxes"], [PALETTE["stayed"], PALETTE["left"]]):
        patch.set_facecolor(color)
        patch.set_alpha(0.75)
    axes[1].set_ylabel("Monthly Income (USD)")
    axes[1].set_title("Monthly Income Comparison: Stayed vs Left")
    saved.append(_save_fig(fig, out_dir / "salary_distribution.png"))

    # 5. Overtime comparison
    ot_df = analyze_overtime_attrition(df)
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ot_colors = [PALETTE["left"] if x == "Yes" else PALETTE["stayed"] for x in ot_df["OverTime"]]
    bars = ax.bar(ot_df["OverTime"], ot_df["attrition_rate_pct"], color=ot_colors, width=0.5)
    for bar, (_, row) in zip(bars, ot_df.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.7,
            f"{row['attrition_rate_pct']:.1f}%\n({int(row['employees_left'])}/{int(row['total_employees'])})",
            ha="center",
            fontsize=9.5,
        )
    ax.set_ylim(0, max(ot_df["attrition_rate_pct"].max() * 1.28, 35))
    ax.set_xlabel("Overtime Status")
    ax.set_ylabel("Attrition Rate (%)")
    ax.set_title("Attrition Rate by Overtime Status")
    saved.append(_save_fig(fig, out_dir / "overtime_comparison.png"))

    # 6. Satisfaction comparison
    sat_df = calculate_satisfaction_comparison(df)
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    x = np.arange(len(sat_df))
    w = 0.35
    ax.bar(x - w / 2, sat_df["stayed_mean"], width=w, label="Stayed (No)", color=PALETTE["stayed"])
    ax.bar(x + w / 2, sat_df["left_mean"], width=w, label="Left (Yes)", color=PALETTE["left"])
    ax.set_xticks(x)
    ax.set_xticklabels(sat_df["metric"], rotation=15, ha="right")
    ax.set_ylim(0, 4.0)
    ax.set_ylabel("Mean Score (1–4 Scale)")
    ax.set_title("Mean Satisfaction & Involvement Scores: Stayed vs Left")
    ax.legend()
    saved.append(_save_fig(fig, out_dir / "satisfaction_comparison.png"))

    # 7. Tenure analysis
    ten_df = calculate_attrition_by_group(df, "TenureGroup", sort_by_rate=False)
    fig, ax1 = plt.subplots(figsize=(9.0, 4.6))
    bars = ax1.bar(ten_df["TenureGroup"], ten_df["total_employees"], color="#CBD5E1", label="Total Employees")
    ax1.set_ylabel("Total Employees", color="#334155")
    ax1.set_title("Attrition Rate & Headcount by Company Tenure Group")
    ax1.tick_params(axis="x", rotation=15)

    ax2 = ax1.twinx()
    ax2.plot(
        ten_df["TenureGroup"],
        ten_df["attrition_rate_pct"],
        color=PALETTE["left"],
        marker="o",
        linewidth=2.2,
        label="Attrition Rate (%)",
    )
    ax2.set_ylabel("Attrition Rate (%)", color=PALETTE["left"])
    ax2.grid(False)
    for idx, row in ten_df.iterrows():
        ax2.text(
            idx,
            row["attrition_rate_pct"] + 1.0,
            f"{row['attrition_rate_pct']:.1f}%",
            ha="center",
            color=PALETTE["left"],
            fontsize=9,
            fontweight="bold",
        )
    saved.append(_save_fig(fig, out_dir / "tenure_analysis.png"))

    # 8. Correlation heatmap
    corr_cols = [
        "AttritionFlag",
        "OverTimeFlag",
        "Age",
        "MonthlyIncome",
        "JobLevel",
        "TotalWorkingYears",
        "YearsAtCompany",
        "YearsInCurrentRole",
        "YearsWithCurrManager",
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "WorkLifeBalance",
        "DistanceFromHome",
    ]
    available_corr = [c for c in corr_cols if c in df.columns]
    corr = compute_correlation_matrix(df[available_corr])
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    im = ax.imshow(corr.values, cmap="coolwarm", vmin=-1.0, vmax=1.0)
    ax.set_xticks(np.arange(len(corr.columns)))
    ax.set_yticks(np.arange(len(corr.index)))
    ax.set_xticklabels(corr.columns, rotation=40, ha="right", fontsize=8.5)
    ax.set_yticklabels(corr.index, fontsize=8.5)
    ax.set_title("Pearson Correlation Matrix (Informative Numerical Features)\nNote: Correlation does not imply causation")
    for i in range(len(corr.index)):
        for j in range(len(corr.columns)):
            val = corr.iloc[i, j]
            txt_color = "white" if abs(val) > 0.55 else "#0F172A"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color=txt_color, fontsize=7.5)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    saved.append(_save_fig(fig, out_dir / "correlation_heatmap.png"))

    # 9. Department workforce composition
    comp_df = analyze_department_attrition(df).sort_values("total_employees", ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.bar(comp_df["Department"], comp_df["employees_stayed"], label="Stayed (No)", color=PALETTE["stayed"], width=0.55)
    ax.bar(
        comp_df["Department"],
        comp_df["employees_left"],
        bottom=comp_df["employees_stayed"],
        label="Left (Yes)",
        color=PALETTE["left"],
        width=0.55,
    )
    for idx, row in enumerate(comp_df.itertuples()):
        ax.text(
            idx,
            row.total_employees + 15,
            f"n={row.total_employees}\n({row.workforce_share_pct:.1f}%)",
            ha="center",
            fontsize=9,
        )
    ax.set_ylim(0, comp_df["total_employees"].max() * 1.18)
    ax.set_ylabel("Employee Headcount")
    ax.set_title("Department Workforce Composition (Stayed vs Left)")
    ax.legend()
    saved.append(_save_fig(fig, out_dir / "department_workforce_composition.png"))

    # 10. Salary band comparison
    sb_df = calculate_attrition_by_group(df, "SalaryBand", sort_by_rate=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    bars = ax.bar(sb_df["SalaryBand"], sb_df["attrition_rate_pct"], color=PALETTE["teal"], width=0.55)
    ax.axhline(overall_rate, color=PALETTE["accent"], linestyle="--", linewidth=1.3, label=f"Overall ({overall_rate:.1f}%)")
    for bar, (_, row) in zip(bars, sb_df.iterrows()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{row['attrition_rate_pct']:.1f}%\n({int(row['employees_left'])}/{int(row['total_employees'])})",
            ha="center",
            fontsize=9,
        )
    ax.set_ylim(0, max(sb_df["attrition_rate_pct"].max() * 1.28, 35))
    ax.set_xlabel("Monthly Income Salary Band")
    ax.set_ylabel("Attrition Rate (%)")
    ax.set_title("Attrition Rate Across Monthly Salary Bands")
    ax.legend()
    saved.append(_save_fig(fig, out_dir / "salary_band_comparison.png"))

    logger.info("Generated %d static Matplotlib figures in %s", len(saved), out_dir)
    return saved


def _df_to_markdown_table(df: pd.DataFrame) -> str:
    """Format a DataFrame as a clean GitHub-flavored Markdown table without extra deps."""
    if df.empty:
        return "_No records available._"
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in df.iterrows():
        cells = []
        for val in row:
            if isinstance(val, float):
                cells.append(f"{val:,.4g}" if abs(val) < 0.01 and val != 0 else f"{val:,.2f}")
            else:
                cells.append(str(val))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def generate_markdown_reports(
    df: pd.DataFrame,
    sql_results: dict[str, dict[str, object]],
    reports_dir: Path | str | None = None,
) -> list[Path]:
    """Generate executive_summary.md, attrition_analysis.md, and sql_analysis_summary.md."""
    out_dir = Path(reports_dir) if reports_dir is not None else REPORTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    kpis = calculate_workforce_kpis(df)
    dept_df = analyze_department_attrition(df)
    role_df = analyze_job_role_attrition(df)
    ot_df = analyze_overtime_attrition(df)
    sat_df = calculate_satisfaction_comparison(df)
    sal_dict = analyze_salary_attrition(df)
    ten_dict = analyze_tenure_attrition(df)
    demo_dict = analyze_demographics_attrition(df)
    chi_df = run_categorical_association_suite(df)
    num_comp_df = compare_numeric_by_attrition(df)
    ot_cis = compute_group_attrition_cis(df, "OverTime")

    top_dept = dept_df.iloc[0]
    top_role = role_df.iloc[0]
    ot_yes = ot_df[ot_df["OverTime"] == "Yes"].iloc[0]
    ot_no = ot_df[ot_df["OverTime"] == "No"].iloc[0]
    ot_gap_pp = round(float(ot_yes["attrition_rate_pct"] - ot_no["attrition_rate_pct"]), 2)
    low_band = sal_dict["by_salary_band"].iloc[0]
    high_band = sal_dict["by_salary_band"].iloc[-1]
    new_hire_ten = ten_dict["by_tenure_group"].iloc[0]

    # 1. Executive Summary
    exec_lines = [
        "# Executive HR Analytics & Attrition Summary",
        "",
        f"- **Generated:** {timestamp}",
        f"- **Dataset:** {DATASET_NAME}",
        f"- **Source:** {DATASET_SOURCE}",
        f"- **License:** {DATASET_LICENSE}",
        "",
        f"> **Analytical Scope & Ethics Notice:** {DATASET_DISCLAIMER}",
        "",
        "## 1. Headline Workforce KPIs (Historical Snapshot)",
        f"- **Total Employee Records:** {kpis['total_employees']:,}",
        f"- **Employees Stayed (`Attrition = No`):** {kpis['employees_stayed']:,} ({kpis['retention_rate_pct']:.2f}%)",
        f"- **Employees Left (`Attrition = Yes`):** {kpis['employees_left']:,} ({kpis['attrition_rate_pct']:.2f}%)",
        f"- **Average Age:** {kpis['avg_age']:.2f} years",
        f"- **Average Monthly Income:** \\${kpis['avg_monthly_income']:,.2f} (Median: \\${kpis['median_monthly_income']:,.2f})",
        f"- **Average Company Tenure:** {kpis['avg_years_at_company']:.2f} years",
        f"- **Average Total Experience:** {kpis['avg_total_working_years']:.2f} years",
        "",
        "## 2. Primary Descriptive Findings (Associations, Not Causal Proof)",
        (
            f"1. **Overtime Association:** Employees working overtime show an attrition rate of "
            f"**{ot_yes['attrition_rate_pct']:.2f}%** ({int(ot_yes['employees_left'])}/{int(ot_yes['total_employees'])}) "
            f"versus **{ot_no['attrition_rate_pct']:.2f}%** ({int(ot_no['employees_left'])}/{int(ot_no['total_employees'])}) "
            f"among non-overtime staff — a **{ot_gap_pp:.2f} percentage-point** difference."
        ),
        (
            f"2. **Department Concentration:** **{top_dept['Department']}** records the highest department attrition rate at "
            f"**{top_dept['attrition_rate_pct']:.2f}%** ({int(top_dept['employees_left'])}/{int(top_dept['total_employees'])})."
        ),
        (
            f"3. **Job Role Concentration:** **{top_role['JobRole']}** has the highest role-level attrition rate at "
            f"**{top_role['attrition_rate_pct']:.2f}%** ({int(top_role['employees_left'])}/{int(top_role['total_employees'])})."
        ),
        (
            f"4. **Compensation Tier Pattern:** The **{low_band['SalaryBand']}** salary band (< \\$3,000/month) exhibits "
            f"**{low_band['attrition_rate_pct']:.2f}%** attrition ({int(low_band['employees_left'])}/{int(low_band['total_employees'])}) "
            f"compared with **{high_band['attrition_rate_pct']:.2f}%** ({int(high_band['employees_left'])}/{int(high_band['total_employees'])}) "
            f"in the **{high_band['SalaryBand']}** band (≥ \\$9,000/month)."
        ),
        (
            f"5. **Early-Tenure Turnover:** Employees with **{new_hire_ten['TenureGroup']}** tenure exhibit "
            f"**{new_hire_ten['attrition_rate_pct']:.2f}%** attrition ({int(new_hire_ten['employees_left'])}/{int(new_hire_ten['total_employees'])})."
        ),
        "",
        "## 3. Recommended Areas for Qualitative HR Investigation",
        "- Audit workload allocation and overtime scheduling in **Sales** and **Laboratory Technician / Sales Representative** roles.",
        "- Review first-year onboarding, role clarity, and manager check-ins for employees under 2 years of tenure.",
        "- Benchmark early-career compensation bands and career progression paths for entry-level roles.",
        "- Conduct structured exit interviews and stay surveys focusing on job satisfaction and environment satisfaction.",
        "",
        "## 4. Department Summary Table",
        _df_to_markdown_table(dept_df),
    ]
    exec_path = out_dir / "executive_summary.md"
    exec_path.write_text("\n".join(exec_lines) + "\n", encoding="utf-8")

    # 2. Detailed Attrition & Statistical Analysis Report
    attr_lines = [
        "# Detailed Attrition & Statistical Analysis Report",
        "",
        f"- **Generated:** {timestamp}",
        f"- **Sample Size:** {len(df):,} records",
        "",
        "## 1. Statistical Methodology & Limitations",
        "- **Study Design:** Observational, cross-sectional benchmark dataset (`n = 1,470`).",
        "- **Causation Caveat:** Statistical tests measure association (`Chi-square`, `Cramér's V`, `Mann-Whitney U`, `Cohen's d`, `Pearson r`), **not causation**.",
        f"- **Small Group Threshold:** Job roles or segments with fewer than `{SMALL_GROUP_THRESHOLD}` employees are flagged to prevent over-interpreting noisy percentages.",
        "- **Chi-Square Assumption:** Expected cell count ≥ 5 in all contingency table cells is explicitly checked and reported.",
        "",
        "## 2. Job Role Attrition Ranking (with Sample Sizes)",
        _df_to_markdown_table(role_df),
        "",
        "## 3. Overtime Attrition with 95% Wilson Confidence Intervals",
        _df_to_markdown_table(ot_cis),
        "",
        "## 4. Salary Band & Income Comparison",
        _df_to_markdown_table(sal_dict["by_salary_band"]),
        "",
        _df_to_markdown_table(sal_dict["by_attrition_status"]),
        "",
        "## 5. Tenure & Experience Breakdown",
        _df_to_markdown_table(ten_dict["by_tenure_group"]),
        "",
        "## 6. Satisfaction & Involvement: Stayed vs Left",
        _df_to_markdown_table(sat_df),
        "",
        "## 7. Demographic Aggregations (Age Group & Marital Status)",
        _df_to_markdown_table(demo_dict["AgeGroup"]),
        "",
        _df_to_markdown_table(demo_dict["MaritalStatus"]),
        "",
        "## 8. Chi-Square Tests of Independence vs Attrition",
        _df_to_markdown_table(chi_df),
        "",
        "## 9. Non-Parametric Numeric Comparisons (Mann-Whitney U & Cohen's d)",
        _df_to_markdown_table(num_comp_df),
    ]
    attr_path = out_dir / "attrition_analysis.md"
    attr_path.write_text("\n".join(attr_lines) + "\n", encoding="utf-8")

    # 3. SQL Analysis Summary
    sql_lines = [
        "# SQL Database & Analytical Query Summary",
        "",
        f"- **Generated:** {timestamp}",
        f"- **Queries Executed:** {len(sql_results)}",
        "- **Relational Schema:** `dim_employee`, `dim_department`, `dim_job`, `dim_compensation`, `fact_employee_snapshot` + 3 analytical views (`vw_employee_analytics`, `vw_department_attrition`, `vw_job_role_attrition`).",
        "",
    ]
    for key, item in sql_results.items():
        df_res: pd.DataFrame = item["data"]  # type: ignore[assignment]
        sql_lines.extend(
            [
                f"## Query {item['number']}: {item['title']}",
                f"- **Rows returned:** {len(df_res)}",
                "",
                _df_to_markdown_table(df_res.head(15)),
                "",
            ]
        )

    sql_path = out_dir / "sql_analysis_summary.md"
    sql_path.write_text("\n".join(sql_lines) + "\n", encoding="utf-8")

    logger.info("Generated markdown reports: %s, %s, %s", exec_path, attr_path, sql_path)
    return [exec_path, attr_path, sql_path]


def export_powerbi_datasets(
    df: pd.DataFrame,
    powerbi_dir: Path | str | None = None,
) -> list[Path]:
    """Export star-schema dimension/fact tables and aggregated summaries for Power BI."""
    out_dir = Path(powerbi_dir) if powerbi_dir is not None else POWERBI_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    dept_dim = (
        pd.DataFrame({"DepartmentName": sorted(df["Department"].unique())})
        .reset_index(drop=True)
    )
    dept_dim["DepartmentID"] = dept_dim.index + 1
    dept_dim = dept_dim[["DepartmentID", "DepartmentName"]]

    job_dim = (
        df[["JobRole", "JobLevel"]]
        .drop_duplicates()
        .sort_values(["JobRole", "JobLevel"])
        .reset_index(drop=True)
    )
    job_dim["JobID"] = job_dim.index + 1
    job_dim = job_dim[["JobID", "JobRole", "JobLevel"]]

    emp_dim = df[
        [
            "EmployeeNumber",
            "Age",
            "AgeGroup",
            "Gender",
            "MaritalStatus",
            "Education",
            "EducationLabel",
            "EducationField",
            "DistanceFromHome",
            "NumCompaniesWorked",
            "TotalWorkingYears",
            "ExperienceCategory",
        ]
    ].copy()

    comp_dim = df[
        [
            "EmployeeNumber",
            "MonthlyIncome",
            "SalaryBand",
            "DailyRate",
            "HourlyRate",
            "MonthlyRate",
            "PercentSalaryHike",
            "StockOptionLevel",
            "IncomePerYearTenure",
        ]
    ].copy()

    fact_merged = df.merge(
        dept_dim, left_on="Department", right_on="DepartmentName", how="left"
    ).merge(job_dim, on=["JobRole", "JobLevel"], how="left")

    fact_df = fact_merged[
        [
            "EmployeeNumber",
            "DepartmentID",
            "JobID",
            "Attrition",
            "AttritionFlag",
            "OverTime",
            "OverTimeFlag",
            "BusinessTravel",
            "YearsAtCompany",
            "TenureGroup",
            "YearsInCurrentRole",
            "YearsSinceLastPromotion",
            "YearsWithCurrManager",
            "TrainingTimesLastYear",
            "JobSatisfaction",
            "EnvironmentSatisfaction",
            "RelationshipSatisfaction",
            "WorkLifeBalance",
            "JobInvolvement",
            "PerformanceRating",
            "OverallSatisfactionScore",
        ]
    ].copy()

    attrition_summary = pd.concat(
        [
            calculate_attrition_by_group(df, "OverTime").assign(Dimension="OverTime").rename(columns={"OverTime": "Category"}),
            calculate_attrition_by_group(df, "SalaryBand").assign(Dimension="SalaryBand").rename(columns={"SalaryBand": "Category"}),
            calculate_attrition_by_group(df, "AgeGroup").assign(Dimension="AgeGroup").rename(columns={"AgeGroup": "Category"}),
            calculate_attrition_by_group(df, "TenureGroup").assign(Dimension="TenureGroup").rename(columns={"TenureGroup": "Category"}),
            calculate_attrition_by_group(df, "MaritalStatus").assign(Dimension="MaritalStatus").rename(columns={"MaritalStatus": "Category"}),
        ],
        ignore_index=True,
    )[["Dimension", "Category", "total_employees", "employees_left", "employees_stayed", "attrition_rate_pct", "workforce_share_pct"]]

    dept_summary = analyze_department_attrition(df)
    role_summary = analyze_job_role_attrition(df)
    sat_summary = calculate_satisfaction_comparison(df)
    workforce_summary = pd.DataFrame([calculate_workforce_kpis(df)])

    exports = {
        "employee_dimension.csv": emp_dim,
        "department_dimension.csv": dept_dim,
        "job_dimension.csv": job_dim,
        "compensation_dimension.csv": comp_dim,
        "employee_snapshot_fact.csv": fact_df,
        "attrition_summary.csv": attrition_summary,
        "department_summary.csv": dept_summary,
        "job_role_summary.csv": role_summary,
        "satisfaction_summary.csv": sat_summary,
        "workforce_summary.csv": workforce_summary,
    }

    paths: list[Path] = []
    for filename, table_df in exports.items():
        path = out_dir / filename
        table_df.to_csv(path, index=False)
        paths.append(path)

    logger.info("Exported %d Power BI CSV datasets to %s", len(paths), out_dir)
    return paths
