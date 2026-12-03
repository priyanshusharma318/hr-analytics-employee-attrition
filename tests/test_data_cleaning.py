"""Tests for dataset loading, schema validation, cleaning rules, and missing/duplicate handling."""

from __future__ import annotations

import pandas as pd
import pytest

from src.data_cleaning import clean_hr_data, validate_schema
from src.data_loader import get_dataset_instructions, load_raw_data


def test_missing_raw_file_raises_clear_instructions(tmp_path):
    missing_path = tmp_path / "does_not_exist.csv"
    with pytest.raises(FileNotFoundError) as exc_info:
        load_raw_data(missing_path)
    assert "WA_Fn-UseC_-HR-Employee-Attrition.csv" in str(exc_info.value)
    assert "Kaggle" in get_dataset_instructions()


def test_schema_validation_detects_missing_columns(sample_raw_hr_df):
    incomplete = sample_raw_hr_df.drop(columns=["MonthlyIncome", "Attrition"])
    missing, unexpected = validate_schema(incomplete)
    assert missing == ["Attrition", "MonthlyIncome"]
    assert unexpected == []

    with pytest.raises(ValueError, match="Missing required columns"):
        clean_hr_data(incomplete)


def test_duplicate_employee_and_exact_row_removal(sample_raw_hr_df):
    dup_exact = pd.concat([sample_raw_hr_df, sample_raw_hr_df.iloc[[0]]], ignore_index=True)
    dup_emp_row = sample_raw_hr_df.iloc[[1]].copy()
    dup_emp_row["Age"] = 99  # Different age, same EmployeeNumber=102
    combined = pd.concat([dup_exact, dup_emp_row], ignore_index=True)

    cleaned, audit = clean_hr_data(combined)
    assert audit.duplicate_rows_removed == 1
    assert audit.duplicate_employee_numbers == 1
    assert len(cleaned) == len(sample_raw_hr_df)
    assert cleaned["EmployeeNumber"].is_unique


def test_missing_values_and_categorical_standardization(sample_raw_hr_df):
    dirty = sample_raw_hr_df.copy()
    dirty.loc[0, "Department"] = "Research  Development"
    dirty.loc[1, "Attrition"] = " no "
    dirty.loc[2, "Age"] = None  # Non-critical numeric -> imputed with median
    dirty.loc[3, "EmployeeNumber"] = None  # Critical ID -> dropped

    cleaned, audit = clean_hr_data(dirty)
    assert len(cleaned) == len(sample_raw_hr_df) - 1
    assert cleaned.loc[cleaned["EmployeeNumber"] == 101, "Department"].iloc[0] == "Research & Development"
    assert cleaned.loc[cleaned["EmployeeNumber"] == 102, "Attrition"].iloc[0] == "No"
    assert cleaned["Age"].isna().sum() == 0
    assert audit.missing_value_counts["Age"] == 1
    assert audit.missing_value_counts["EmployeeNumber"] == 1


def test_invalid_numeric_and_constant_column_audit(sample_raw_hr_df):
    dirty = sample_raw_hr_df.copy()
    dirty.loc[0, "MonthlyIncome"] = -500  # Invalid negative income
    dirty.loc[1, "Age"] = 12  # Below working age rule (18..100)

    cleaned, audit = clean_hr_data(dirty)
    assert len(cleaned) == len(sample_raw_hr_df) - 2
    assert audit.numeric_violations["MonthlyIncome"] == 1
    assert audit.numeric_violations["Age"] == 1
    assert set(audit.constant_columns_found.keys()) == {"EmployeeCount", "StandardHours", "Over18"}
