@echo off
setlocal EnableExtensions DisableDelayedExpansion
python "%~dp0tools\install.py" --upgrade %*
exit /b %errorlevel%
