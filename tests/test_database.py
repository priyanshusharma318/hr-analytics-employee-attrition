"""Tests for SQLite database creation, schema constraints, and foreign key integrity."""

from __future__ import annotations

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from src.database import (
    build_sqlite_database,
    get_engine,
    list_database_tables,
    read_database_table,
)


def test_database_build_and_table_counts(tmp_path, sample_featured_df):
    db_file = tmp_path / "test_hr.sqlite"
    counts = build_sqlite_database(sample_featured_df, db_path=db_file)

    assert counts["dim_department"] == 3
    assert counts["dim_employee"] == 10
    assert counts["dim_compensation"] == 10
    assert counts["fact_employee_snapshot"] == 10

    tables = list_database_tables(db_path=db_file)
    assert "vw_employee_analytics" in tables
    assert "vw_department_attrition" in tables
    assert len(read_database_table("vw_employee_analytics", db_path=db_file)) == 10


def test_database_rejects_duplicate_employee_number(tmp_path, sample_featured_df):
    db_file = tmp_path / "dup_hr.sqlite"
    dup_df = sample_featured_df.copy()
    dup_df.iloc[1, dup_df.columns.get_loc("EmployeeNumber")] = dup_df.iloc[0]["EmployeeNumber"]

    with pytest.raises(ValueError, match="Duplicate EmployeeNumber"):
        build_sqlite_database(dup_df, db_path=db_file)


def test_foreign_key_constraint_enforced(tmp_path, sample_featured_df):
    db_file = tmp_path / "fk_hr.sqlite"
    build_sqlite_database(sample_featured_df, db_path=db_file)

    engine = get_engine(db_file)
    with pytest.raises(IntegrityError):
        with engine.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO fact_employee_snapshot ("
                    "EmployeeNumber, DepartmentID, JobID, Attrition, AttritionFlag, "
                    "OverTime, OverTimeFlag, BusinessTravel, YearsAtCompany, TenureGroup, "
                    "YearsInCurrentRole, YearsSinceLastPromotion, YearsWithCurrManager, "
                    "TrainingTimesLastYear, JobSatisfaction, EnvironmentSatisfaction, "
                    "RelationshipSatisfaction, WorkLifeBalance, JobInvolvement, "
                    "PerformanceRating, OverallSatisfactionScore"
                    ") VALUES ("
                    "99999, 999, 999, 'No', 0, 'No', 0, 'Non-Travel', 1, '1–2 years', "
                    "1, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3.0);"
                )
            )
