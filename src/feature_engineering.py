"""Deterministic feature engineering for HR analytics and attrition exploration."""

from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from config.settings import (
    AGE_BINS,
    AGE_LABELS,
    EDUCATION_MAP,
    EXPERIENCE_BINS,
    EXPERIENCE_LABELS,
    PERFORMANCE_RATING_MAP,
    PROCESSED_DATA_PATH,
    SALARY_BINS,
    SALARY_LABELS,
    SATISFACTION_MAP,
    TENURE_BINS,
    TENURE_LABELS,
    WORK_LIFE_BALANCE_MAP,
)

logger = logging.getLogger(__name__)

ENGINEERED_COLUMNS = [
    "AgeGroup",
    "TenureGroup",
    "SalaryBand",
    "ExperienceCategory",
    "IncomePerYearTenure",
    "CompanyTenureRatio",
    "RoleTenureRatio",
    "PromotionWaitCategory",
    "OverTimeFlag",
    "AttritionFlag",
    "EducationLabel",
    "JobSatisfactionLabel",
    "EnvironmentSatisfactionLabel",
    "RelationshipSatisfactionLabel",
    "JobInvolvementLabel",
    "WorkLifeBalanceLabel",
    "PerformanceRatingLabel",
    "OverallSatisfactionScore",
]


def engineer_features(df_clean: pd.DataFrame) -> pd.DataFrame:
    """Create documented analytical features without altering original source columns."""
    df = df_clean.copy()

    # 1. Age groups
    df["AgeGroup"] = pd.cut(
        df["Age"],
        bins=AGE_BINS,
        labels=AGE_LABELS,
        right=True,
        include_lowest=True,
    ).astype(str)

    # 2. Tenure groups
    df["TenureGroup"] = pd.cut(
        df["YearsAtCompany"],
        bins=TENURE_BINS,
        labels=TENURE_LABELS,
        right=True,
        include_lowest=True,
    ).astype(str)

    # 3. Salary bands
    df["SalaryBand"] = pd.cut(
        df["MonthlyIncome"],
        bins=SALARY_BINS,
        labels=SALARY_LABELS,
        right=True,
        include_lowest=True,
    ).astype(str)

    # 4. Experience categories (based on TotalWorkingYears)
    df["ExperienceCategory"] = pd.cut(
        df["TotalWorkingYears"],
        bins=EXPERIENCE_BINS,
        labels=EXPERIENCE_LABELS,
        right=True,
        include_lowest=True,
    ).astype(str)

    # 5. Income per year of company tenure (NaN when YearsAtCompany == 0 to avoid division by zero)
    df["IncomePerYearTenure"] = np.where(
        df["YearsAtCompany"] > 0,
        np.round(df["MonthlyIncome"] / df["YearsAtCompany"], 2),
        np.nan,
    )

    # 6. Company tenure share of total career and role tenure share of company tenure
    df["CompanyTenureRatio"] = np.where(
        df["TotalWorkingYears"] > 0,
        np.round(df["YearsAtCompany"] / df["TotalWorkingYears"], 4),
        0.0,
    )
    df["RoleTenureRatio"] = np.where(
        df["YearsAtCompany"] > 0,
        np.round(df["YearsInCurrentRole"] / df["YearsAtCompany"], 4),
        0.0,
    )

    # 7. Promotion wait category from YearsSinceLastPromotion
    df["PromotionWaitCategory"] = pd.cut(
        df["YearsSinceLastPromotion"],
        bins=[-1, 0, 2, 5, 100],
        labels=["0 years", "1–2 years", "3–5 years", "6+ years"],
        right=True,
        include_lowest=True,
    ).astype(str)

    # 8. Binary indicators for statistical calculation
    df["OverTimeFlag"] = (df["OverTime"] == "Yes").astype(int)
    df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)

    # 9. Documented human-readable scale labels
    df["EducationLabel"] = df["Education"].map(EDUCATION_MAP).fillna("Unknown")
    df["JobSatisfactionLabel"] = df["JobSatisfaction"].map(SATISFACTION_MAP).fillna("Unknown")
    df["EnvironmentSatisfactionLabel"] = (
        df["EnvironmentSatisfaction"].map(SATISFACTION_MAP).fillna("Unknown")
    )
    df["RelationshipSatisfactionLabel"] = (
        df["RelationshipSatisfaction"].map(SATISFACTION_MAP).fillna("Unknown")
    )
    df["JobInvolvementLabel"] = df["JobInvolvement"].map(SATISFACTION_MAP).fillna("Unknown")
    df["WorkLifeBalanceLabel"] = df["WorkLifeBalance"].map(WORK_LIFE_BALANCE_MAP).fillna("Unknown")
    df["PerformanceRatingLabel"] = (
        df["PerformanceRating"].map(PERFORMANCE_RATING_MAP).fillna("Unknown")
    )

    # 10. Composite mean satisfaction score across the four 1-4 satisfaction/WLB dimensions
    df["OverallSatisfactionScore"] = np.round(
        df[
            [
                "JobSatisfaction",
                "EnvironmentSatisfaction",
                "RelationshipSatisfaction",
                "WorkLifeBalance",
            ]
        ].mean(axis=1),
        2,
    )

    logger.info(
        "Engineered %d analytical features; resulting shape: %s",
        len(ENGINEERED_COLUMNS),
        df.shape,
    )
    return df


def save_processed_data(df: pd.DataFrame, filepath=None) -> str:
    """Persist the cleaned and feature-engineered dataset to CSV."""
    path = filepath if filepath is not None else PROCESSED_DATA_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Saved processed dataset (%s) to %s", df.shape, path)
    return str(path)
