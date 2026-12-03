"""Page 4: Compensation & Overtime Analysis."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from app.components import (
    COLOR_LEFT,
    COLOR_STAYED,
    guard_empty_filter,
    make_attrition_bar_chart,
    render_ethics_footer,
    render_page_header,
    style_plotly_figure,
)
from app.data_service import get_processed_hr_data
from app.filters import render_sidebar_filters
from src.attrition_analysis import analyze_overtime_attrition, analyze_salary_attrition
from src.hr_metrics import calculate_workforce_kpis

render_page_header(
    "Compensation & Overtime Analysis",
    "Monthly income distributions, salary band turnover, overtime associations, and tenure-income relationships.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)

if guard_empty_filter(filtered_df):
    st.stop()

kpis = calculate_workforce_kpis(filtered_df)
sal_dict = analyze_salary_attrition(filtered_df)
ot_df = analyze_overtime_attrition(filtered_df)
status_sal = sal_dict["by_attrition_status"].set_index("Attrition")

stayed_avg = float(status_sal.loc["No", "mean_monthly_income"]) if "No" in status_sal.index else 0.0
left_avg = float(status_sal.loc["Yes", "mean_monthly_income"]) if "Yes" in status_sal.index else 0.0
stayed_med = float(status_sal.loc["No", "median_monthly_income"]) if "No" in status_sal.index else 0.0
left_med = float(status_sal.loc["Yes", "median_monthly_income"]) if "Yes" in status_sal.index else 0.0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Avg Income (Stayed)", f"${stayed_avg:,.0f}")
m2.metric("Avg Income (Left)", f"${left_avg:,.0f}", delta=f"${left_avg - stayed_avg:,.0f}")
m3.metric("Median Income (Stayed)", f"${stayed_med:,.0f}")
m4.metric("Median Income (Left)", f"${left_med:,.0f}", delta=f"${left_med - stayed_med:,.0f}")

c1, c2 = st.columns(2)
with c1:
    fig_hist = px.histogram(
        filtered_df,
        x="MonthlyIncome",
        color="Attrition",
        barmode="overlay",
        nbins=30,
        opacity=0.68,
        title="Monthly Income Distribution: Stayed vs Left",
        labels={"MonthlyIncome": "Monthly Income (USD)", "count": "Employee Count"},
        color_discrete_map={"No": COLOR_STAYED, "Yes": COLOR_LEFT},
    )
    st.plotly_chart(style_plotly_figure(fig_hist, 390), use_container_width=True)

with c2:
    st.plotly_chart(
        make_attrition_bar_chart(
            sal_dict["by_salary_band"],
            "SalaryBand",
            "Attrition Rate by Salary Band (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=390,
        ),
        use_container_width=True,
    )

c3, c4 = st.columns(2)
with c3:
    st.plotly_chart(
        make_attrition_bar_chart(
            ot_df,
            "OverTime",
            "Overtime vs Attrition Rate (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=380,
        ),
        use_container_width=True,
    )

with c4:
    ot_sb = (
        filtered_df.groupby(["SalaryBand", "OverTime"], observed=False)
        .agg(
            total_employees=("EmployeeNumber", "count"),
            attrition_rate_pct=("AttritionFlag", lambda s: round(s.mean() * 100.0, 2)),
        )
        .reset_index()
    )
    fig_otsb = px.bar(
        ot_sb,
        x="SalaryBand",
        y="attrition_rate_pct",
        color="OverTime",
        barmode="group",
        text="attrition_rate_pct",
        title="Attrition Rate by Salary Band & Overtime (%)",
        labels={"attrition_rate_pct": "Attrition Rate (%)"},
        color_discrete_map={"No": COLOR_STAYED, "Yes": COLOR_LEFT},
    )
    fig_otsb.update_traces(texttemplate="%{y:.1f}%", textposition="outside")
    fig_otsb.update_yaxes(range=[0, max(float(ot_sb["attrition_rate_pct"].max()) * 1.25, 25)])
    st.plotly_chart(style_plotly_figure(fig_otsb, 380), use_container_width=True)

c5, c6 = st.columns(2)
with c5:
    fig_box = px.box(
        filtered_df,
        x="MonthlyIncome",
        y="JobRole",
        color="Attrition",
        title="Monthly Income Distribution by Job Role & Attrition",
        labels={"MonthlyIncome": "Monthly Income (USD)", "JobRole": ""},
        color_discrete_map={"No": COLOR_STAYED, "Yes": COLOR_LEFT},
    )
    st.plotly_chart(style_plotly_figure(fig_box, 440), use_container_width=True)

with c6:
    fig_scatter = px.scatter(
        filtered_df,
        x="YearsAtCompany",
        y="MonthlyIncome",
        color="Attrition",
        opacity=0.65,
        hover_data=["JobRole", "Department", "OverTime"],
        title="Monthly Income vs Years at Company",
        labels={"YearsAtCompany": "Years at Company", "MonthlyIncome": "Monthly Income (USD)"},
        color_discrete_map={"No": COLOR_STAYED, "Yes": COLOR_LEFT},
    )
    st.plotly_chart(style_plotly_figure(fig_scatter, 440), use_container_width=True)

render_ethics_footer()
