@echo off
setlocal
cd /d "%~dp0"
set "FGIR_COURSE_ASSETS_PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%FGIR_COURSE_ASSETS_PYTHON%" set "FGIR_COURSE_ASSETS_PYTHON=%~dp0.venv-abcd-acceptance\Scripts\python.exe"
if not exist "%FGIR_COURSE_ASSETS_PYTHON%" (
    echo Run install.cmd from this folder first.
    pause
    exit /b 1
)
"%FGIR_COURSE_ASSETS_PYTHON%" scripts\prepare-course-assets.py %*
set "FGIR_COURSE_ASSETS_EXIT=%ERRORLEVEL%"
pause
exit /b %FGIR_COURSE_ASSETS_EXIT%
