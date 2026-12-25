@echo off
cd /d "%~dp0"
where opencode >nul 2>&1 || (echo OpenCode CLI not found & exit /b 1)
call opencode
