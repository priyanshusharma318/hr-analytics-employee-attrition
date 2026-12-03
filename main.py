"""End-to-end execution entry point for the HR Analytics & Employee Attrition pipeline."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_cleaning import clean_hr_data, save_cleaning_reports
from src.data_loader import load_raw_data, save_sample_data
from src.database import build_sqlite_database
from src.feature_engineering import engineer_features, save_processed_data
from src.report_generator import (
    export_powerbi_datasets,
    generate_all_figures,
    generate_markdown_reports,
)
from src.sql_queries import execute_all_queries


def configure_logging() -> None:
    """Configure standardized console logging."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def run_pipeline() -> dict[str, object]:
    """Execute the full ETL, feature engineering, SQL, visual, and Power BI pipeline."""
    logger = logging.getLogger("pipeline")
    logger.info("Starting HR Analytics & Employee Attrition pipeline...")

    raw_df = load_raw_data()
    save_sample_data(raw_df)

    cleaned_df, audit = clean_hr_data(raw_df)
    save_cleaning_reports(cleaned_df, audit)

    featured_df = engineer_features(cleaned_df)
    processed_path = save_processed_data(featured_df)

    table_counts = build_sqlite_database(featured_df)
    sql_results = execute_all_queries()

    figure_paths = generate_all_figures(featured_df)
    report_paths = generate_markdown_reports(featured_df, sql_results)
    powerbi_paths = export_powerbi_datasets(featured_df)

    logger.info("Pipeline completed successfully.")
    return {
        "raw_shape": raw_df.shape,
        "processed_shape": featured_df.shape,
        "processed_path": processed_path,
        "table_counts": table_counts,
        "sql_queries_executed": len(sql_results),
        "figures_generated": len(figure_paths),
        "reports_generated": len(report_paths),
        "powerbi_exports": len(powerbi_paths),
    }


if __name__ == "__main__":
    configure_logging()
    summary = run_pipeline()
    logging.getLogger("pipeline").info("Execution summary: %s", summary)
