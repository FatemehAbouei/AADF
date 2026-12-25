@echo off
setlocal EnableExtensions DisableDelayedExpansion
python "%~dp0tools\context.py" %*
exit /b %errorlevel%
