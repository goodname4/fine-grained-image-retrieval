@echo off
setlocal
cd /d "%~dp0"
set "FGIR_COURSE_PYTHON=%~dp0.venv-abcd-acceptance\Scripts\python.exe"
if not exist "%FGIR_COURSE_PYTHON%" set "FGIR_COURSE_PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%FGIR_COURSE_PYTHON%" (
    echo Run install.cmd first.
    pause
    exit /b 1
)
"%FGIR_COURSE_PYTHON%" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 -- --config artifacts/c-v2/released-pilot-20261201-v1/demo-val/config.json --device cpu
if errorlevel 1 pause
