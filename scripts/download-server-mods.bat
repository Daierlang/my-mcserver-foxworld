@echo off
REM One-click wrapper for server mod download (double-click on Windows).
REM Comments are ASCII-only to avoid cmd codepage garbling.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0download-server-mods.ps1" %*
if errorlevel 2 (
  echo.
  echo [ERROR] Some mods failed to download or verify SHA1. See messages above.
) else (
  echo.
  echo [OK] Script finished. Manual-download mods need your attention if listed.
)
echo.
pause
