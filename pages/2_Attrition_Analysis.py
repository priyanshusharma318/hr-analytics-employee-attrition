"""Page 2: Attrition Deep Dive."""

from __future__ import annotations

import streamlit as st

from app.components import (
    guard_empty_filter,
    make_attrition_bar_chart,
    render_ethics_footer,
    render_page_header,
)
from app.data_service import get_processed_hr_data
from app.filters import render_sidebar_filters
from src.attrition_analysis import analyze_department_attrition, analyze_job_role_attrition
from src.hr_metrics import calculate_attrition_by_group, calculate_workforce_kpis
from src.statistical_analysis import compute_group_attrition_cis, run_categorical_association_suite

render_page_header(
    "Attrition Deep Dive",
    "Multi-dimensional turnover comparison across departments, job roles, demographics, and chi-square association strength.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)

if guard_empty_filter(filtered_df):
    st.stop()

kpis = calculate_workforce_kpis(filtered_df)
overall_rate = kpis["attrition_rate_pct"]

m1, m2, m3, m4 = st.columns(4)
m1.metric("Selection Attrition Rate", f"{overall_rate:.2f}%")
m2.metric("Employees Left / Total", f"{kpis['employees_left']:,} / {kpis['total_employees']:,}")
m3.metric("Overtime Share", f"{kpis['overtime_share_pct']:.1f}%")
m4.metric("Avg Total Experience", f"{kpis['avg_total_working_years']:.1f} yrs")

dept_df = analyze_department_attrition(filtered_df)
role_df = analyze_job_role_attrition(filtered_df)
age_df = calculate_attrition_by_group(filtered_df, "AgeGroup")
marital_df = calculate_attrition_by_group(filtered_df, "MaritalStatus", sort_by_rate=True)
edu_field_df = calculate_attrition_by_group(filtered_df, "EducationField", sort_by_rate=True)

c1, c2 = st.columns(2)
with c1:
    st.plotly_chart(
        make_attrition_bar_chart(
            dept_df,
            "Department",
            "Department Attrition Comparison (%)",
            horizontal=True,
            overall_rate=overall_rate,
            height=380,
        ),
        use_container_width=True,
    )
with c2:
    st.plotly_chart(
        make_attrition_bar_chart(
            role_df,
            "JobRole",
            "Job Role Attrition Ranking (Sample Sizes Shown)",
            horizontal=True,
            overall_rate=overall_rate,
            height=430,
        ),
        use_container_width=True,
    )

small_roles = role_df[role_df["small_sample_flag"]]
if not small_roles.empty:
    st.markdown(
        '<div class="hr-caution"><strong>Sample-Size Caution:</strong> Roles with fewer than 50 records '
        f"({', '.join(small_roles['JobRole'].tolist())}) can display wider percentage fluctuations. "
        "Always inspect numerator/denominator counts alongside percentages.</div>",
        unsafe_allow_html=True,
    )

c3, c4 = st.columns(2)
with c3:
    st.plotly_chart(
        make_attrition_bar_chart(
            age_df,
            "AgeGroup",
            "Attrition Rate by Age Group (%)",
            overall_rate=overall_rate,
            height=380,
        ),
        use_container_width=True,
    )
with c4:
    st.plotly_chart(
        make_attrition_bar_chart(
            marital_df,
            "MaritalStatus",
            "Attrition Rate by Marital Status (%)",
            horizontal=True,
            overall_rate=overall_rate,
            height=380,
        ),
        use_container_width=True,
    )

st.plotly_chart(
    make_attrition_bar_chart(
        edu_field_df,
        "EducationField",
        "Attrition Rate by Education Field (%)",
        horizontal=True,
        overall_rate=overall_rate,
        height=390,
    ),
    use_container_width=True,
)

st.markdown("### Statistical Association Tests & Confidence Intervals")
tab_chi, tab_ci = st.tabs(["Chi-Square Association Tests", "95% Wilson CIs (Job Role)"])

with tab_chi:
    st.caption(
        "Pearson Chi-square tests assess categorical independence against `Attrition`. "
        "`Cramér's V` measures association strength (0 = none, 1 = complete); statistical significance does not imply causation."
    )
    chi_df = run_categorical_association_suite(filtered_df)
    st.dataframe(chi_df, use_container_width=True, hide_index=True)

with tab_ci:
    ci_role_df = compute_group_attrition_cis(filtered_df, "JobRole")
    st.dataframe(ci_role_df, use_container_width=True, hide_index=True)

render_ethics_footer()
