"""Page 1: Executive HR Overview."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from app.components import (
    COLOR_LEFT,
    COLOR_PRIMARY,
    COLOR_STAYED,
    guard_empty_filter,
    make_attrition_bar_chart,
    render_ethics_footer,
    render_kpi_row,
    render_page_header,
    style_plotly_figure,
)
from app.data_service import get_processed_hr_data
from app.filters import render_sidebar_filters
from src.attrition_analysis import analyze_department_attrition, analyze_overtime_attrition
from src.hr_metrics import (
    calculate_attrition_by_group,
    calculate_workforce_composition,
    calculate_workforce_kpis,
)

render_page_header(
    "Executive HR Overview",
    "Descriptive workforce snapshot, headline attrition KPIs, and primary organizational patterns.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)

if guard_empty_filter(filtered_df):
    st.stop()

kpis = calculate_workforce_kpis(filtered_df)
render_kpi_row(kpis)

st.markdown("### Key Workforce & Attrition Visualizations")
col1, col2 = st.columns(2)

dept_df = analyze_department_attrition(filtered_df)
with col1:
    fig_dept_dist = px.bar(
        dept_df.sort_values("total_employees", ascending=False),
        x="Department",
        y=["employees_stayed", "employees_left"],
        title="Employee Distribution by Department (Stayed vs Left)",
        labels={"value": "Employee Count", "variable": "Attrition Status"},
        color_discrete_map={"employees_stayed": COLOR_STAYED, "employees_left": COLOR_LEFT},
        barmode="stack",
    )
    fig_dept_dist.for_each_trace(
        lambda t: t.update(name="Stayed (No)" if t.name == "employees_stayed" else "Left (Yes)")
    )
    st.plotly_chart(style_plotly_figure(fig_dept_dist, 390), use_container_width=True)

with col2:
    fig_dept_rate = make_attrition_bar_chart(
        dept_df,
        "Department",
        "Attrition Rate by Department (%)",
        overall_rate=kpis["attrition_rate_pct"],
        height=390,
    )
    st.plotly_chart(fig_dept_rate, use_container_width=True)

col3, col4 = st.columns(2)
age_df = calculate_attrition_by_group(filtered_df, "AgeGroup")
with col3:
    fig_age = make_attrition_bar_chart(
        age_df,
        "AgeGroup",
        "Attrition Rate by Age Group (%)",
        overall_rate=kpis["attrition_rate_pct"],
        height=380,
    )
    st.plotly_chart(fig_age, use_container_width=True)

ot_df = analyze_overtime_attrition(filtered_df)
with col4:
    fig_ot = make_attrition_bar_chart(
        ot_df,
        "OverTime",
        "Attrition Rate by Overtime Status (%)",
        overall_rate=kpis["attrition_rate_pct"],
        height=380,
    )
    st.plotly_chart(fig_ot, use_container_width=True)

st.markdown("### Workforce Composition Breakdown")
comp_col1, comp_col2 = st.columns(2)

with comp_col1:
    jl_comp = calculate_workforce_composition(filtered_df, "JobLevel")
    jl_comp["JobLevel"] = "Level " + jl_comp["JobLevel"].astype(str)
    fig_jl = px.bar(
        jl_comp,
        x="JobLevel",
        y="employee_count",
        text="share_pct",
        title="Workforce Composition by Job Level",
        labels={"employee_count": "Employee Count", "JobLevel": "Job Level"},
        color_discrete_sequence=[COLOR_PRIMARY],
    )
    fig_jl.update_traces(texttemplate="%{y:,} (%{text:.1f}%)", textposition="outside")
    fig_jl.update_yaxes(range=[0, max(float(jl_comp["employee_count"].max()) * 1.2, 10)])
    st.plotly_chart(style_plotly_figure(fig_jl, 360), use_container_width=True)

with comp_col2:
    sb_comp = calculate_workforce_composition(filtered_df, "SalaryBand")
    fig_sb = px.pie(
        sb_comp,
        names="SalaryBand",
        values="employee_count",
        hole=0.45,
        title="Workforce Share by Monthly Salary Band",
    )
    fig_sb.update_traces(textinfo="label+percent")
    st.plotly_chart(style_plotly_figure(fig_sb, 360), use_container_width=True)

# Dynamic data-driven executive summary
st.markdown("### Executive Summary (Calculated from Active Selection)")
top_dept = dept_df.sort_values("attrition_rate_pct", ascending=False).iloc[0]
ot_yes_row = ot_df[ot_df["OverTime"] == "Yes"]
ot_no_row = ot_df[ot_df["OverTime"] == "No"]
top_age = age_df.sort_values("attrition_rate_pct", ascending=False).iloc[0]

summary_bullets = [
    (
        f"- **Overall Turnover:** **{kpis['employees_left']:,}** of **{kpis['total_employees']:,}** employee records "
        f"left (**{kpis['attrition_rate_pct']:.2f}%** attrition; **{kpis['retention_rate_pct']:.2f}%** stayed)."
    ),
    (
        f"- **Highest-Attrition Department:** **{top_dept['Department']}** at **{top_dept['attrition_rate_pct']:.2f}%** "
        f"({int(top_dept['employees_left'])}/{int(top_dept['total_employees'])} records)."
    ),
    (
        f"- **Highest-Attrition Age Group:** **{top_age['AgeGroup']}** at **{top_age['attrition_rate_pct']:.2f}%** "
        f"({int(top_age['employees_left'])}/{int(top_age['total_employees'])} records)."
    ),
]
if not ot_yes_row.empty and not ot_no_row.empty:
    y_r = ot_yes_row.iloc[0]
    n_r = ot_no_row.iloc[0]
    diff_pp = y_r["attrition_rate_pct"] - n_r["attrition_rate_pct"]
    summary_bullets.append(
        f"- **Overtime Association:** Staff working overtime exhibit **{y_r['attrition_rate_pct']:.2f}%** attrition "
        f"({int(y_r['employees_left'])}/{int(y_r['total_employees'])}) vs **{n_r['attrition_rate_pct']:.2f}%** "
        f"({int(n_r['employees_left'])}/{int(n_r['total_employees'])}) without overtime (**{diff_pp:+.2f} pp**)."
    )

st.markdown("\n".join(summary_bullets))
render_ethics_footer()
