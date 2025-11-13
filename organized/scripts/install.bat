@echo off
echo ========================================
echo ULTIMATE BOT INSTALLATION DEBUG
echo Current Time: 2025-08-24 03:09:38 UTC  
echo User: SOUROYAL123
echo ========================================

echo Testing pip version...
py -m pip --version

echo Testing internet connectivity...
ping -n 1 pypi.org

echo Clearing pip cache...
py -m pip cache purge

echo Upgrading pip...
py -m pip install --upgrade pip

echo ========================================
echo Installing packages one by one...
echo ========================================

echo [1/6] Installing pandas...
py -m pip install --verbose --timeout 120 pandas
if %errorlevel% neq 0 echo FAILED: pandas installation

echo [2/6] Installing numpy...  
py -m pip install --verbose --timeout 120 numpy
if %errorlevel% neq 0 echo FAILED: numpy installation

echo [3/6] Installing requests...
py -m pip install --verbose --timeout 120 requests  
if %errorlevel% neq 0 echo FAILED: requests installation

echo [4/6] Installing python-dotenv...
py -m pip install --verbose --timeout 120 python-dotenv
if %errorlevel% neq 0 echo FAILED: dotenv installation

echo [5/6] Installing telegram bot...
py -m pip install --verbose --timeout 120 python-telegram-bot
if %errorlevel% neq 0 echo FAILED: telegram installation

echo [6/6] Installing upstox...
py -m pip install --verbose --timeout 120 upstox-python-sdk
if %errorlevel% neq 0 echo FAILED: upstox installation

echo ========================================
echo Testing installations...
echo ========================================
py -c "import pandas; print('✅ Pandas:', pandas.__version__)"
py -c "import numpy; print('✅ NumPy:', numpy.__version__)"  
py -c "import requests; print('✅ Requests:', requests.__version__)"
py -c "import dotenv; print('✅ Python-dotenv: OK')"

echo ========================================
echo Installation complete for SOUROYAL123!
echo ========================================
pause