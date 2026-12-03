@echo off
setlocal
cd /d "%~dp0"
set "DEMO_PYTHON=%~dp0.venv-course\Scripts\python.exe"
if not exist "%DEMO_PYTHON%" (
    echo Run install.cmd first.
    pause
    exit /b 1
)
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
set "STREAMLIT_BROWSER_GATHER_USAGE_STATS=false"
set "PYTHONPATH=%~dp0scripts\course-gemma"
"%DEMO_PYTHON%" -m streamlit run "%~dp0scripts\course-gemma\app.py" --server.address 127.0.0.1 --server.port 8502 --server.headless false --client.toolbarMode minimal
if errorlevel 1 pause
