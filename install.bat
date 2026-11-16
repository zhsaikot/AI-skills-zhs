@echo off
setlocal
echo ========================================================
echo   AI Skills Installer for Antigravity / Gemini CLI
echo ========================================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
echo.
pause
