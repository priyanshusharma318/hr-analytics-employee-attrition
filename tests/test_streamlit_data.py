"""Tests for Streamlit data service, filter logic, Power BI CSV export integrity, and page syntax."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.data_service import apply_hr_filters, get_filter_options
from src.report_generator import export_powerbi_datasets


def test_streamlit_filter_options_and_filtering(sample_featured_df):
    options = get_filter_options(sample_featured_df)
    assert "Department" in options
    assert "SalaryBand" in options
    assert options["SalaryBand"] == ["Low", "Lower-Middle", "Upper-Middle", "High"]

    filtered = apply_hr_filters(
        sample_featured_df,
        {"Department": ["Sales"], "OverTime": ["Yes"]},
    )
    assert len(filtered) == 2
    assert set(filtered["EmployeeNumber"]) == {101, 110}

    empty_filtered = apply_hr_filters(
        sample_featured_df,
        {"Department": ["Human Resources"], "SalaryBand": ["High"]},
    )
    assert empty_filtered.empty


def test_powerbi_csv_exports_integrity(tmp_path, sample_featured_df):
    exported_paths = export_powerbi_datasets(sample_featured_df, powerbi_dir=tmp_path)
    expected_files = {
        "employee_dimension.csv",
        "department_dimension.csv",
        "job_dimension.csv",
        "compensation_dimension.csv",
        "employee_snapshot_fact.csv",
        "attrition_summary.csv",
        "department_summary.csv",
        "job_role_summary.csv",
        "satisfaction_summary.csv",
        "workforce_summary.csv",
    }
    assert {p.name for p in exported_paths} == expected_files

    fact = pd.read_csv(tmp_path / "employee_snapshot_fact.csv")
    emp = pd.read_csv(tmp_path / "employee_dimension.csv")
    dept_sum = pd.read_csv(tmp_path / "department_summary.csv")
    assert len(fact) == len(sample_featured_df)
    assert len(emp) == len(sample_featured_df)
    assert int(dept_sum["total_employees"].sum()) == len(sample_featured_df)


def test_streamlit_pages_and_app_compile():
    root = Path(__file__).resolve().parent.parent
    files_to_check = [root / "app.py"] + sorted((root / "pages").glob("*.py"))
    assert len(files_to_check) == 9  # app.py + 8 pages
    for py_file in files_to_check:
        source = py_file.read_text(encoding="utf-8")
        compile(source, str(py_file), "exec")
