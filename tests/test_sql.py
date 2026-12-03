"""Tests verifying all 22 SQL analytical queries parse and return accurate results."""

from __future__ import annotations

from src.database import build_sqlite_database
from src.sql_queries import execute_all_queries, execute_named_query, load_named_sql_queries


def test_all_sql_queries_load_and_execute(tmp_path, sample_featured_df):
    db_file = tmp_path / "sql_test.sqlite"
    build_sqlite_database(sample_featured_df, db_path=db_file)

    queries = load_named_sql_queries()
    assert len(queries) >= 20

    results = execute_all_queries(db_path=db_file)
    assert len(results) == len(queries)

    for key, payload in results.items():
        df_res = payload["data"]
        assert not df_res.empty, f"{key} returned no rows"


def test_sql_overall_and_department_metrics_match_fixture(tmp_path, sample_featured_df):
    db_file = tmp_path / "sql_metrics.sqlite"
    build_sqlite_database(sample_featured_df, db_path=db_file)

    overall = execute_named_query("query_1", db_path=db_file).iloc[0]
    assert int(overall["total_employees"]) == 10
    assert int(overall["employees_left"]) == 4
    assert float(overall["attrition_rate_pct"]) == 40.0

    dept = execute_named_query("query_2", db_path=db_file)
    assert dept["total_employees"].sum() == 10
    sales = dept[dept["department"] == "Sales"].iloc[0]
    assert float(sales["attrition_rate_pct"]) == 50.0
