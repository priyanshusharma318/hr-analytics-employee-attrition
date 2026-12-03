"""Shared controlled test fixtures for the HR Analytics test suite."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_cleaning import clean_hr_data
from src.feature_engineering import engineer_features


@pytest.fixture
def sample_raw_hr_df() -> pd.DataFrame:
    """Small controlled 10-row fixture conforming to the 35-column IBM HR schema."""
    rows = [
        (22, "Yes", "Travel_Frequently", 500, "Sales", 12, 2, "Marketing", 1, 101, 1, "Female", 45, 2, 1, "Sales Representative", 2, "Single", 2200, 12000, 1, "Y", "Yes", 11, 3, 2, 80, 0, 1, 2, 2, 0, 0, 0, 0),
        (28, "No", "Travel_Rarely", 800, "Sales", 5, 3, "Marketing", 1, 102, 3, "Male", 65, 3, 2, "Sales Executive", 3, "Married", 5500, 18000, 2, "Y", "No", 14, 3, 3, 80, 1, 6, 3, 3, 4, 2, 1, 2),
        (35, "Yes", "Travel_Rarely", 600, "Research & Development", 18, 4, "Life Sciences", 1, 103, 2, "Male", 55, 2, 1, "Laboratory Technician", 1, "Single", 2800, 14000, 3, "Y", "Yes", 12, 3, 2, 80, 0, 8, 2, 2, 2, 1, 0, 1),
        (41, "No", "Non-Travel", 1100, "Research & Development", 2, 3, "Medical", 1, 104, 4, "Female", 88, 3, 3, "Healthcare Representative", 4, "Married", 7800, 21000, 1, "Y", "No", 15, 3, 4, 80, 1, 15, 3, 3, 9, 6, 2, 5),
        (48, "No", "Travel_Rarely", 1250, "Research & Development", 4, 5, "Life Sciences", 1, 105, 4, "Male", 92, 4, 4, "Research Director", 4, "Divorced", 15500, 24000, 2, "Y", "No", 18, 4, 3, 80, 2, 22, 3, 3, 14, 8, 4, 7),
        (31, "Yes", "Travel_Frequently", 420, "Human Resources", 9, 3, "Human Resources", 1, 106, 2, "Female", 50, 2, 1, "Human Resources", 2, "Single", 2900, 13500, 2, "Y", "Yes", 11, 3, 1, 80, 0, 4, 2, 1, 1, 1, 0, 1),
        (39, "No", "Travel_Rarely", 950, "Human Resources", 3, 4, "Human Resources", 1, 107, 3, "Male", 74, 3, 2, "Human Resources", 3, "Married", 4800, 19500, 1, "Y", "No", 13, 3, 3, 80, 1, 10, 4, 3, 6, 4, 1, 3),
        (56, "No", "Non-Travel", 1300, "Sales", 6, 4, "Technical Degree", 1, 108, 3, "Male", 85, 3, 4, "Manager", 3, "Married", 16200, 25000, 4, "Y", "No", 16, 3, 4, 80, 2, 28, 3, 3, 12, 7, 3, 6),
        (26, "No", "Travel_Rarely", 710, "Research & Development", 7, 2, "Technical Degree", 1, 109, 3, "Female", 62, 3, 1, "Research Scientist", 4, "Single", 3400, 16000, 1, "Y", "No", 14, 3, 3, 80, 0, 3, 3, 3, 2, 2, 0, 2),
        (44, "Yes", "Travel_Frequently", 540, "Sales", 15, 3, "Marketing", 1, 110, 1, "Male", 48, 2, 2, "Sales Executive", 1, "Divorced", 4200, 15000, 5, "Y", "Yes", 12, 3, 2, 80, 0, 12, 1, 2, 5, 3, 4, 3),
    ]
    cols = [
        "Age", "Attrition", "BusinessTravel", "DailyRate", "Department",
        "DistanceFromHome", "Education", "EducationField", "EmployeeCount",
        "EmployeeNumber", "EnvironmentSatisfaction", "Gender", "HourlyRate",
        "JobInvolvement", "JobLevel", "JobRole", "JobSatisfaction",
        "MaritalStatus", "MonthlyIncome", "MonthlyRate", "NumCompaniesWorked",
        "Over18", "OverTime", "PercentSalaryHike", "PerformanceRating",
        "RelationshipSatisfaction", "StandardHours", "StockOptionLevel",
        "TotalWorkingYears", "TrainingTimesLastYear", "WorkLifeBalance",
        "YearsAtCompany", "YearsInCurrentRole", "YearsSinceLastPromotion",
        "YearsWithCurrManager",
    ]
    return pd.DataFrame(rows, columns=cols)


@pytest.fixture
def sample_featured_df(sample_raw_hr_df: pd.DataFrame) -> pd.DataFrame:
    """Cleaned and feature-engineered version of the 10-row fixture."""
    cleaned, _ = clean_hr_data(sample_raw_hr_df)
    return engineer_features(cleaned)
