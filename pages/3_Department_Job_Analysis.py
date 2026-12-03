"""Page 3: Department & Job Role Analysis."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from app.components import (
    COLOR_PRIMARY,
    COLOR_TEAL,
    guard_empty_filter,
    make_attrition_bar_chart,
    render_ethics_footer,
    render_page_header,
    style_plotly_figure,
)
from app.data_service import get_processed_hr_data
from app.filters import render_sidebar_filters
from src.attrition_analysis import analyze_department_attrition, analyze_job_role_attrition
from src.hr_metrics import calculate_workforce_kpis

render_page_header(
    "Department & Job Role Analysis",
    "Headcount distribution, turnover rates, average compensation, tenure, and job satisfaction across departments and roles.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)

if guard_empty_filter(filtered_df):
    st.stop()

kpis = calculate_workforce_kpis(filtered_df)
dept_df = analyze_department_attrition(filtered_df)
role_df = analyze_job_role_attrition(filtered_df)

c1, c2 = st.columns(2)
with c1:
    fig_cnt = px.bar(
        dept_df.sort_values("total_employees", ascending=False),
        x="Department",
        y="total_employees",
        text="total_employees",
        title="Department Employee Headcount",
        labels={"total_employees": "Employee Count"},
        color_discrete_sequence=[COLOR_PRIMARY],
    )
    fig_cnt.update_traces(texttemplate="%{y:,}", textposition="outside")
    fig_cnt.update_yaxes(range=[0, max(float(dept_df["total_employees"].max()) * 1.18, 10)])
    st.plotly_chart(style_plotly_figure(fig_cnt, 370), use_container_width=True)

with c2:
    st.plotly_chart(
        make_attrition_bar_chart(
            dept_df,
            "Department",
            "Attrition Rate by Department (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=370,
        ),
        use_container_width=True,
    )

c3, c4, c5 = st.columns(3)
with c3:
    fig_sal = px.bar(
        dept_df.sort_values("avg_monthly_income", ascending=False),
        x="Department",
        y="avg_monthly_income",
        text="avg_monthly_income",
        title="Average Monthly Income by Department (USD)",
        labels={"avg_monthly_income": "Avg Monthly Income ($)"},
        color_discrete_sequence=[COLOR_TEAL],
    )
    fig_sal.update_traces(texttemplate="$%{y:,.0f}", textposition="outside")
    fig_sal.update_yaxes(range=[0, max(float(dept_df["avg_monthly_income"].max()) * 1.2, 1000)])
    st.plotly_chart(style_plotly_figure(fig_sal, 360), use_container_width=True)

with c4:
    fig_ten = px.bar(
        dept_df.sort_values("avg_years_at_company", ascending=False),
        x="Department",
        y="avg_years_at_company",
        text="avg_years_at_company",
        title="Average Company Tenure by Department (Years)",
        labels={"avg_years_at_company": "Avg Tenure (Years)"},
        color_discrete_sequence=["#6366F1"],
    )
    fig_ten.update_traces(texttemplate="%{y:.2f}", textposition="outside")
    fig_ten.update_yaxes(range=[0, max(float(dept_df["avg_years_at_company"].max()) * 1.22, 5)])
    st.plotly_chart(style_plotly_figure(fig_ten, 360), use_container_width=True)

with c5:
    fig_sat = px.bar(
        dept_df.sort_values("avg_job_satisfaction", ascending=False),
        x="Department",
        y="avg_job_satisfaction",
        text="avg_job_satisfaction",
        title="Average Job Satisfaction by Department (1–4)",
        labels={"avg_job_satisfaction": "Mean Job Satisfaction"},
        color_discrete_sequence=["#0284C7"],
    )
    fig_sat.update_traces(texttemplate="%{y:.2f}", textposition="outside")
    fig_sat.update_yaxes(range=[0, 4.0])
    st.plotly_chart(style_plotly_figure(fig_sat, 360), use_container_width=True)

st.markdown("### Role-Level Comparison")
r1, r2 = st.columns(2)
with r1:
    st.plotly_chart(
        make_attrition_bar_chart(
            role_df,
            "JobRole",
            "Attrition Rate by Job Role (%)",
            horizontal=True,
            overall_rate=kpis["attrition_rate_pct"],
            height=430,
        ),
        use_container_width=True,
    )

with r2:
    fig_bubble = px.scatter(
        role_df,
        x="avg_years_at_company",
        y="avg_monthly_income",
        size="total_employees",
        color="attrition_rate_pct",
        hover_name="JobRole",
        color_continuous_scale=["#2563EB", "#F59E0B", "#EF4444"],
        title="Job Role Positioning: Tenure vs Income (Bubble = Headcount)",
        labels={
            "avg_years_at_company": "Average Years at Company",
            "avg_monthly_income": "Average Monthly Income ($)",
            "attrition_rate_pct": "Attrition (%)",
        },
    )
    st.plotly_chart(style_plotly_figure(fig_bubble, 430), use_container_width=True)

st.markdown("#### Department & Job Role Summary Tables")
st.dataframe(dept_df, use_container_width=True, hide_index=True)
st.dataframe(role_df, use_container_width=True, hide_index=True)

render_ethics_footer()
