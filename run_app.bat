@echo off
setlocal
cd /d "%~dp0"

echo ==================================================
echo  HR Analytics & Employee Attrition Intelligence
echo ==================================================

if not exist "data\processed\cleaned_hr_data.csv" (
    echo Processed dataset not found. Running analytics pipeline first...
    python main.py
    if errorlevel 1 (
        echo Pipeline failed. Please check Python environment and dataset.
        pause
        exit /b 1
    )
)

echo Launching Streamlit dashboard...
python -m streamlit run app.py
endlocal
