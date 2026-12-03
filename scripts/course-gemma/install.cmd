@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\course-gemma\install.ps1"
set "INSTALL_STATUS=%ERRORLEVEL%"
pause
exit /b %INSTALL_STATUS%
