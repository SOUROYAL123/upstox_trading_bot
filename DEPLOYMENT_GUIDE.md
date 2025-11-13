# 🚀 Production Trading Bot - Deployment Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Testing](#testing)
5. [Deployment](#deployment)
6. [Monitoring](#monitoring)
7. [Troubleshooting](#troubleshooting)

---

## ✅ Prerequisites

### System Requirements
- **OS**: Windows 10/11, Linux, or macOS
- **Python**: 3.8 or higher
- **RAM**: Minimum 2GB
- **Disk**: 500MB free space
- **Internet**: Stable connection required

### Required Accounts
- ✅ Upstox trading account with API access
- ✅ Active API key and secret
- ✅ (Optional) Telegram bot for alerts

---

## 📦 Installation

### Step 1: Clone/Download Files
```bash
# Create project directory
mkdir trading_bot
cd trading_bot

# Place all files in this directory:
# - production_trading_engine.py
# - test_trading_bot.py
# - .env (create this)
# - instruments.csv (download from Upstox)
```

### Step 2: Install Dependencies
```bash
# Install required packages
pip install python-dotenv requests numpy

# Or use requirements.txt
pip install -r requirements.txt
```

Create `requirements.txt`:
```
python-dotenv==1.0.0
requests==2.31.0
numpy==1.24.0
```

### Step 3: Download Instruments File
1. Visit: https://api.upstox.com/v2/instruments
2. Download `NSE.json.gz`
3. Run the converter (if you have convert_instruments.py):
```bash
python convert_instruments.py
```
4. Verify `instruments.csv` is created with ~2000 NSE stocks

---

## ⚙️ Configuration

### Step 1: Create `.env` File
Create a file named `.env` in the project directory:

```env
# API Credentials
UPSTOX_API_KEY=your_api_key_here
UPSTOX_API_SECRET=your_api_secret_here
UPSTOX_ACCESS_TOKEN=your_access_token_here

# Trading Mode (simulation or live)
TRADING_MODE=simulation

# Capital Settings
CAPITAL_AMOUNT=5000

# Watchlist (comma-separated)
WATCHLIST=RELIANCE,INFY,HDFCBANK,TCS,ICICIBANK

# Risk Management
MAX_DAILY_PROFIT=500
MAX_DAILY_LOSS=200

# Cycle Settings
CYCLE_INTERVAL_SEC=60

# Telegram Alerts (Optional)
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

### Step 2: Get Access Token

#### Option A: Using Upstox Login Flow
1. Visit: https://api.upstox.com/v2/login/authorization/dialog
2. Add your API key and redirect URI
3. Complete authentication
4. Extract access token from response

#### Option B: Using Refresh Token
```python
# refresh_token.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

url = "https://api.upstox.com/v2/login/authorization/token"
data = {
    "code": "YOUR_AUTH_CODE",
    "client_id": os.getenv("UPSTOX_API_KEY"),
    "client_secret": os.getenv("UPSTOX_API_SECRET"),
    "redirect_uri": "YOUR_REDIRECT_URI",
    "grant_type": "authorization_code"
}

response = requests.post(url, data=data)
print(response.json())

# Save the access_token to .env
```

### Step 3: Verify Configuration
```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✅ Config loaded' if os.getenv('UPSTOX_ACCESS_TOKEN') else '❌ Missing token')"
```

---

## 🧪 Testing

### Step 1: Run Unit Tests
```bash
# Run comprehensive test suite
python test_trading_bot.py
```

Expected output:
```
🧪 RUNNING COMPREHENSIVE TEST SUITE
======================================================================
test_database_initialization (__main__.TestDatabaseManager) ... ok
test_save_and_retrieve_position (__main__.TestDatabaseManager) ... ok
...
======================================================================
📊 TEST SUMMARY
======================================================================
Tests Run: 25
✅ Passed: 25
❌ Failed: 0
⚠️ Errors: 0

🎉 ALL TESTS PASSED - Bot is ready for deployment!
```

### Step 2: Run Simulation Test
```bash
# Set to simulation mode in .env
TRADING_MODE=simulation

# Run bot for 5 minutes
timeout 300 python production_trading_engine.py
```

### Step 3: Verify Outputs
Check these files were created:
- ✅ `trading_bot.db` - SQLite database
- ✅ `production_bot.log` - Log file
- ✅ No errors in console

---

## 🚀 Deployment

### Simulation Mode (Recommended First)
```bash
# 1. Ensure .env has:
TRADING_MODE=simulation

# 2. Start bot
python production_trading_engine.py

# 3. Monitor for 1-2 days
# 4. Review logs and performance
```

### Live Mode (After Successful Simulation)
```bash
# 1. Update .env:
TRADING_MODE=live

# 2. Double-check settings:
# - Capital amount is correct
# - Risk limits are appropriate
# - Watchlist is valid

# 3. Start bot (recommended with screen/tmux)
screen -S trading_bot
python production_trading_engine.py

# 4. Detach: Ctrl+A then D
# 5. Reattach: screen -r trading_bot
```

### Run as Background Service (Linux)

Create systemd service file: `/etc/systemd/system/trading-bot.service`
```ini
[Unit]
Description=Production Trading Bot
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/trading_bot
Environment="PATH=/usr/bin:/usr/local/bin"
ExecStart=/usr/bin/python3 production_trading_engine.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable trading-bot
sudo systemctl start trading-bot
sudo systemctl status trading-bot
```

### Run with Auto-Restart (Any OS)
```bash
# Keep bot running with auto-restart
while true; do
    python production_trading_engine.py
    echo "Bot stopped. Restarting in 10 seconds..."
    sleep 10
done
```

---

## 📊 Monitoring

### Dashboard Setup
1. Open `monitoring_dashboard.html` in browser
2. Update JavaScript to connect to your database
3. Refresh automatically or manually

### Log Monitoring
```bash
# Real-time log viewing
tail -f production_bot.log

# Search for errors
grep "ERROR" production_bot.log

# View positions
sqlite3 trading_bot.db "SELECT * FROM positions WHERE status='OPEN';"

# View today's trades
sqlite3 trading_bot.db "SELECT * FROM trades WHERE DATE(timestamp) = DATE('now');"
```

### Key Metrics to Watch
- ✅ **Bot Status**: Should show "RUNNING"
- ✅ **Daily P&L**: Within expected range
- ✅ **Open Positions**: Should not exceed max (3)
- ✅ **API Errors**: Should be minimal
- ✅ **Last Update**: Should be recent (<2 minutes)

### Telegram Alerts (Optional)
1. Create Telegram bot: Talk to @BotFather
2. Get bot token
3. Get your chat ID: Talk to @userinfobot
4. Add to `.env`:
```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_CHAT_ID=123456789
```

You'll receive alerts for:
- 🚀 Bot start/stop
- ✅ Positions opened/closed
- ⚠️ Errors and warnings
- 📊 Daily summary

---

## 🔧 Troubleshooting

### Issue: "No UPSTOX_ACCESS_TOKEN found"
**Solution**: 
- Verify `.env` file exists in same directory
- Check token is not expired (24-hour validity)
- Regenerate token if needed

### Issue: "No instruments loaded"
**Solution**:
- Download fresh `instruments.csv` from Upstox
- Verify CSV has columns: `trading_symbol`, `instrument_key`
- Check file is in same directory as bot

### Issue: "API connection failed"
**Solution**:
- Check internet connection
- Verify token is valid
- Check Upstox API status: https://upstox.com/status
- Try refreshing access token

### Issue: "Database locked"
**Solution**:
```bash
# Stop all bot instances
pkill -f production_trading_engine.py

# Remove lock
rm trading_bot.db-journal

# Restart bot
python production_trading_engine.py
```

### Issue: "Orders not executing"
**Solution**:
- Check if market is open (9:15 AM - 3:30 PM)
- Verify sufficient balance
- Check instrument keys are correct
- Review API error messages in logs

### Issue: "Bot keeps stopping"
**Solution**:
- Check logs for error messages
- Verify all dependencies installed
- Test with simulation mode first
- Check system resources (CPU, RAM, disk)

### Issue: "Wrong prices being fetched"
**Solution**:
- Verify instrument keys match symbol
- Check market is open
- Validate API response in logs
- Test individual symbols

---

## 📈 Performance Optimization

### 1. Database Optimization
```python
# Add indexes for faster queries
sqlite3 trading_bot.db << EOF
CREATE INDEX IF NOT EXISTS idx_positions_status ON positions(status);
CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp);
CREATE INDEX IF NOT EXISTS idx_health_timestamp ON health_logs(timestamp);
EOF
```

### 2. Reduce API Calls
- Increase `CYCLE_INTERVAL_SEC` to 90-120 seconds
- Batch position updates
- Cache static data

### 3. Log Rotation
```bash
# Compress old logs
gzip production_bot.log.1

# Delete logs older than 30 days
find . -name "*.log.*" -mtime +30 -delete
```

---

## 🛡️ Security Best Practices

1. **Never commit `.env` to version control**
   ```bash
   echo ".env" >> .gitignore
   ```

2. **Use file permissions** (Linux/macOS)
   ```bash
   chmod 600 .env
   chmod 600 trading_bot.db
   ```

3. **Rotate access tokens regularly**
   - Set reminder to refresh every 20 hours
   - Automate with cron job

4. **Monitor for unauthorized access**
   - Check Upstox login history
   - Review API usage patterns

5. **Backup database daily**
   ```bash
   # Add to crontab: 0 2 * * *
   sqlite3 trading_bot.db ".backup backup_$(date +%Y%m%d).db"
   ```

---

## 📞 Support

### Getting Help
- Review logs: `production_bot.log`
- Check database: `trading_bot.db`
- Test in simulation mode first
- Review Upstox API docs: https://upstox.com/developer/api-documentation

### Common Commands Cheat Sheet
```bash
# Start bot
python production_trading_engine.py

# Run tests
python test_trading_bot.py

# View positions
sqlite3 trading_bot.db "SELECT symbol, side, quantity, unrealized_pnl FROM positions WHERE status='OPEN';"

# View today's P&L
sqlite3 trading_bot.db "SELECT SUM(pnl) FROM trades WHERE DATE(timestamp)=DATE('now');"

# Check health
sqlite3 trading_bot.db "SELECT * FROM health_logs ORDER BY timestamp DESC LIMIT 10;"

# Stop bot gracefully
# Press Ctrl+C once (not multiple times!)
```

---

## ✅ Pre-Launch Checklist

Before going live, verify:
- [ ] All tests passing (100%)
- [ ] Ran in simulation for 2+ days successfully
- [ ] `.env` configured correctly
- [ ] Instruments file is current (<7 days old)
- [ ] Access token is fresh
- [ ] Risk limits are appropriate for your capital
- [ ] Watchlist contains liquid stocks only
- [ ] Market hours are correct for your timezone
- [ ] Monitoring dashboard accessible
- [ ] Telegram alerts working (if enabled)
- [ ] Backup strategy in place
- [ ] Emergency stop procedure documented

---

**Good luck! Trade safely and responsibly.** 🎯

Remember: **Start with simulation mode and small capital!**