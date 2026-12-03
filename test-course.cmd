@echo off
setlocal
cd /d "%~dp0"
set "FGIR_COURSE_TEST_PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%FGIR_COURSE_TEST_PYTHON%" set "FGIR_COURSE_TEST_PYTHON=%~dp0.venv-abcd-acceptance\Scripts\python.exe"
if not exist "%FGIR_COURSE_TEST_PYTHON%" (
    echo Run install.cmd from this folder, then run test-course.cmd again.
    exit /b 1
)
"%FGIR_COURSE_TEST_PYTHON%" -m unittest discover -s tests -v
exit /b %ERRORLEVEL%
