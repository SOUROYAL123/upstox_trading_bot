#!/usr/bin/env python3
"""
Trading System Folder Organizer
Author: GitHub Copilot
Date: 2025-08-27
Purpose: Clean up and organize NSE500 trading system files
"""

import os
import shutil
import glob
import json
from datetime import datetime
from pathlib import Path

def organize_trading_system():
    """Organize the trading system files into a logical structure"""
    print("=" * 70)
    print("NSE500 TRADING SYSTEM ORGANIZER")
    print("=" * 70)
    
    # Create directory structure
    dirs = {
        "main": "nse500_trading_system",
        "reports": "nse500_trading_system/reports",
        "backups": "nse500_trading_system/backups",
        "tools": "nse500_trading_system/tools",
        "logs": "nse500_trading_system/logs",
        "data": "nse500_trading_system/data"
    }
    
    # Create directories
    for dir_name in dirs.values():
        os.makedirs(dir_name, exist_ok=True)
        print(f"✅ Created directory: {dir_name}")
    
    # Organize emergency reports (keep only the latest)
    emergency_reports = glob.glob("emergency_trading_report_*.json")
    if emergency_reports:
        latest_report = max(emergency_reports, key=lambda x: x.split('_')[-1])
        shutil.copy(latest_report, os.path.join(dirs["reports"], "latest_emergency_report.json"))
        print(f"✅ Kept latest emergency report: {latest_report}")
        
        # Move others to backups
        for report in emergency_reports:
            if report != latest_report:
                shutil.move(report, os.path.join(dirs["backups"], report))
        print(f"✅ Moved {len(emergency_reports)-1} older emergency reports to backups")
    
    # Organize paper trading reports (keep only the latest)
    paper_reports = glob.glob("paper_trading_report_*.json")
    if paper_reports:
        latest_paper = max(paper_reports, key=lambda x: x.split('_')[-1])
        shutil.copy(latest_paper, os.path.join(dirs["reports"], "latest_paper_trading_report.json"))
        print(f"✅ Kept latest paper trading report: {latest_paper}")
        
        # Move others to backups
        for report in paper_reports:
            if report != latest_paper:
                shutil.move(report, os.path.join(dirs["backups"], report))
        print(f"✅ Moved {len(paper_reports)-1} older paper trading reports to backups")
    
    # Move main script to system directory
    shutil.copy("nse500_signal_generator.py", os.path.join(dirs["main"], "nse500_signal_generator.py"))
    print("✅ Installed main trading bot")
    
    # Move essential utility scripts
    essential_utils = [
        ("simple_position_monitor.py", "position_monitor.py"),
        ("portfolio_viewer.py", "portfolio_viewer.py")
    ]
    
    for src, dst in essential_utils:
        if os.path.exists(src):
            shutil.copy(src, os.path.join(dirs["tools"], dst))
            print(f"✅ Installed utility: {dst}")
    
    # Move backup files
    backup_files = glob.glob("*backup*.py")
    for backup in backup_files:
        shutil.move(backup, os.path.join(dirs["backups"], backup))
    print(f"✅ Moved {len(backup_files)} backup files")
    
    # Move utility scripts
    utility_scripts = [
        "emergency_trading_fix.py",
        "fix_trading_bot_syntax.py", 
        "optimize_trading_bot.py"
    ]
    
    for script in utility_scripts:
        if os.path.exists(script):
            shutil.move(script, os.path.join(dirs["tools"], script))
    print(f"✅ Moved utility scripts to tools directory")
    
    # Create a README file
    readme_content = f"""# NSE500 TRADING SYSTEM

## System Overview
- Main Trading Bot: `nse500_signal_generator.py`
- Emergency Mode: Enabled
- Last Updated: {datetime.now().strftime('%Y-%m-%d')}
- Author: SOUROYAL123

## Directory Structure
- `main/` - Main trading bot executable
- `reports/` - Latest trading reports
- `backups/` - Historical backups and reports
- `tools/` - Utility scripts and tools
- `logs/` - Trading logs
- `data/` - Trading data and symbols

## Quick Start
1. Change to the main directory: `cd nse500_trading_system`
2. Run the trading bot: `python main/nse500_signal_generator.py --mock`
3. View your portfolio: `python tools/portfolio_viewer.py`
4. Monitor positions: `python tools/position_monitor.py`

## Emergency Mode
This system includes emergency capital preservation features that activate
automatically during high volatility or excessive losses.
"""
    
    with open(os.path.join(dirs["main"], "README.md"), "w") as f:
        f.write(readme_content)
    print("✅ Created README file")
    
    # Create .gitignore file
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
*.egg-info/
.installed.cfg
*.egg

# Logs
logs/
*.log

# Runtime data
*.pid
*.seed
*.pid.lock

# Trading system specific
data/symbols/
reports/old/
"""
    
    with open(os.path.join(dirs["main"], ".gitignore"), "w") as f:
        f.write(gitignore_content)
    print("✅ Created .gitignore file")
    
    print("\n" + "=" * 70)
    print("✅ TRADING SYSTEM ORGANIZATION COMPLETE!")
    print("=" * 70)
    print(f"\nSystem installed at: {dirs['main']}")
    print("\nTo use your trading system:")
    print(f"1. cd {dirs['main']}")
    print("2. python nse500_signal_generator.py --mock")
    print("\nUtility tools are available in the tools/ directory")

if __name__ == "__main__":
    organize_trading_system()