"""Page 5: Employee Satisfaction Analysis."""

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
    calculate_satisfaction_comparison,
    calculate_workforce_kpis,
)

render_page_header(
    "Employee Satisfaction & Engagement",
    "Comparison of job satisfaction, environment satisfaction, work-life balance, relationship satisfaction, and job involvement between stayed and left groups.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)

if guard_empty_filter(filtered_df):
    st.stop()

kpis = calculate_workforce_kpis(filtered_df)
sat_comp = calculate_satisfaction_comparison(filtered_df)

# Summary metric cards
cols = st.columns(5)
for idx, row in sat_comp.iterrows():
    cols[idx % 5].metric(
        label=row["metric"],
        value=f"{row['overall_mean']:.2f} / 4",
        delta=f"Left vs Stayed: {row['mean_diff_left_minus_stayed']:+.2f}",
    )

# Mean comparison grouped bar
melted = sat_comp.melt(
    id_vars=["metric"],
    value_vars=["stayed_mean", "left_mean"],
    var_name="Group",
    value_name="Mean Score",
)
melted["Group"] = melted["Group"].map({"stayed_mean": "Stayed (No)", "left_mean": "Left (Yes)"})

fig_means = px.bar(
    melted,
    x="metric",
    y="Mean Score",
    color="Group",
    barmode="group",
    text="Mean Score",
    title="Mean Satisfaction & Involvement Scores: Stayed vs Left (1–4 Scale)",
    color_discrete_map={"Stayed (No)": COLOR_STAYED, "Left (Yes)": COLOR_LEFT},
)
fig_means.update_traces(texttemplate="%{y:.2f}", textposition="outside")
fig_means.update_yaxes(range=[0, 4.0])
st.plotly_chart(style_plotly_figure(fig_means, 400), use_container_width=True)

st.markdown("### Attrition Rate by Satisfaction Dimension Level")
label_pairs = [
    ("JobSatisfactionLabel", "Job Satisfaction Level"),
    ("EnvironmentSatisfactionLabel", "Environment Satisfaction Level"),
    ("WorkLifeBalanceLabel", "Work-Life Balance Level"),
    ("RelationshipSatisfactionLabel", "Relationship Satisfaction Level"),
    ("JobInvolvementLabel", "Job Involvement Level"),
]

c1, c2 = st.columns(2)
for i, (col_name, pretty_title) in enumerate(label_pairs):
    target_col = c1 if i % 2 == 0 else c2
    grp_df = calculate_attrition_by_group(filtered_df, col_name, sort_by_rate=False)
    with target_col:
        st.plotly_chart(
            make_attrition_bar_chart(
                grp_df,
                col_name,
                f"Attrition Rate by {pretty_title}",
                overall_rate=kpis["attrition_rate_pct"],
                height=350,
            ),
            use_container_width=True,
        )

st.markdown("### Satisfaction Comparison Summary Table")
st.dataframe(sat_comp, use_container_width=True, hide_index=True)

render_ethics_footer()
