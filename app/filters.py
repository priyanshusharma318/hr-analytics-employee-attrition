"""Reusable Streamlit sidebar filter panel with reset support."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.data_service import FILTER_COLUMNS, apply_hr_filters, get_filter_options

FILTER_LABELS = {
    "Department": "Department",
    "JobRole": "Job Role",
    "AgeGroup": "Age Group",
    "Gender": "Gender",
    "EducationField": "Education Field",
    "MaritalStatus": "Marital Status",
    "OverTime": "Overtime",
    "Attrition": "Attrition Status",
    "SalaryBand": "Salary Band",
    "TenureGroup": "Tenure Group",
}


def _reset_all_filters(options: dict[str, list[str]]) -> None:
    """Reset every filter widget key in Streamlit session state."""
    for col in options:
        st.session_state[f"filter_{col}"] = []


def render_sidebar_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, list[str]]]:
    """Render standardized multi-select sidebar filters and return filtered DataFrame."""
    options = get_filter_options(df)

    with st.sidebar:
        st.markdown("### Workforce Filters")
        st.caption(
            "Cross-sectional benchmark (`n = 1,470`). No time-series date column "
            "exists in this dataset, so date filtering is intentionally omitted."
        )

        if st.button("Reset All Filters", use_container_width=True, key="btn_reset_filters"):
            _reset_all_filters(options)
            st.rerun()

        selections: dict[str, list[str]] = {}
        for col in FILTER_COLUMNS:
            if col not in options:
                continue
            label = FILTER_LABELS.get(col, col)
            key = f"filter_{col}"
            if key not in st.session_state:
                st.session_state[key] = []
            selected = st.multiselect(
                label=label,
                options=options[col],
                key=key,
                placeholder=f"All {label}s",
            )
            selections[col] = selected

        filtered_df = apply_hr_filters(df, selections)
        active_count = sum(1 for v in selections.values() if v)
        st.divider()
        st.metric(
            label="Filtered Records",
            value=f"{len(filtered_df):,} / {len(df):,}",
            delta=f"{active_count} active filter(s)" if active_count else "Unfiltered",
            delta_color="off",
        )

    return filtered_df, selections
