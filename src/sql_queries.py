"""Parser and executor for named SQL queries stored in sql/analytics_queries.sql."""

from __future__ import annotations

import logging
import re
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from config.settings import DB_PATH, SQL_QUERIES_PATH
from src.database import get_engine

logger = logging.getLogger(__name__)

_QUERY_HEADER_RE = re.compile(r"^--\s*QUERY\s+(\d+):\s*(.+)$", re.MULTILINE)


def load_named_sql_queries(sql_path: Path | str | None = None) -> dict[str, dict[str, str]]:
    """Parse sql/analytics_queries.sql into an ordered dictionary keyed by query_1..query_N."""
    path = Path(sql_path) if sql_path is not None else SQL_QUERIES_PATH
    content = path.read_text(encoding="utf-8")
    matches = list(_QUERY_HEADER_RE.finditer(content))
    queries: dict[str, dict[str, str]] = {}

    for idx, match in enumerate(matches):
        q_num = int(match.group(1))
        title = match.group(2).strip()
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(content)
        sql_text = content[start:end].strip()
        if sql_text:
            queries[f"query_{q_num}"] = {
                "number": q_num,
                "title": title,
                "sql": sql_text,
            }

    logger.info("Loaded %d named SQL queries from %s", len(queries), path)
    return queries


def execute_named_query(
    query_key: str,
    db_path: Path | str | None = None,
    sql_path: Path | str | None = None,
) -> pd.DataFrame:
    """Execute a single named query from analytics_queries.sql against the SQLite DB."""
    queries = load_named_sql_queries(sql_path)
    if query_key not in queries:
        raise KeyError(f"Unknown query key: {query_key}")
    engine = get_engine(db_path or DB_PATH)
    with engine.connect() as conn:
        return pd.read_sql_query(text(queries[query_key]["sql"]), conn)


def execute_all_queries(
    db_path: Path | str | None = None,
    sql_path: Path | str | None = None,
) -> dict[str, dict[str, object]]:
    """Execute all named SQL queries and return their titles, SQL, and DataFrame results."""
    queries = load_named_sql_queries(sql_path)
    engine = get_engine(db_path or DB_PATH)
    results: dict[str, dict[str, object]] = {}

    with engine.connect() as conn:
        for key, meta in queries.items():
            df_res = pd.read_sql_query(text(meta["sql"]), conn)
            results[key] = {
                "number": meta["number"],
                "title": meta["title"],
                "sql": meta["sql"],
                "data": df_res,
            }
    logger.info("Executed %d SQL analytical queries successfully.", len(results))
    return results
