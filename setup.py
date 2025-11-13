#!/usr/bin/env python3
"""
🔧 AUTOMATED SETUP SCRIPT
Sets up the production trading bot environment
"""

import os
import sys
import subprocess
import sqlite3
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def check_python_version():
    """Check Python version"""
    print_header("🐍 Checking Python Version")
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        return False
    
    print("✅ Python version OK")
    return True

def install_dependencies():
    """Install required packages"""
    print_header("📦 Installing Dependencies")
    
    packages = [
        'python-dotenv',
        'requests',
        'numpy'
    ]
    
    for package in packages:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
            return False
    
    return True

def create_env_template():
    """Create .env template file"""
    print_header("📝 Creating .env Template")
    
    env_template = """# ============================================================
# TRADING BOT CONFIGURATION
# ============================================================

# API Credentials (Get from Upstox Developer Console)
UPSTOX_API_KEY=your_api_key_here
UPSTOX_API_SECRET=your_api_secret_here
UPSTOX_ACCESS_TOKEN=your_access_token_here

# Trading Mode: "simulation" for testing, "live" for real trading
TRADING_MODE=simulation

# Capital Settings
CAPITAL_AMOUNT=5000

# Watchlist (comma-separated symbols, no spaces)
WATCHLIST=RELIANCE,INFY,HDFCBANK,TCS,ICICIBANK

# Risk Management
MAX_DAILY_PROFIT=500
MAX_DAILY_LOSS=200

# Trading Cycle Interval (seconds)
CYCLE_INTERVAL_SEC=60

# Telegram Alerts (Optional - leave empty to disable)
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=

# Advanced Settings (Don't change unless you know what you're doing)
MAX_POSITIONS=3
STOP_LOSS_PERCENT=1.5
TAKE_PROFIT_PERCENT=3.0
"""
    
    if os.path.exists('.env'):
        print("⚠️  .env file already exists")
        response = input("Overwrite? (y/N): ").lower()
        if response != 'y':
            print("Skipping .env creation")
            return True
    
    try:
        with open('.env', 'w') as f:
            f.write(env_template)
        print("✅ .env template created")
        print("⚠️  IMPORTANT: Edit .env and add your Upstox credentials!")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env: {e}")
        return False

def check_instruments_file():
    """Check if instruments.csv exists"""
    print_header("📊 Checking Instruments File")
    
    if os.path.exists('instruments.csv'):
        print("✅ instruments.csv found")
        
        # Check file size and content
        try:
            with open('instruments.csv', 'r') as f:
                lines = f.readlines()
                if len(lines) > 100:
                    print(f"   {len(lines)-1} instruments loaded")
                    return True
                else:
                    print("⚠️  instruments.csv seems incomplete")
        except Exception as e:
            print(f"⚠️  Error reading instruments.csv: {e}")
    
    print("\n❌ instruments.csv not found or incomplete")
    print("\nDownload Instructions:")
    print("1. Visit: https://api.upstox.com/v2/instruments")
    print("2. Download NSE.json.gz")
    print("3. Run: python convert_instruments.py")
    print("4. Verify instruments.csv is created")
    print("\nOr create manually with columns: trading_symbol, instrument_key")
    
    return False

def create_directories():
    """Create necessary directories"""
    print_header("📁 Creating Directories")
    
    dirs = ['logs', 'backups', 'data']
    
    for directory in dirs:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created {directory}/")
    
    return True

def initialize_database():
    """Initialize SQLite database"""
    print_header("🗄️  Initializing Database")
    
    try:
        # Test database creation
        conn = sqlite3.connect('trading_bot.db')
        c = conn.cursor()
        
        # Create test table
        c.execute('''CREATE TABLE IF NOT EXISTS setup_test (
            id INTEGER PRIMARY KEY,
            timestamp TEXT
        )''')
        
        c.execute("INSERT INTO setup_test VALUES (1, datetime('now'))")
        conn.commit()
        
        # Verify
        c.execute("SELECT * FROM setup_test")
        result = c.fetchone()
        
        conn.close()
        
        if result:
            print("✅ Database initialized")
            return True
        else:
            print("❌ Database verification failed")
            return False
            
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

def create_startup_script():
    """Create startup scripts"""
    print_header("🚀 Creating Startup Scripts")
    
    # Windows batch file
    windows_script = """@echo off
echo Starting Trading Bot...
python production_trading_engine.py
pause
"""
    
    # Linux/Mac shell script
    unix_script = """#!/bin/bash
echo "Starting Trading Bot..."
python3 production_trading_engine.py
"""
    
    try:
        with open('start_bot.bat', 'w') as f:
            f.write(windows_script)
        print("✅ Created start_bot.bat (Windows)")
        
        with open('start_bot.sh', 'w') as f:
            f.write(unix_script)
        os.chmod('start_bot.sh', 0o755)
        print("✅ Created start_bot.sh (Linux/Mac)")
        
        return True
    except Exception as e:
        print(f"⚠️  Error creating startup scripts: {e}")
        return True  # Non-critical

def verify_files():
    """Verify all required files exist"""
    print_header("📋 Verifying Files")
    
    required_files = {
        'production_trading_engine.py': 'Main trading engine',
        'test_trading_bot.py': 'Test suite',
        '.env': 'Configuration file'
    }
    
    optional_files = {
        'instruments.csv': 'Instruments database',
        'convert_instruments.py': 'Instrument converter',
        'monitoring_dashboard.html': 'Web dashboard'
    }
    
    all_ok = True
    
    print("\nRequired Files:")
    for file, description in required_files.items():
        if os.path.exists(file):
            print(f"✅ {file:<35} - {description}")
        else:
            print(f"❌ {file:<35} - {description} (MISSING)")
            all_ok = False
    
    print("\nOptional Files:")
    for file, description in optional_files.items():
        if os.path.exists(file):
            print(f"✅ {file:<35} - {description}")
        else:
            print(f"⚠️  {file:<35} - {description} (Not found)")
    
    return all_ok

def run_tests():
    """Run test suite"""
    print_header("🧪 Running Tests")
    
    if not os.path.exists('test_trading_bot.py'):
        print("⚠️  Test file not found, skipping tests")
        return True
    
    print("Running test suite...")
    try:
        result = subprocess.run(
            [sys.executable, 'test_trading_bot.py'],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            print("✅ All tests passed")
            return True
        else:
            print("⚠️  Some tests failed")
            print(result.stdout)
            return False
            
    except subprocess.TimeoutExpired:
        print("⚠️  Tests timed out")
        return False
    except Exception as e:
        print(f"⚠️  Error running tests: {e}")
        return False

def print_next_steps():
    """Print next steps for user"""
    print_header("🎯 Next Steps")
    
    steps = [
        "1. Edit .env file and add your Upstox API credentials",
        "2. Ensure instruments.csv is in the directory",
        "3. Run tests: python test_trading_bot.py",
        "4. Start in simulation mode first: TRADING_MODE=simulation",
        "5. Run the bot: python production_trading_engine.py",
        "6. Monitor using the dashboard: open monitoring_dashboard.html",
        "7. After testing, switch to live mode if satisfied"
    ]
    
    for step in steps:
        print(f"   {step}")
    
    print("\n" + "=" * 70)
    print("  📚 Read DEPLOYMENT_GUIDE.md for detailed instructions")
    print("=" * 70)

def main():
    """Main setup function"""
    print("\n" + "=" * 70)
    print("  🤖 TRADING BOT SETUP WIZARD")
    print("  Version 3.0 - Production Ready")
    print("=" * 70)
    
    steps = [
        ("Checking Python version", check_python_version),
        ("Installing dependencies", install_dependencies),
        ("Creating .env template", create_env_template),
        ("Creating directories", create_directories),
        ("Initializing database", initialize_database),
        ("Creating startup scripts", create_startup_script),
        ("Verifying files", verify_files),
        ("Checking instruments", check_instruments_file),
    ]
    
    success_count = 0
    total_steps = len(steps)
    
    for step_name, step_func in steps:
        try:
            if step_func():
                success_count += 1
            else:
                print(f"\n⚠️  {step_name} had issues but continuing...")
        except Exception as e:
            print(f"\n❌ Error in {step_name}: {e}")
    
    print_header("📊 Setup Summary")
    print(f"Completed: {success_count}/{total_steps} steps")
    
    if success_count == total_steps:
        print("\n🎉 Setup completed successfully!")
        
        # Ask if user wants to run tests
        response = input("\nRun test suite now? (y/N): ").lower()
        if response == 'y':
            run_tests()
    else:
        print("\n⚠️  Setup completed with some warnings")
        print("Review the messages above and fix any issues")
    
    print_next_steps()
    
    print("\n✅ Setup complete! Ready to trade (after configuration).\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)