@echo off
echo ========================================
echo ULTIMATE BOT QUICK ACCESS MENU
echo User: SOUROYAL123  
echo Date: 2025-08-24 12:07:37 UTC
echo ========================================
echo.
echo 1. Start Ultimate Trading Bot
echo 2. Edit Configuration (.env)
echo 3. View Requirements (organized\config)
echo 4. Check Data Files (organized\misc)
echo 5. View Scripts (organized\scripts)
echo 6. Show File Inventory
echo 7. Exit
echo.
set /p choice="Enter your choice (1-7): "

if "%choice%"=="1" (
    echo Starting Ultimate Trading Bot...
    py upstox_ultimate_enterprise_hybrid_trading_bot.py
    goto menu
)
if "%choice%"=="2" (
    echo Opening .env configuration...
    notepad .env
    goto menu
)
if "%choice%"=="3" (
    echo Opening organized config folder...
    explorer organized\config
    goto menu
)
if "%choice%"=="4" (
    echo Opening organized data folder...
    explorer organized\misc
    goto menu
)
if "%choice%"=="5" (
    echo Opening organized scripts folder...
    explorer organized\scripts
    goto menu
)
if "%choice%"=="6" (
    echo Showing file inventory...
    type organized\file_inventory.txt
    pause
    goto menu
)
if "%choice%"=="7" goto end

:menu
echo.
echo Press any key to return to menu...
pause >nul
cls
goto start

:end
echo Goodbye, SOUROYAL123!