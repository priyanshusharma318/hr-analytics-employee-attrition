"""Main Streamlit entry point for the HR Analytics & Employee Attrition Intelligence Platform."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="HR Analytics & Attrition Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("pages/1_Executive_Overview.py", title="1. Executive HR Overview", icon="📊", default=True),
    st.Page("pages/2_Attrition_Analysis.py", title="2. Attrition Deep Dive", icon="🔍"),
    st.Page("pages/3_Department_Job_Analysis.py", title="3. Department & Job Roles", icon="🏢"),
    st.Page("pages/4_Compensation_Overtime.py", title="4. Compensation & Overtime", icon="💰"),
    st.Page("pages/5_Employee_Satisfaction.py", title="5. Employee Satisfaction", icon="😊"),
    st.Page("pages/6_Tenure_Experience.py", title="6. Tenure & Experience", icon="⏳"),
    st.Page("pages/7_Workforce_Demographics.py", title="7. Workforce Demographics", icon="👥"),
    st.Page("pages/8_Data_Explorer.py", title="8. Data Explorer & Audit", icon="🗂️"),
]

pg = st.navigation(pages)
pg.run()
