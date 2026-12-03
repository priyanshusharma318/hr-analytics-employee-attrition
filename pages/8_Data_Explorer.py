"""Page 8: Data Explorer & Quality Audit."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app.components import (
    guard_empty_filter,
    render_ethics_footer,
    render_page_header,
)
from app.data_service import (
    get_database_table_names,
    get_database_table_preview,
    get_processed_hr_data,
    get_quality_audit_summary,
    get_sql_query_results,
)
from app.filters import render_sidebar_filters
from config.settings import POWERBI_DIR
from src.attrition_analysis import analyze_department_attrition, analyze_job_role_attrition
from src.hr_metrics import calculate_satisfaction_comparison

render_page_header(
    "Data Explorer & Quality Audit",
    "Dataset profiling, cleaning validation checks, SQLite database inspection, and permitted aggregated report exports.",
)

df = get_processed_hr_data()
filtered_df, _ = render_sidebar_filters(df)
audit = get_quality_audit_summary()

# 1. Dataset Dimensions & Audit KPIs
st.markdown("### Cleaning & Quality Validation Summary")
q1, q2, q3, q4 = st.columns(4)
q1.metric("Raw Dimensions", f"{audit['raw_rows']:,} × {audit['raw_columns']}")
q2.metric("Processed Dimensions", f"{df.shape[0]:,} × {df.shape[1]}")
q3.metric("Missing Values Found", f"{audit['total_missing_values']}")
q4.metric("Duplicate Employee IDs", f"{audit['duplicate_employee_numbers']}")

with st.expander("Validation Checks, Constant Column Investigation & Cleaning Log", expanded=True):
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Logical Consistency & Domain Checks**")
        checks_df = pd.DataFrame(
            [
                {"Rule": k, "Violations": v}
                for k, v in audit["logical_consistency_checks"].items()
            ]
        )
        st.dataframe(checks_df, use_container_width=True, hide_index=True)

        st.markdown("**Constant Columns Investigated**")
        const_df = pd.DataFrame(
            [
                {"Column": k, "Constant Value": str(v)}
                for k, v in audit["constant_columns_found"].items()
            ]
        )
        st.dataframe(const_df, use_container_width=True, hide_index=True)

    with col_b:
        st.markdown("**Cleaning Actions Log**")
        for idx, action in enumerate(audit["cleaning_actions"], start=1):
            st.markdown(f"{idx}. {action}")

# 2. Schema & Summary Statistics
st.markdown("### Schema, Missing Values & Summary Statistics")
if not guard_empty_filter(filtered_df):
    tab_schema, tab_num, tab_cat = st.tabs(
        ["Column Data Types & Missingness", "Numeric Summary Stats", "Categorical Summary Stats"]
    )
    with tab_schema:
        schema_df = pd.DataFrame(
            {
                "Column": filtered_df.columns,
                "Data Type": [str(dt) for dt in filtered_df.dtypes],
                "Missing Count": [int(filtered_df[c].isna().sum()) for c in filtered_df.columns],
                "Unique Values": [int(filtered_df[c].nunique(dropna=True)) for c in filtered_df.columns],
            }
        )
        st.dataframe(schema_df, use_container_width=True, hide_index=True)

    with tab_num:
        num_summary = filtered_df.select_dtypes(include="number").describe().T.round(2)
        st.dataframe(num_summary, use_container_width=True)

    with tab_cat:
        cat_cols = filtered_df.select_dtypes(exclude="number").columns.tolist()
        cat_summary = pd.DataFrame(
            {
                "Column": cat_cols,
                "Unique Count": [int(filtered_df[c].nunique(dropna=True)) for c in cat_cols],
                "Top Category": [str(filtered_df[c].mode().iloc[0]) if not filtered_df[c].mode().empty else "-" for c in cat_cols],
                "Top Category Count": [int((filtered_df[c] == filtered_df[c].mode().iloc[0]).sum()) if not filtered_df[c].mode().empty else 0 for c in cat_cols],
            }
        )
        st.dataframe(cat_summary, use_container_width=True, hide_index=True)

# 3. SQLite Database & Query Browser
st.markdown("### SQLite Database & Analytical Query Browser")
db_tables = get_database_table_names()
if db_tables:
    tab_tbl, tab_sql = st.tabs(["Database Tables & Views", "22 Pre-Built SQL Queries"])
    with tab_tbl:
        default_idx = db_tables.index("vw_department_attrition") if "vw_department_attrition" in db_tables else 0
        selected_tbl = st.selectbox("Select SQLite table or view", db_tables, index=default_idx)
        tbl_df = get_database_table_preview(selected_tbl)
        st.caption(
            f"Table/View `{selected_tbl}` — {len(tbl_df):,} rows × {tbl_df.shape[1]} columns. "
            "Detailed tables are previewed up to 25 rows to avoid bulk individual record exposure."
        )
        preview_rows = tbl_df if len(tbl_df) <= 50 else tbl_df.head(25)
        st.dataframe(preview_rows, use_container_width=True, hide_index=True)

    with tab_sql:
        sql_results = get_sql_query_results()
        query_labels = {
            f"Query {v['number']}: {v['title']}": k
            for k, v in sql_results.items()
        }
        chosen_label = st.selectbox("Select analytical SQL query", list(query_labels.keys()))
        chosen = sql_results[query_labels[chosen_label]]
        st.code(chosen["sql"], language="sql")
        st.dataframe(chosen["data"], use_container_width=True, hide_index=True)
else:
    st.info("SQLite database not found. Run `python main.py` to generate `data/hr_analytics.sqlite`.")

# 4. Permitted Aggregated CSV Downloads
st.markdown("### Download Permitted Aggregated HR Reports")
st.caption(
    "To uphold privacy-conscious dashboard governance, downloadable exports contain **aggregated analytical summaries** "
    "computed on the current filtered view rather than raw individual-level employee dumps."
)

if not filtered_df.empty:
    dept_export = analyze_department_attrition(filtered_df)
    role_export = analyze_job_role_attrition(filtered_df)
    sat_export = calculate_satisfaction_comparison(filtered_df)

    d1, d2, d3 = st.columns(3)
    with d1:
        st.download_button(
            label="Download Department Summary (CSV)",
            data=dept_export.to_csv(index=False).encode("utf-8"),
            file_name="department_attrition_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            label="Download Job Role Summary (CSV)",
            data=role_export.to_csv(index=False).encode("utf-8"),
            file_name="job_role_attrition_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            label="Download Satisfaction Summary (CSV)",
            data=sat_export.to_csv(index=False).encode("utf-8"),
            file_name="satisfaction_comparison_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )

    pbi_attr = POWERBI_DIR / "attrition_summary.csv"
    if pbi_attr.exists():
        st.download_button(
            label="Download Full Benchmark Attrition Summary (CSV)",
            data=pbi_attr.read_bytes(),
            file_name="attrition_summary.csv",
            mime="text/csv",
        )

render_ethics_footer()
