@echo off
echo ========================================
echo ULTIMATE DATABASE BACKUP
echo User: SOUROYAL123  
echo Date: %date% %time%
echo ========================================
echo.
echo Starting database backup...
cd /d "%~dp0"
python backup_manager_fixed.py --force
echo.
echo Backup process complete!
pause