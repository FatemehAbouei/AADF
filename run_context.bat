@echo off
setlocal EnableExtensions DisableDelayedExpansion
if "%~1"=="" (
  echo Usage: run_context.bat "project root" [context options]
  exit /b 2
)
python "%~dp0tools\context.py" --root %*
exit /b %errorlevel%
