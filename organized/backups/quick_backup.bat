@echo off
echo ========================================
echo ULTIMATE DATABASE BACKUP
echo User: SOUROYAL123  
echo Date: %date% %time%
echo ========================================
echo.
echo Starting database backup...
python backup_manager.py --force
echo.
echo Backup process complete!
pause