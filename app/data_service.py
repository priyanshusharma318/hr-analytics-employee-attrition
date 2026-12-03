"""Cached data loading and pure filtering services for the Streamlit dashboard."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from config.settings import (
    AGE_LABELS,
    DB_PATH,
    PROCESSED_DATA_PATH,
    RAW_DATA_PATH,
    SALARY_LABELS,
    TENURE_LABELS,
)
from src.data_cleaning import clean_hr_data
from src.data_loader import load_processed_data, load_raw_data
from src.database import list_database_tables, read_database_table
from src.sql_queries import execute_all_queries

FILTER_COLUMNS = [
    "Department",
    "JobRole",
    "AgeGroup",
    "Gender",
    "EducationField",
    "MaritalStatus",
    "OverTime",
    "Attrition",
    "SalaryBand",
    "TenureGroup",
]

ORDERED_FILTER_OPTIONS = {
    "AgeGroup": AGE_LABELS,
    "SalaryBand": SALARY_LABELS,
    "TenureGroup": TENURE_LABELS,
}


@st.cache_data(show_spinner=False)
def get_processed_hr_data(filepath: str | None = None) -> pd.DataFrame:
    """Load and cache the cleaned, feature-engineered HR dataset."""
    path = Path(filepath) if filepath else PROCESSED_DATA_PATH
    return load_processed_data(path)


@st.cache_data(show_spinner=False)
def get_quality_audit_summary(raw_filepath: str | None = None) -> dict[str, Any]:
    """Load raw dataset quality diagnostics (cached) without modifying raw data."""
    path = Path(raw_filepath) if raw_filepath else RAW_DATA_PATH
    raw_df = load_raw_data(path)
    _, audit = clean_hr_data(raw_df)
    return audit.to_dict()


@st.cache_data(show_spinner=False)
def get_database_table_names(db_filepath: str | None = None) -> list[str]:
    """List tables and views in the SQLite database."""
    path = Path(db_filepath) if db_filepath else DB_PATH
    if not path.exists():
        return []
    return list_database_tables(path)


@st.cache_data(show_spinner=False)
def get_database_table_preview(table_name: str, db_filepath: str | None = None) -> pd.DataFrame:
    """Load a SQLite table or view for inspection."""
    path = Path(db_filepath) if db_filepath else DB_PATH
    return read_database_table(table_name, path)


@st.cache_data(show_spinner=False)
def get_sql_query_results(db_filepath: str | None = None) -> dict[str, dict[str, object]]:
    """Run and cache the 22 analytical SQL queries."""
    path = Path(db_filepath) if db_filepath else DB_PATH
    if not path.exists():
        return {}
    return execute_all_queries(path)


def get_filter_options(df: pd.DataFrame) -> dict[str, list[str]]:
    """Return sorted unique values for each supported sidebar filter."""
    options: dict[str, list[str]] = {}
    for col in FILTER_COLUMNS:
        if col not in df.columns:
            continue
        unique_vals = [str(v) for v in df[col].dropna().unique()]
        if col in ORDERED_FILTER_OPTIONS:
            order = ORDERED_FILTER_OPTIONS[col]
            ordered = [v for v in order if v in unique_vals]
            extras = sorted(v for v in unique_vals if v not in order)
            options[col] = ordered + extras
        else:
            options[col] = sorted(unique_vals)
    return options


def apply_hr_filters(df: pd.DataFrame, filters: dict[str, list[str]]) -> pd.DataFrame:
    """Filter HR DataFrame deterministically by selected categorical multi-selects."""
    if df.empty or not filters:
        return df.copy()

    mask = pd.Series(True, index=df.index)
    for col, selected in filters.items():
        if col in df.columns and selected:
            mask &= df[col].astype(str).isin(selected)
    return df.loc[mask].copy()
