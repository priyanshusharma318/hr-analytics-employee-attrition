"""Page 7: Workforce Demographics (Aggregated Responsible Auditing)."""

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
from src.hr_metrics import (
    calculate_attrition_by_group,
    calculate_workforce_composition,
    calculate_workforce_kpis,
)

render_page_header(
    "Workforce Demographics",
    "Aggregated demographic composition for responsible workforce auditing — never for individual employment decisions.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)

if guard_empty_filter(filtered_df):
    st.stop()

kpis = calculate_workforce_kpis(filtered_df)

st.markdown(
    '<div class="hr-caution"><strong>Responsible Auditing Standard:</strong> Demographic metrics below are '
    "strictly aggregated to evaluate workforce representation and group-level retention patterns. "
    "They must not be used to score, screen, or profile individual employees.</div>",
    unsafe_allow_html=True,
)

c1, c2 = st.columns(2)
with c1:
    fig_age_hist = px.histogram(
        filtered_df,
        x="Age",
        color="Attrition",
        nbins=22,
        barmode="stack",
        title="Age Distribution by Attrition Status",
        labels={"Age": "Age (Years)", "count": "Employee Count"},
        color_discrete_map={"No": COLOR_STAYED, "Yes": COLOR_LEFT},
    )
    st.plotly_chart(style_plotly_figure(fig_age_hist, 380), use_container_width=True)

with c2:
    gender_df = calculate_attrition_by_group(filtered_df, "Gender", sort_by_rate=False)
    fig_gender = px.bar(
        gender_df,
        x="Gender",
        y=["employees_stayed", "employees_left"],
        barmode="stack",
        title="Gender Distribution & Attrition Breakdown",
        labels={"value": "Employee Count", "variable": "Status"},
        color_discrete_map={"employees_stayed": COLOR_STAYED, "employees_left": COLOR_LEFT},
    )
    fig_gender.for_each_trace(
        lambda t: t.update(name="Stayed (No)" if t.name == "employees_stayed" else "Left (Yes)")
    )
    st.plotly_chart(style_plotly_figure(fig_gender, 380), use_container_width=True)

c3, c4 = st.columns(2)
with c3:
    marital_df = calculate_attrition_by_group(filtered_df, "MaritalStatus", sort_by_rate=True)
    st.plotly_chart(
        make_attrition_bar_chart(
            marital_df,
            "MaritalStatus",
            "Attrition Rate by Marital Status (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=370,
        ),
        use_container_width=True,
    )

with c4:
    edu_df = calculate_attrition_by_group(filtered_df, "EducationLabel", sort_by_rate=False)
    st.plotly_chart(
        make_attrition_bar_chart(
            edu_df,
            "EducationLabel",
            "Attrition Rate by Education Level (%)",
            overall_rate=kpis["attrition_rate_pct"],
            height=370,
        ),
        use_container_width=True,
    )

c5, c6 = st.columns(2)
with c5:
    ef_df = calculate_workforce_composition(filtered_df, "EducationField")
    fig_ef = px.bar(
        ef_df,
        x="employee_count",
        y="EducationField",
        orientation="h",
        text="share_pct",
        title="Workforce Composition by Education Field",
        labels={"employee_count": "Employee Count", "EducationField": ""},
        color_discrete_sequence=[COLOR_STAYED],
    )
    fig_ef.update_traces(texttemplate="%{x:,} (%{text:.1f}%)", textposition="outside")
    fig_ef.update_xaxes(range=[0, max(float(ef_df["employee_count"].max()) * 1.25, 10)])
    st.plotly_chart(style_plotly_figure(fig_ef, 380), use_container_width=True)

with c6:
    dept_comp = calculate_workforce_composition(filtered_df, "Department")
    fig_dept = px.pie(
        dept_comp,
        names="Department",
        values="employee_count",
        hole=0.45,
        title="Department Workforce Distribution",
    )
    fig_dept.update_traces(textinfo="label+value+percent")
    st.plotly_chart(style_plotly_figure(fig_dept, 380), use_container_width=True)

render_ethics_footer()
