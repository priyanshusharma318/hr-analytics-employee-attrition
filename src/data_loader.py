"""Data loading utilities for raw, processed, and sample HR datasets."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from config.settings import (
    DATASET_LICENSE,
    DATASET_NAME,
    DATASET_SOURCE,
    PROCESSED_DATA_PATH,
    RAW_DATA_PATH,
    SAMPLE_DATA_PATH,
)

logger = logging.getLogger(__name__)


def get_dataset_instructions() -> str:
    """Return clear instructions for obtaining the legitimate IBM HR dataset."""
    return (
        f"Dataset not found at {RAW_DATA_PATH}.\n"
        f"Expected dataset: {DATASET_NAME} (~1,470 rows, 35 columns).\n"
        "Legitimate sources to obtain the original dataset:\n"
        "  1. Kaggle: 'IBM HR Analytics Employee Attrition & Performance' "
        "(WA_Fn-UseC_-HR-Employee-Attrition.csv)\n"
        "     https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset\n"
        "  2. OpenML: Dataset ID 43896 ('ibm-employee-attrition')\n"
        "     https://www.openml.org/d/43896\n"
        f"License: {DATASET_LICENSE}\n"
        f"Place the CSV file at: {RAW_DATA_PATH} and re-run `python main.py`."
    )


def load_raw_data(filepath: Path | str | None = None) -> pd.DataFrame:
    """Load the raw IBM HR Attrition CSV dataset without modifying the source file."""
    path = Path(filepath) if filepath is not None else RAW_DATA_PATH
    if not path.exists():
        msg = get_dataset_instructions()
        logger.error(msg)
        raise FileNotFoundError(msg)

    df = pd.read_csv(path)
    logger.info("Loaded raw dataset from %s with shape %s", path, df.shape)
    return df


def load_processed_data(filepath: Path | str | None = None) -> pd.DataFrame:
    """Load the cleaned and feature-engineered HR dataset."""
    path = Path(filepath) if filepath is not None else PROCESSED_DATA_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Processed dataset not found at {path}. Run `python main.py` first."
        )
    df = pd.read_csv(path)
    logger.info("Loaded processed dataset from %s with shape %s", path, df.shape)
    return df


def save_sample_data(
    df: pd.DataFrame,
    filepath: Path | str | None = None,
    n_rows: int = 100,
    random_state: int = 42,
) -> Path:
    """Create a small stratified sample CSV for repository preview and testing."""
    path = Path(filepath) if filepath is not None else SAMPLE_DATA_PATH
    path.parent.mkdir(parents=True, exist_ok=True)

    if len(df) <= n_rows:
        sample_df = df.copy()
    elif "Attrition" in df.columns:
        parts = []
        for _, group in df.groupby("Attrition", sort=False):
            frac = len(group) / len(df)
            take = max(1, round(n_rows * frac))
            parts.append(group.sample(n=min(take, len(group)), random_state=random_state))
        sample_df = pd.concat(parts).head(n_rows).sort_values("EmployeeNumber")
    else:
        sample_df = df.sample(n=n_rows, random_state=random_state)

    sample_df.to_csv(path, index=False)
    logger.info("Saved %d-row sample dataset to %s", len(sample_df), path)
    return path


def get_dataset_provenance() -> dict[str, str]:
    """Return structured metadata describing dataset origin and terms."""
    return {
        "name": DATASET_NAME,
        "source": DATASET_SOURCE,
        "license": DATASET_LICENSE,
        "raw_path": str(RAW_DATA_PATH),
    }
