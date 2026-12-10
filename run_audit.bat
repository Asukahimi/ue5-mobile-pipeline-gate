@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "UPROJ=%~1"
if "%UPROJ%"=="" (
    echo Usage: Drag and drop any .uproject onto this .bat, or run:
    echo   run_audit.bat "C:\Path\To\YourProject.uproject"
    pause
    exit /b 1
)
echo [MobilePipelineGate] Running UE5 Headless Read-Only Audit on "%UPROJ%" ...
python scripts\run_ue5_audit.py --uproject "%UPROJ%" --out output\latest_audit
if %errorlevel% neq 0 (
    echo [ERROR] Audit exited with code %errorlevel%.
    pause
    exit /b %errorlevel%
)
echo.
echo [MobilePipelineGate] Opening interactive HTML dashboard...
start "" "output\latest_audit\audit_dashboard.html"
pause
