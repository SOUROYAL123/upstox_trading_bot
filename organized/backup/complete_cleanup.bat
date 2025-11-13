@echo off
setlocal enabledelayedexpansion
echo ==========================================
echo ULTIMATE TRADING BOT COMPLETE CLEANUP
echo User: SOUROYAL123
echo Date: 2025-08-24 12:07:37 UTC
echo ==========================================

echo [STEP 1] Creating directory structure...
if not exist "organized" mkdir organized
if not exist "organized\config" mkdir organized\config
if not exist "organized\scripts" mkdir organized\scripts
if not exist "organized\data" mkdir organized\data
if not exist "organized\logs" mkdir organized\logs
if not exist "organized\backup" mkdir organized\backup
if not exist "organized\archive" mkdir organized\archive
echo ✅ Directory structure created

echo [STEP 2] Moving configuration files...
if exist "requirements.txt" (
    move "requirements.txt" "organized\config\"
    echo ✅ Moved: requirements.txt
)
if exist "INSTRUCTIONS.txt" (
    move "INSTRUCTIONS.txt" "organized\config\"
    echo ✅ Moved: INSTRUCTIONS.txt
)
if exist "Morning routine daily.txt" (
    move "Morning routine daily.txt" "organized\config\"
    echo ✅ Moved: Morning routine daily.txt
)
if exist ".env" (
    copy ".env" "organized\backup\.env_backup"
    echo ✅ Backed up: .env
)

echo [STEP 3] Moving script files...
if exist "install.bat" (
    move "install.bat" "organized\scripts\"
    echo ✅ Moved: install.bat
)
if exist "trading_signals.py" (
    move "trading_signals.py" "organized\scripts\"
    echo ✅ Moved: trading_signals.py
)

echo [STEP 4] Moving data files...
if exist "trading_signals.json" (
    move "trading_signals.json" "organized\data\"
    echo ✅ Moved: trading_signals.json
)
if exist "portfolio_history.json" (
    move "portfolio_history.json" "organized\data\"
    echo ✅ Moved: portfolio_history.json
)

echo [STEP 5] Moving log files...
if exist "*.log" (
    move "*.log" "organized\logs\"
    echo ✅ Moved: log files
) else (
    echo ℹ️  No log files found
)

echo [STEP 6] Creating inventory...
echo ULTIMATE BOT FILE INVENTORY > organized\inventory.txt
echo User: SOUROYAL123 >> organized\inventory.txt
echo Date: 2025-08-24 12:07:37 UTC >> organized\inventory.txt
echo =================================== >> organized\inventory.txt
echo. >> organized\inventory.txt
echo ROOT DIRECTORY (Active Files): >> organized\inventory.txt
dir /b | findstr /v organized >> organized\inventory.txt

echo [STEP 7] Testing bot functionality...
py upstox_ultimate_enterprise_hybrid_trading_bot.py test >nul 2>&1
if !errorlevel! equ 0 (
    echo ✅ Bot test passed - functionality intact
) else (
    echo ⚠️  Bot test had issues - check configuration
)

echo ==========================================
echo CLEANUP COMPLETED FOR SOUROYAL123!
echo ==========================================
echo.
echo Your clean workspace:
echo 🎯 Main bot: upstox_ultimate_enterprise_hybrid_trading_bot.py
echo ⚙️  Configuration: .env
echo 📁 Organized files: organized\ folder
echo.
echo Ready for ultimate trading! 🚀
pause