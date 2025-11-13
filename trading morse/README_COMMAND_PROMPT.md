# 📈 NSE 500 Live Trading Bot - Command Prompt Setup Guide

## 🚀 Quick Start for Windows Command Prompt

### Prerequisites
- Windows 10/11
- Python 3.8+ installed
- Internet connection
- Upstox account with API access

---

## 📋 Step-by-Step Installation & Setup

### Step 1: Open Command Prompt as Administrator
```cmd
# Press Win + X and select "Command Prompt (Admin)" or "PowerShell (Admin)"
# Or press Win + R, type "cmd" and press Ctrl+Shift+Enter
```

### Step 2: Navigate to Project Directory
```cmd
# Replace with your actual path
cd "C:\Users\user\Desktop\upstox trading bot\trading morse"

# Verify you're in the correct directory
dir
```

### Step 3: Verify Python Installation
```cmd
# Check Python version
python --version

# If Python not found, try:
python3 --version

# Or check if pip is available
pip --version
```

### Step 4: Install Required Dependencies
```cmd
# Install all required packages
pip install python-dotenv psutil schedule cryptography numpy pandas scikit-learn requests

# If you get permission errors, try:
pip install --user python-dotenv psutil schedule cryptography numpy pandas scikit-learn requests
```

### Step 5: Configure Environment Variables
```cmd
# Copy the template file
copy .env.template .env

# Edit the .env file with your credentials using notepad
notepad .env
```

#### Required .env Configuration:
```env
# Upstox API Configuration
UPSTOX_API_KEY=your_api_key_here
UPSTOX_API_SECRET=your_api_secret_here
UPSTOX_REDIRECT_URI=http://localhost:8080/callback
UPSTOX_ACCESS_TOKEN=your_access_token_here

# Trading Configuration (₹50,000 Optimized)
TRADING_CAPITAL=50000
MAX_DAILY_LOSS=2500
DAILY_PROFIT_TARGET=5000
MAX_POSITION_SIZE=8000
RISK_PER_TRADE=0.02

# Security Settings
ENCRYPTION_KEY=your_32_character_encryption_key_here
API_RATE_LIMIT=100
ENABLE_BACKUP=true
LOG_LEVEL=INFO
```

---

## 🎯 Running the Trading Bot

### Option 1: Run Personalized ₹50K Bot (Recommended)
```cmd
# Run the optimized launcher for ₹50,000 capital
python start_50k_bot.py
```

### Option 2: Run Main Trading Bot
```cmd
# Run the main production bot
python nse500_live_trading_production.py
```

### Option 3: Full Production Deployment
```cmd
# Run the complete deployment script
powershell -ExecutionPolicy Bypass -File deploy.ps1
```

---

## 🔧 Troubleshooting Common Issues

### Python Not Found
```cmd
# Add Python to PATH or use full path
"C:\Python39\python.exe" start_50k_bot.py

# Or install Python from Microsoft Store
winget install Python.Python.3.11
```

### Permission Denied Errors
```cmd
# Run Command Prompt as Administrator
# Right-click Command Prompt → "Run as Administrator"

# Or install packages for current user only
pip install --user package_name
```

### Module Import Errors
```cmd
# Reinstall specific packages
pip uninstall numpy pandas
pip install numpy pandas

# Or upgrade pip first
python -m pip install --upgrade pip
```

### Access Token Issues
```cmd
# The bot will guide you through OAuth process
# Follow the browser login instructions
# Copy the access token to your .env file
```

---

## 📊 Monitoring Your Trading Bot

### View Real-time Logs
```cmd
# In a new Command Prompt window
cd "C:\Users\user\Desktop\upstox trading bot\trading morse"
type logs\trading_*.log

# Or follow logs in real-time (if tail available)
powershell -Command "Get-Content logs\trading_*.log -Wait"
```

### Check Bot Status
```cmd
# Run the monitoring script
python production_monitor.py
```

### View Performance Dashboard
```cmd
# Check trading performance
python -c "from production_monitor import TradingMonitor; tm = TradingMonitor(); tm.generate_daily_report()"
```

---

## 🛡️ Security & Backup

### Manual Backup
```cmd
# Create backup of trading data
python production_backup.py
```

### Encrypt Sensitive Data
```cmd
# The bot automatically encrypts credentials
# Your API keys are never stored in plain text
```

---

## 📈 Your ₹50,000 Trading Configuration

| Parameter | Value | Description |
|-----------|--------|-------------|
| **Trading Capital** | ₹50,000 | Your total investment |
| **Daily Loss Limit** | ₹2,500 (5%) | Maximum daily loss |
| **Profit Target** | ₹5,000 (10%) | Daily profit goal |
| **Max Position** | ₹8,000 | Maximum per trade |
| **Risk Per Trade** | 2% | Conservative risk |

---

## 🚦 Daily Trading Workflow

### Morning Setup (9:00 AM)
```cmd
# 1. Navigate to project directory
cd "C:\Users\user\Desktop\upstox trading bot\trading morse"

# 2. Start the bot
python start_50k_bot.py

# 3. Monitor in separate window
python production_monitor.py
```

### During Market Hours
- Bot trades automatically
- Monitor logs for trade notifications
- Check P&L in real-time

### End of Day (3:30 PM)
```cmd
# Generate daily report
python -c "from production_monitor import TradingMonitor; tm = TradingMonitor(); tm.generate_daily_report()"

# Create backup
python production_backup.py
```

---

## ⚠️ Important Warnings

1. **Capital Protection**: Never risk more than 5% of your capital daily
2. **Market Hours**: Bot only trades during NSE hours (9:15 AM - 3:30 PM)
3. **Internet**: Ensure stable internet connection
4. **Monitoring**: Always monitor the bot during initial days
5. **Backup**: Regular backups are automated but verify them

---

## 📞 Support & Maintenance

### Check Bot Health
```cmd
# System health check
python -c "from production_monitor import check_system_health; check_system_health()"
```

### Update Dependencies
```cmd
# Update all packages
pip install --upgrade python-dotenv psutil schedule cryptography numpy pandas scikit-learn requests
```

### Reset Configuration
```cmd
# Backup current config
copy .env .env.backup

# Reset to template
copy .env.template .env
notepad .env
```

---

## 🎉 Success Indicators

✅ **Bot Started Successfully** - You see "Trading bot initialized with ₹50,000 capital"  
✅ **Market Data Flowing** - Real-time price updates in logs  
✅ **Risk Management Active** - Position size calculations logged  
✅ **Backup System Running** - Automated backups every 30 minutes  
✅ **Monitoring Dashboard** - Performance metrics available  

---

## 💡 Pro Tips

1. **Test First**: Run in paper trading mode before live trading
2. **Small Start**: Begin with smaller capital to test the system
3. **Monitor Closely**: Watch the first few days closely
4. **Regular Updates**: Keep dependencies updated
5. **Backup Strategy**: Multiple backup locations for important data

---

*Your AI-powered trading bot is optimized for ₹50,000 capital with conservative risk management. Trade safely! 📊*
