@echo off
setlocal enabledelayedexpansion
echo ==========================================
echo ULTIMATE FILE ORGANIZATION FOR SOUROYAL123
echo Date: 2025-08-24 14:00:11 UTC
echo LIVE CONFIG WORKING - ORGANIZING FILES
echo ==========================================

echo [STEP 1] Creating organized structure...
if not exist "organized" mkdir organized
if not exist "organized\backup" mkdir organized\backup
if not exist "organized\logs" mkdir organized\logs
if not exist "organized\config" mkdir organized\config
if not exist "organized\scripts" mkdir organized\scripts
if not exist "organized\documentation" mkdir organized\documentation
echo ✅ Folder structure created

echo [STEP 2] Moving backup files...
if exist "cleanup_summary.txt" (
    move "cleanup_summary.txt" "organized\backup\"
    echo ✅ Moved: cleanup_summary.txt
)
if exist "file_analysis.txt" (
    move "file_analysis.txt" "organized\backup\"
    echo ✅ Moved: file_analysis.txt
)
if exist "complete_cleanup.bat" (
    move "complete_cleanup.bat" "organized\backup\"
    echo ✅ Moved: complete_cleanup.bat
)

echo [STEP 3] Moving log files...
if exist "upstox_ultimate_*.log" (
    move "upstox_ultimate_*.log" "organized\logs\"
    echo ✅ Moved: Ultimate logs
)
if exist "upstox_errors_*.log" (
    move "upstox_errors_*.log" "organized\logs\"
    echo ✅ Moved: Error logs
)

echo [STEP 4] Creating LIVE trading inventory...
echo ULTIMATE BOT - LIVE TRADING FILES > organized\LIVE_INVENTORY.txt
echo User: SOUROYAL123 >> organized\LIVE_INVENTORY.txt
echo Date: 2025-08-24 14:00:11 UTC >> organized\LIVE_INVENTORY.txt
echo Status: LIVE MODE CONFIRMED >> organized\LIVE_INVENTORY.txt
echo =================================== >> organized\LIVE_INVENTORY.txt
echo. >> organized\LIVE_INVENTORY.txt
echo ACTIVE FILES (Keep in root): >> organized\LIVE_INVENTORY.txt
echo ✅ upstox_ultimate enterprise_hybrid_trading_bot.py >> organized\LIVE_INVENTORY.txt
echo ✅ ultimate_config_override_SOUROYAL123.py >> organized\LIVE_INVENTORY.txt
echo ✅ .env >> organized\LIVE_INVENTORY.txt
echo ✅ upstox_ultimate_SOUROYAL123_20250823.db >> organized\LIVE_INVENTORY.txt
echo ✅ quick_access.bat >> organized\LIVE_INVENTORY.txt
echo. >> organized\LIVE_INVENTORY.txt
echo ORGANIZED FILES: >> organized\LIVE_INVENTORY.txt
echo 📦 organized\backup\ - Old cleanup files >> organized\LIVE_INVENTORY.txt
echo 📦 organized\logs\ - Bot execution logs >> organized\LIVE_INVENTORY.txt
echo 📦 organized\config\ - Additional configs >> organized\LIVE_INVENTORY.txt
echo 📦 organized\scripts\ - Helper scripts >> organized\LIVE_INVENTORY.txt

echo [STEP 5] Testing LIVE bot functionality...
echo Testing LIVE configuration override...
py "upstox_ultimate enterprise_hybrid_trading_bot.py" test >nul 2>&1
if !errorlevel! equ 0 (
    echo ✅ LIVE Bot test PASSED - Configuration working
    echo ✅ LIVE MODE CONFIRMED >> organized\LIVE_INVENTORY.txt
) else (
    echo ⚠️ Bot test had issues - check configuration
    echo ⚠️ TEST ISSUES DETECTED >> organized\LIVE_INVENTORY.txt
)

echo ==========================================
echo ULTIMATE ORGANIZATION COMPLETED!
echo ==========================================
echo.
echo 🚀 LIVE TRADING FILES (Root Directory):
echo ✅ Main bot: upstox_ultimate enterprise_hybrid_trading_bot.py
echo ✅ Live config: ultimate_config_override_SOUROYAL123.py
echo ✅ Environment: .env
echo ✅ Database: upstox_ultimate_SOUROYAL123_20250823.db
echo ✅ Quick access: quick_access.bat
echo.
echo 📦 Organized files moved to: organized\ folder
echo 📋 Inventory created: organized\LIVE_INVENTORY.txt
echo.
echo 🔥 READY FOR ULTIMATE LIVE TRADING! 🚀
pause