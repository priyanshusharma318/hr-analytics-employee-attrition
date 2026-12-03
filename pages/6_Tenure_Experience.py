"""Page 6: Tenure & Experience Analysis."""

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
from src.attrition_analysis import analyze_tenure_attrition
from src.hr_metrics import calculate_workforce_kpis

render_page_header(
    "Tenure & Career Experience Analysis",
    "Turnover patterns across company tenure, total career years, role tenure, promotion wait intervals, and age relationships.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)

if guard_empty_filter(filtered_df):
    st.stop()

kpis = calculate_workforce_kpis(filtered_df)
ten_dict = analyze_tenure_attrition(filtered_df)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Avg Years at Company", f"{kpis['avg_years_at_company']:.2f} yrs")
m2.metric("Avg Total Working Years", f"{kpis['avg_total_working_years']:.2f} yrs")
m3.metric("Avg Years in Current Role", f"{filtered_df['YearsInCurrentRole'].mean():.2f} yrs")
m4.metric("Avg Years Since Promotion", f"{filtered_df['YearsSinceLastPromotion'].mean():.2f} yrs")

c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        make_attrition_bar_chart(
            ten_dict["by_tenure_group"],
            "TenureGroup",
            "Attrition Rate by Company Tenure Group (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=390,
        ),
        use_container_width=True,
    )

with c2:
    st.plotly_chart(
        make_attrition_bar_chart(
            ten_dict["by_experience_category"],
            "ExperienceCategory",
            "Attrition Rate by Total Working Experience (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=390,
        ),
        use_container_width=True,
    )

c3, c4 = st.columns(2)
with c3:
    yac_df = (
        filtered_df.groupby("YearsAtCompany", observed=False)
        .agg(
            total_employees=("EmployeeNumber", "count"),
            employees_left=("AttritionFlag", "sum"),
            attrition_rate_pct=("AttritionFlag", lambda s: round(s.mean() * 100.0, 2)),
        )
        .reset_index()
    )
    fig_yac = px.bar(
        yac_df,
        x="YearsAtCompany",
        y="attrition_rate_pct",
        hover_data=["total_employees", "employees_left"],
        title="Attrition Rate by Exact Years at Company",
        labels={"YearsAtCompany": "Years at Company", "attrition_rate_pct": "Attrition Rate (%)"},
        color_discrete_sequence=[COLOR_LEFT],
    )
    st.plotly_chart(style_plotly_figure(fig_yac, 380), use_container_width=True)

with c4:
    twy_df = (
        filtered_df.groupby("TotalWorkingYears", observed=False)
        .agg(
            total_employees=("EmployeeNumber", "count"),
            employees_left=("AttritionFlag", "sum"),
            attrition_rate_pct=("AttritionFlag", lambda s: round(s.mean() * 100.0, 2)),
        )
        .reset_index()
    )
    fig_twy = px.bar(
        twy_df,
        x="TotalWorkingYears",
        y="attrition_rate_pct",
        hover_data=["total_employees", "employees_left"],
        title="Attrition Rate by Total Working Years",
        labels={"TotalWorkingYears": "Total Working Years", "attrition_rate_pct": "Attrition Rate (%)"},
        color_discrete_sequence=[COLOR_STAYED],
    )
    st.plotly_chart(style_plotly_figure(fig_twy, 380), use_container_width=True)

c5, c6 = st.columns(2)
with c5:
    fig_role_ten = px.histogram(
        filtered_df,
        x="YearsInCurrentRole",
        color="Attrition",
        barmode="group",
        title="Years in Current Role Distribution: Stayed vs Left",
        labels={"YearsInCurrentRole": "Years in Current Role", "count": "Employee Count"},
        color_discrete_map={"No": COLOR_STAYED, "Yes": COLOR_LEFT},
    )
    st.plotly_chart(style_plotly_figure(fig_role_ten, 380), use_container_width=True)

with c6:
    st.plotly_chart(
        make_attrition_bar_chart(
            ten_dict["by_promotion_wait"],
            "PromotionWaitCategory",
            "Attrition Rate by Years Since Last Promotion (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=380,
        ),
        use_container_width=True,
    )

fig_age_ten = px.scatter(
    filtered_df,
    x="Age",
    y="YearsAtCompany",
    color="Attrition",
    opacity=0.65,
    hover_data=["Department", "JobRole", "TotalWorkingYears"],
    title="Age vs Years at Company Relationship",
    labels={"Age": "Age (Years)", "YearsAtCompany": "Years at Company"},
    color_discrete_map={"No": COLOR_STAYED, "Yes": COLOR_LEFT},
)
st.plotly_chart(style_plotly_figure(fig_age_ten, 410), use_container_width=True)

render_ethics_footer()
