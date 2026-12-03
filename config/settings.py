"""Centralized configuration, schema definitions, bin boundaries, and metadata."""

from pathlib import Path

# ---------------------------------------------------------------------------
# Project Directory Structure
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SAMPLE_DATA_DIR = DATA_DIR / "sample"

RAW_DATA_FILENAME = "WA_Fn-UseC_-HR-Employee-Attrition.csv"
RAW_DATA_PATH = RAW_DATA_DIR / RAW_DATA_FILENAME
PROCESSED_DATA_PATH = PROCESSED_DATA_DIR / "cleaned_hr_data.csv"
SAMPLE_DATA_PATH = SAMPLE_DATA_DIR / "sample_hr_data.csv"
DB_PATH = DATA_DIR / "hr_analytics.sqlite"

SQL_DIR = BASE_DIR / "sql"
SQL_QUERIES_PATH = SQL_DIR / "analytics_queries.sql"

POWERBI_DIR = BASE_DIR / "powerbi"
REPORTS_DIR = BASE_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

# ---------------------------------------------------------------------------
# Dataset Source & Ethical Metadata
# ---------------------------------------------------------------------------
DATASET_NAME = "IBM HR Analytics Employee Attrition & Performance"
DATASET_SOURCE = (
    "OpenML ID 43896 (canonical mirror of IBM Watson Analytics sample dataset "
    "WA_Fn-UseC_-HR-Employee-Attrition.csv)"
)
DATASET_LICENSE = "Open Database License (ODbL) / Database Contents License (DbCL)"
DATASET_DISCLAIMER = (
    "Historical, observational, cross-sectional fictional benchmark dataset "
    "(1,470 employee records). Findings represent statistical associations and "
    "descriptive patterns, not causal proof or live workforce headcount. "
    "Not intended for automated hiring, promotion, termination, or individual scoring."
)

# ---------------------------------------------------------------------------
# Expected Schema & Validation Rules
# ---------------------------------------------------------------------------
EXPECTED_COLUMNS = [
    "Age",
    "Attrition",
    "BusinessTravel",
    "DailyRate",
    "Department",
    "DistanceFromHome",
    "Education",
    "EducationField",
    "EmployeeCount",
    "EmployeeNumber",
    "EnvironmentSatisfaction",
    "Gender",
    "HourlyRate",
    "JobInvolvement",
    "JobLevel",
    "JobRole",
    "JobSatisfaction",
    "MaritalStatus",
    "MonthlyIncome",
    "MonthlyRate",
    "NumCompaniesWorked",
    "Over18",
    "OverTime",
    "PercentSalaryHike",
    "PerformanceRating",
    "RelationshipSatisfaction",
    "StandardHours",
    "StockOptionLevel",
    "TotalWorkingYears",
    "TrainingTimesLastYear",
    "WorkLifeBalance",
    "YearsAtCompany",
    "YearsInCurrentRole",
    "YearsSinceLastPromotion",
    "YearsWithCurrManager",
]

CONSTANT_COLUMNS = ["EmployeeCount", "StandardHours", "Over18"]

SATISFACTION_SCALE_COLUMNS = [
    "EnvironmentSatisfaction",
    "JobInvolvement",
    "JobSatisfaction",
    "RelationshipSatisfaction",
    "WorkLifeBalance",
]

NUMERIC_RANGE_RULES = {
    "Age": (18, 100),
    "DailyRate": (0, None),
    "DistanceFromHome": (0, None),
    "Education": (1, 5),
    "EmployeeCount": (1, 1),
    "EmployeeNumber": (1, None),
    "EnvironmentSatisfaction": (1, 4),
    "HourlyRate": (0, None),
    "JobInvolvement": (1, 4),
    "JobLevel": (1, 5),
    "JobSatisfaction": (1, 4),
    "MonthlyIncome": (0, None),
    "MonthlyRate": (0, None),
    "NumCompaniesWorked": (0, None),
    "PercentSalaryHike": (0, None),
    "PerformanceRating": (1, 4),
    "RelationshipSatisfaction": (1, 4),
    "StandardHours": (1, 168),
    "StockOptionLevel": (0, 3),
    "TotalWorkingYears": (0, 70),
    "TrainingTimesLastYear": (0, 50),
    "WorkLifeBalance": (1, 4),
    "YearsAtCompany": (0, 70),
    "YearsInCurrentRole": (0, 70),
    "YearsSinceLastPromotion": (0, 70),
    "YearsWithCurrManager": (0, 70),
}

ALLOWED_CATEGORICAL_VALUES = {
    "Attrition": {"Yes", "No"},
    "OverTime": {"Yes", "No"},
    "Gender": {"Male", "Female"},
    "Over18": {"Y"},
    "Department": {"Sales", "Research & Development", "Human Resources"},
    "BusinessTravel": {"Travel_Rarely", "Travel_Frequently", "Non-Travel"},
    "MaritalStatus": {"Single", "Married", "Divorced"},
}

CATEGORICAL_STANDARDIZATION_MAP = {
    "Department": {
        "Research  Development": "Research & Development",
        "Research and Development": "Research & Development",
        "R&D": "Research & Development",
        "HR": "Human Resources",
    },
    "Attrition": {"yes": "Yes", "YES": "Yes", "no": "No", "NO": "No"},
    "OverTime": {"yes": "Yes", "YES": "Yes", "no": "No", "NO": "No"},
}

# ---------------------------------------------------------------------------
# Documented Dataset Scales
# ---------------------------------------------------------------------------
EDUCATION_MAP = {
    1: "Below College",
    2: "College",
    3: "Bachelor",
    4: "Master",
    5: "Doctor",
}

SATISFACTION_MAP = {
    1: "Low",
    2: "Medium",
    3: "High",
    4: "Very High",
}

WORK_LIFE_BALANCE_MAP = {
    1: "Bad",
    2: "Good",
    3: "Better",
    4: "Best",
}

PERFORMANCE_RATING_MAP = {
    1: "Low",
    2: "Good",
    3: "Excellent",
    4: "Outstanding",
}

# ---------------------------------------------------------------------------
# Feature Engineering Bin Definitions (Documented & Deterministic)
# ---------------------------------------------------------------------------
# Age groups: Under 25 (<25), 25-34, 35-44, 45-54, 55+
AGE_BINS = [0, 24, 34, 44, 54, 150]
AGE_LABELS = ["Under 25", "25–34", "35–44", "45–54", "55+"]

# Tenure groups: <1 yr (0), 1-2 yrs, 3-5 yrs, 6-10 yrs, >10 yrs
TENURE_BINS = [-1, 0, 2, 5, 10, 100]
TENURE_LABELS = [
    "Less than 1 year",
    "1–2 years",
    "3–5 years",
    "6–10 years",
    "More than 10 years",
]

# Salary bands aligned closely with empirical quartiles ($2,911 / $4,919 / $8,379)
# Low: < $3,000 | Lower-Middle: $3,000-$4,999 | Upper-Middle: $5,000-$8,999 | High: >= $9,000
SALARY_BINS = [-1, 2999, 4999, 8999, 1_000_000]
SALARY_LABELS = ["Low", "Lower-Middle", "Upper-Middle", "High"]

# Experience categories based on TotalWorkingYears
EXPERIENCE_BINS = [-1, 2, 7, 15, 100]
EXPERIENCE_LABELS = [
    "Early Career (0–2 yrs)",
    "Developing (3–7 yrs)",
    "Experienced (8–15 yrs)",
    "Veteran (16+ yrs)",
]

# Small sample size threshold for flagging group comparisons
SMALL_GROUP_THRESHOLD = 50
