"""SQLite relational database builder and integrity validator using SQLAlchemy."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine

from config.settings import DB_PATH

logger = logging.getLogger(__name__)


def get_engine(db_path: Path | str | None = None) -> Engine:
    """Create a SQLAlchemy engine with SQLite foreign-key enforcement enabled."""
    path = Path(db_path) if db_path is not None else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{path}", future=True)

    @event.listens_for(engine, "connect")
    def _enable_sqlite_fks(dbapi_connection, _connection_record):
        if isinstance(dbapi_connection, sqlite3.Connection):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON;")
            cursor.close()

    return engine


DDL_STATEMENTS = [
    "PRAGMA foreign_keys = OFF;",
    "DROP VIEW IF EXISTS vw_job_role_attrition;",
    "DROP VIEW IF EXISTS vw_department_attrition;",
    "DROP VIEW IF EXISTS vw_employee_analytics;",
    "DROP TABLE IF EXISTS fact_employee_snapshot;",
    "DROP TABLE IF EXISTS dim_compensation;",
    "DROP TABLE IF EXISTS dim_employee;",
    "DROP TABLE IF EXISTS dim_job;",
    "DROP TABLE IF EXISTS dim_department;",
    "PRAGMA foreign_keys = ON;",
    """
    CREATE TABLE dim_department (
        DepartmentID INTEGER PRIMARY KEY AUTOINCREMENT,
        DepartmentName TEXT NOT NULL UNIQUE
    );
    """,
    """
    CREATE TABLE dim_job (
        JobID INTEGER PRIMARY KEY AUTOINCREMENT,
        JobRole TEXT NOT NULL,
        JobLevel INTEGER NOT NULL CHECK (JobLevel BETWEEN 1 AND 5),
        UNIQUE (JobRole, JobLevel)
    );
    """,
    """
    CREATE TABLE dim_employee (
        EmployeeNumber INTEGER PRIMARY KEY CHECK (EmployeeNumber > 0),
        Age INTEGER NOT NULL CHECK (Age BETWEEN 18 AND 100),
        AgeGroup TEXT NOT NULL,
        Gender TEXT NOT NULL,
        MaritalStatus TEXT NOT NULL,
        Education INTEGER NOT NULL CHECK (Education BETWEEN 1 AND 5),
        EducationLabel TEXT NOT NULL,
        EducationField TEXT NOT NULL,
        DistanceFromHome INTEGER NOT NULL CHECK (DistanceFromHome >= 0),
        NumCompaniesWorked INTEGER NOT NULL CHECK (NumCompaniesWorked >= 0),
        TotalWorkingYears INTEGER NOT NULL CHECK (TotalWorkingYears >= 0),
        ExperienceCategory TEXT NOT NULL
    );
    """,
    """
    CREATE TABLE dim_compensation (
        EmployeeNumber INTEGER PRIMARY KEY,
        MonthlyIncome INTEGER NOT NULL CHECK (MonthlyIncome >= 0),
        SalaryBand TEXT NOT NULL,
        DailyRate INTEGER NOT NULL CHECK (DailyRate >= 0),
        HourlyRate INTEGER NOT NULL CHECK (HourlyRate >= 0),
        MonthlyRate INTEGER NOT NULL CHECK (MonthlyRate >= 0),
        PercentSalaryHike INTEGER NOT NULL CHECK (PercentSalaryHike >= 0),
        StockOptionLevel INTEGER NOT NULL CHECK (StockOptionLevel BETWEEN 0 AND 3),
        IncomePerYearTenure REAL,
        FOREIGN KEY (EmployeeNumber) REFERENCES dim_employee(EmployeeNumber) ON DELETE CASCADE
    );
    """,
    """
    CREATE TABLE fact_employee_snapshot (
        EmployeeNumber INTEGER PRIMARY KEY,
        DepartmentID INTEGER NOT NULL,
        JobID INTEGER NOT NULL,
        Attrition TEXT NOT NULL CHECK (Attrition IN ('Yes', 'No')),
        AttritionFlag INTEGER NOT NULL CHECK (AttritionFlag IN (0, 1)),
        OverTime TEXT NOT NULL CHECK (OverTime IN ('Yes', 'No')),
        OverTimeFlag INTEGER NOT NULL CHECK (OverTimeFlag IN (0, 1)),
        BusinessTravel TEXT NOT NULL,
        YearsAtCompany INTEGER NOT NULL CHECK (YearsAtCompany >= 0),
        TenureGroup TEXT NOT NULL,
        YearsInCurrentRole INTEGER NOT NULL CHECK (YearsInCurrentRole >= 0),
        YearsSinceLastPromotion INTEGER NOT NULL CHECK (YearsSinceLastPromotion >= 0),
        YearsWithCurrManager INTEGER NOT NULL CHECK (YearsWithCurrManager >= 0),
        TrainingTimesLastYear INTEGER NOT NULL CHECK (TrainingTimesLastYear >= 0),
        JobSatisfaction INTEGER NOT NULL CHECK (JobSatisfaction BETWEEN 1 AND 4),
        EnvironmentSatisfaction INTEGER NOT NULL CHECK (EnvironmentSatisfaction BETWEEN 1 AND 4),
        RelationshipSatisfaction INTEGER NOT NULL CHECK (RelationshipSatisfaction BETWEEN 1 AND 4),
        WorkLifeBalance INTEGER NOT NULL CHECK (WorkLifeBalance BETWEEN 1 AND 4),
        JobInvolvement INTEGER NOT NULL CHECK (JobInvolvement BETWEEN 1 AND 4),
        PerformanceRating INTEGER NOT NULL CHECK (PerformanceRating BETWEEN 1 AND 4),
        OverallSatisfactionScore REAL NOT NULL,
        FOREIGN KEY (EmployeeNumber) REFERENCES dim_employee(EmployeeNumber) ON DELETE CASCADE,
        FOREIGN KEY (DepartmentID) REFERENCES dim_department(DepartmentID),
        FOREIGN KEY (JobID) REFERENCES dim_job(JobID)
    );
    """,
    "CREATE INDEX idx_fact_department ON fact_employee_snapshot(DepartmentID);",
    "CREATE INDEX idx_fact_job ON fact_employee_snapshot(JobID);",
    "CREATE INDEX idx_fact_attrition ON fact_employee_snapshot(Attrition);",
    "CREATE INDEX idx_fact_overtime ON fact_employee_snapshot(OverTime);",
    "CREATE INDEX idx_fact_tenure_group ON fact_employee_snapshot(TenureGroup);",
    "CREATE INDEX idx_emp_age_group ON dim_employee(AgeGroup);",
    "CREATE INDEX idx_comp_salary_band ON dim_compensation(SalaryBand);",
    """
    CREATE VIEW vw_employee_analytics AS
    SELECT
        e.EmployeeNumber,
        e.Age,
        e.AgeGroup,
        e.Gender,
        e.MaritalStatus,
        e.Education,
        e.EducationLabel,
        e.EducationField,
        e.DistanceFromHome,
        e.NumCompaniesWorked,
        e.TotalWorkingYears,
        e.ExperienceCategory,
        d.DepartmentID,
        d.DepartmentName AS Department,
        j.JobID,
        j.JobRole,
        j.JobLevel,
        c.MonthlyIncome,
        c.SalaryBand,
        c.DailyRate,
        c.HourlyRate,
        c.MonthlyRate,
        c.PercentSalaryHike,
        c.StockOptionLevel,
        c.IncomePerYearTenure,
        f.Attrition,
        f.AttritionFlag,
        f.OverTime,
        f.OverTimeFlag,
        f.BusinessTravel,
        f.YearsAtCompany,
        f.TenureGroup,
        f.YearsInCurrentRole,
        f.YearsSinceLastPromotion,
        f.YearsWithCurrManager,
        f.TrainingTimesLastYear,
        f.JobSatisfaction,
        f.EnvironmentSatisfaction,
        f.RelationshipSatisfaction,
        f.WorkLifeBalance,
        f.JobInvolvement,
        f.PerformanceRating,
        f.OverallSatisfactionScore
    FROM fact_employee_snapshot f
    JOIN dim_employee e ON f.EmployeeNumber = e.EmployeeNumber
    JOIN dim_department d ON f.DepartmentID = d.DepartmentID
    JOIN dim_job j ON f.JobID = j.JobID
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber;
    """,
    """
    CREATE VIEW vw_department_attrition AS
    SELECT
        d.DepartmentName AS Department,
        COUNT(*) AS total_employees,
        SUM(f.AttritionFlag) AS employees_left,
        COUNT(*) - SUM(f.AttritionFlag) AS employees_stayed,
        ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
        ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income,
        ROUND(AVG(f.YearsAtCompany), 2) AS avg_years_at_company,
        ROUND(AVG(f.JobSatisfaction), 2) AS avg_job_satisfaction
    FROM fact_employee_snapshot f
    JOIN dim_department d ON f.DepartmentID = d.DepartmentID
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
    GROUP BY d.DepartmentName;
    """,
    """
    CREATE VIEW vw_job_role_attrition AS
    SELECT
        j.JobRole,
        COUNT(*) AS total_employees,
        SUM(f.AttritionFlag) AS employees_left,
        COUNT(*) - SUM(f.AttritionFlag) AS employees_stayed,
        ROUND(AVG(f.AttritionFlag) * 100.0, 2) AS attrition_rate_pct,
        ROUND(AVG(c.MonthlyIncome), 2) AS avg_monthly_income,
        ROUND(AVG(f.YearsAtCompany), 2) AS avg_years_at_company
    FROM fact_employee_snapshot f
    JOIN dim_job j ON f.JobID = j.JobID
    JOIN dim_compensation c ON f.EmployeeNumber = c.EmployeeNumber
    GROUP BY j.JobRole;
    """,
]


def build_sqlite_database(
    df: pd.DataFrame,
    db_path: Path | str | None = None,
) -> dict[str, int]:
    """Create normalized SQLite database from processed HR DataFrame and validate integrity."""
    if df["EmployeeNumber"].duplicated().any():
        raise ValueError("Duplicate EmployeeNumber detected before database load.")

    engine = get_engine(db_path)

    # Prepare dimension lookup frames
    dept_df = (
        pd.DataFrame({"DepartmentName": sorted(df["Department"].unique())})
        .reset_index(drop=True)
    )
    dept_df["DepartmentID"] = dept_df.index + 1

    job_df = (
        df[["JobRole", "JobLevel"]]
        .drop_duplicates()
        .sort_values(["JobRole", "JobLevel"])
        .reset_index(drop=True)
    )
    job_df["JobID"] = job_df.index + 1

    emp_cols = [
        "EmployeeNumber",
        "Age",
        "AgeGroup",
        "Gender",
        "MaritalStatus",
        "Education",
        "EducationLabel",
        "EducationField",
        "DistanceFromHome",
        "NumCompaniesWorked",
        "TotalWorkingYears",
        "ExperienceCategory",
    ]
    emp_df = df[emp_cols].copy()

    comp_cols = [
        "EmployeeNumber",
        "MonthlyIncome",
        "SalaryBand",
        "DailyRate",
        "HourlyRate",
        "MonthlyRate",
        "PercentSalaryHike",
        "StockOptionLevel",
        "IncomePerYearTenure",
    ]
    comp_df = df[comp_cols].copy()

    fact_merged = df.merge(
        dept_df, left_on="Department", right_on="DepartmentName", how="left"
    ).merge(job_df, on=["JobRole", "JobLevel"], how="left")

    fact_cols = [
        "EmployeeNumber",
        "DepartmentID",
        "JobID",
        "Attrition",
        "AttritionFlag",
        "OverTime",
        "OverTimeFlag",
        "BusinessTravel",
        "YearsAtCompany",
        "TenureGroup",
        "YearsInCurrentRole",
        "YearsSinceLastPromotion",
        "YearsWithCurrManager",
        "TrainingTimesLastYear",
        "JobSatisfaction",
        "EnvironmentSatisfaction",
        "RelationshipSatisfaction",
        "WorkLifeBalance",
        "JobInvolvement",
        "PerformanceRating",
        "OverallSatisfactionScore",
    ]
    fact_df = fact_merged[fact_cols].copy()

    with engine.begin() as conn:
        for stmt in DDL_STATEMENTS:
            conn.execute(text(stmt))

        dept_df[["DepartmentID", "DepartmentName"]].to_sql(
            "dim_department", conn, if_exists="append", index=False
        )
        job_df[["JobID", "JobRole", "JobLevel"]].to_sql(
            "dim_job", conn, if_exists="append", index=False
        )
        emp_df.to_sql("dim_employee", conn, if_exists="append", index=False)
        comp_df.to_sql("dim_compensation", conn, if_exists="append", index=False)
        fact_df.to_sql("fact_employee_snapshot", conn, if_exists="append", index=False)

    counts = verify_database_integrity(engine)
    logger.info("SQLite database built at %s with table counts: %s", db_path or DB_PATH, counts)
    return counts


def verify_database_integrity(engine: Engine) -> dict[str, int]:
    """Verify foreign key integrity, duplicate checks, and row counts across tables."""
    tables = [
        "dim_department",
        "dim_job",
        "dim_employee",
        "dim_compensation",
        "fact_employee_snapshot",
    ]
    counts: dict[str, int] = {}
    with engine.connect() as conn:
        fk_violations = conn.execute(text("PRAGMA foreign_key_check;")).fetchall()
        if fk_violations:
            raise RuntimeError(f"Foreign key violations detected: {fk_violations}")

        for tbl in tables:
            counts[tbl] = int(conn.execute(text(f"SELECT COUNT(*) FROM {tbl};")).scalar_one())

        dup_emp = int(
            conn.execute(
                text(
                    "SELECT COUNT(*) FROM ("
                    "SELECT EmployeeNumber FROM fact_employee_snapshot "
                    "GROUP BY EmployeeNumber HAVING COUNT(*) > 1);"
                )
            ).scalar_one()
        )
        if dup_emp > 0:
            raise RuntimeError(f"Duplicate EmployeeNumber rows in fact table: {dup_emp}")

    return counts


def list_database_tables(db_path: Path | str | None = None) -> list[str]:
    """Return user tables and views available in the SQLite database."""
    engine = get_engine(db_path)
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT name FROM sqlite_master "
                "WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
                "ORDER BY type, name;"
            )
        ).fetchall()
    return [r[0] for r in rows]


def read_database_table(table_name: str, db_path: Path | str | None = None) -> pd.DataFrame:
    """Safely load a validated table or view from the SQLite database."""
    allowed = set(list_database_tables(db_path))
    if table_name not in allowed:
        raise ValueError(f"Unknown database table or view: {table_name}")
    engine = get_engine(db_path)
    with engine.connect() as conn:
        return pd.read_sql_query(text(f"SELECT * FROM {table_name};"), conn)
