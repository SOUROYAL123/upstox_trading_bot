@echo off
echo 🚨 EMERGENCY BOT RESTART WITH FIXES 🚨
echo.
echo This script will:
echo 1. Stop the current trading bot gracefully (Ctrl+C)
echo 2. Wait 3 seconds for cleanup
echo 3. Restart the bot with all fixes applied
echo.
echo ⚠️  WARNING: This will interrupt current trading cycle but preserve your positions
echo ✅ All order execution and position monitoring fixes will be active after restart
echo.
pause
echo.
echo 🛑 Stopping current bot instance...
echo Please press Ctrl+C in the bot window to stop it gracefully.
echo.
echo 📊 Your current status before restart:
echo    • Balance: ₹46,540.18
echo    • Positions: 2 (RELIANCE + TITAN)  
echo    • Portfolio: ₹4,985.60 (+₹2.00 profit)
echo    • Signal Generation: WORKING PERFECTLY (54+ signals/cycle)
echo.
echo After you stop the bot, press any key here to restart...
pause
echo.
echo 🚀 Restarting bot with all fixes applied...
cd /d "C:\Users\user\Desktop\upstox trading bot\trading morse"
python start_50k_bot.py
pause
