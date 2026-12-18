@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
if defined PYTHON (
  "%PYTHON%" "%SCRIPT_DIR%..\lifecycle.py" %*
) else (
  python "%SCRIPT_DIR%..\lifecycle.py" %*
)
exit /b %ERRORLEVEL%
