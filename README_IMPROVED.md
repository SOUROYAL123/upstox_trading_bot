# 🚀 Upstox Trading Bot - Production Ready

A professional-grade automated trading bot for NSE equities with enterprise-level reliability, error handling, and monitoring.

## ✨ Key Features

### Core Trading
- ✅ Automated trading with technical analysis
- ✅ Multiple strategies (RSI, MACD, Bollinger Bands, Stochastic)
- ✅ Ensemble signal generation for robust decisions
- ✅ Position and trade management
- ✅ Auto square-off at market close
- ✅ Stop-loss and take-profit automation

### Reliability & Safety
- ✅ Circuit breaker pattern for API resilience
- ✅ Automatic retry with exponential backoff
- ✅ Rate limiting to respect API quotas
- ✅ Comprehensive error tracking and recovery
- ✅ Thread-safe database operations
- ✅ Structured logging with rotation

### Configuration & Management
- ✅ Environment-based configuration (no hardcoded values)
- ✅ Multiple profiles (default, aggressive, conservative)
- ✅ Secure token management with auto-refresh
- ✅ Portable project structure (works anywhere)

### Monitoring & Alerts
- ✅ Multi-channel alerts (Email, Slack, Discord, Telegram)
- ✅ Real-time trade notifications
- ✅ Risk management alerts
- ✅ System health monitoring
- ✅ Alert history tracking

### Database & Performance
- ✅ SQLite3 with connection pooling
- ✅ Automatic indexing for fast queries
- ✅ Separate tables for positions, trades, signals, market data
- ✅ Backup and recovery mechanisms

## 📋 Prerequisites

- Python 3.8+
- Upstox API credentials
- (Optional) Email, Slack, Discord, or Telegram for alerts

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
cd upstox_trading_bot

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy and edit .env file
cp .env.example .env
nano .env
```

**Required settings:**
```env
UPSTOX_API_KEY=your_api_key
UPSTOX_API_SECRET=your_api_secret
UPSTOX_ACCESS_TOKEN=your_access_token
UPSTOX_USER_ID=your_user_id
TRADING_MODE=simulation  # Start with simulation!
```

### 3. Test Configuration

```bash
python config.py
```

Should output: ✅ Configuration loaded successfully

### 4. Run in Simulation

```bash
python improved_trading_engine.py
```

### 5. Deploy in Production

Once tested, change `.env`:
```env
TRADING_MODE=live
```

## 📚 Module Overview

### `config.py` - Configuration Management
Central configuration system with profile support.

```python
from config_manager import config
print(config.trading.capital_amount)  # ₹50,000
print(config.database.path)           # data/trading_bot.db
```

### `token_manager.py` - Token Lifecycle
Automatic token refresh and validation.

```python
from token_manager import token_manager
headers = token_manager.get_headers()  # Always fresh token
```

### `error_handler.py` - Error Recovery
Circuit breaker, retry logic, and rate limiting.

```python
from error_handler import retry_with_backoff

@retry_with_backoff(max_retries=3)
def api_call():
    return requests.get(url)
```

### `technical_indicators.py` - TA Analysis
8+ technical indicators with ensemble signals.

```python
from technical_indicators import EnsembleSignalGenerator

ensemble = EnsembleSignalGenerator()
signal, confidence = ensemble.generate_signal(prices)
# Returns: ("BUY", 0.85) or ("SELL", 0.72)
```

### `improved_trading_engine.py` - Main Engine
Complete trading engine with all features.

```python
from improved_trading_engine import ImprovedTradingEngine

engine = ImprovedTradingEngine()
engine.run()
```

### `monitoring.py` - Alerts & Monitoring
Multi-channel alert system.

```python
from monitoring import alert_manager

alert_manager.send_alert(
    title="High Risk",
    message="Daily loss approaching limit",
    level="WARNING"
)
```

## ⚙️ Configuration Profiles

### Default (Recommended for Testing)
```yaml
Mode: simulation
Capital: ₹50,000
Max Daily Loss: ₹2,500 (5%)
Max Daily Profit: ₹5,000 (10%)
Max Positions: 6
Risk Per Trade: 3%
Min Confidence: 55%
```

### Aggressive (High Risk/Reward)
```yaml
Mode: live
Capital: ₹100,000
Max Daily Loss: ₹5,000 (5%)
Max Daily Profit: ₹10,000 (10%)
Max Positions: 10
Risk Per Trade: 5%
Min Confidence: 50%
```

### Conservative (Safe & Steady)
```yaml
Mode: live
Capital: ₹25,000
Max Daily Loss: ₹1,250 (5%)
Max Daily Profit: ₹2,500 (10%)
Max Positions: 3
Risk Per Trade: 1%
Min Confidence: 75%
```

Use profiles:
```bash
# Set in .env
CONFIG_PROFILE=conservative
```

## 📊 Technical Indicators

The bot uses an ensemble approach combining:

1. **RSI (14)** - Momentum, Overbought/Oversold
2. **MACD** - Trend confirmation
3. **Bollinger Bands** - Volatility and support/resistance
4. **Stochastic** - Momentum and reversals
5. **Momentum** - Price change rate
6. **Volume** - Market participation
7. **EMA/SMA** - Trend direction

**Ensemble Voting:**
- BUY signal: 3+ indicators agree
- SELL signal: 3+ indicators agree
- Confidence: Weighted average of indicator strengths

## 🛡️ Risk Management

### Daily Limits
- Max Daily Loss: Stops trading if reached
- Max Daily Profit: Closes all positions if reached
- Max Positions: Won't open more than limit

### Position Limits
- Position Size: Max 16% of capital per position
- Stop Loss: Automatic exit on loss
- Take Profit: Automatic exit on profit

### API Safety
- Circuit Breaker: Opens after 5 API failures
- Rate Limiting: 100 requests per minute
- Retry Logic: 3 retries with exponential backoff
- Timeout: 10 seconds per request

## 📢 Alert Configuration

### Email Alerts
```env
ENABLE_EMAIL_ALERTS=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAIL=alerts@yourcompany.com
```

### Slack Alerts
```env
ENABLE_SLACK_ALERTS=true
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

### Discord Alerts
```env
ENABLE_DISCORD_ALERTS=true
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/YOUR/WEBHOOK
```

### Telegram Alerts
```env
ENABLE_TELEGRAM_ALERTS=true
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

## 📊 Monitoring & Logs

### Log Files
- Location: `logs/` directory
- Format: `trading_bot_YYYYMMDD_HHMMSS.log`
- Rotation: 30 days by default
- Levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

### View Recent Logs
```bash
tail -f logs/trading_bot_*.log
```

### Database
- Location: `data/trading_bot.db`
- Tables: positions, trades, signals, market_data, health_logs
- Backup: Automatic hourly backups to `backups/`

## 🧪 Testing

### Test Configuration
```bash
python config.py
```

### Test Token Manager
```bash
python token_manager.py
```

### Test Error Handling
```bash
python error_handler.py
```

### Test Indicators
```bash
python technical_indicators.py
```

### Test Monitoring
```bash
python monitoring.py
```

## 📈 Performance Monitoring

### Daily P&L
View in database:
```sql
SELECT DATE(exit_time), SUM(pnl) FROM trades GROUP BY DATE(exit_time);
```

### Trade Win Rate
```sql
SELECT COUNT(*) as wins FROM trades WHERE pnl > 0;
SELECT COUNT(*) as losses FROM trades WHERE pnl < 0;
```

### Average Trade Size
```sql
SELECT AVG(ABS(pnl)) as avg_pnl FROM trades;
```

## 🔧 Troubleshooting

### Token Expiration
```
Error: Token expired
Solution: Token refreshes automatically. Check UPSTOX_ACCESS_TOKEN validity.
```

### Circuit Breaker Open
```
Error: Circuit breaker 'API' is OPEN
Solution: API temporarily unavailable. Bot will retry in 60s.
```

### Database Locked
```
Error: Database is locked
Solution: Multiple instances running. Kill other processes.
ps aux | grep improved_trading_engine
kill -9 <pid>
```

### Rate Limit Exceeded
```
Warning: Rate limit reached, waiting Xs
Solution: Normal throttling. Reduce CYCLE_INTERVAL_SEC if needed.
```

### Out of Trading Hours
```
Warning: Outside trading hours
Solution: Bot pauses automatically. Runs 9:30 AM to 3:15 PM IST.
```

## 🚀 Deployment

### Systemd Service (Linux)
```bash
# Create /etc/systemd/system/trading-bot.service
[Unit]
Description=Upstox Trading Bot
After=network.target

[Service]
Type=simple
User=trading
WorkingDirectory=/home/trading/upstox_trading_bot
ExecStart=/usr/bin/python3 /home/trading/upstox_trading_bot/improved_trading_engine.py
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target

# Enable and start
sudo systemctl enable trading-bot
sudo systemctl start trading-bot
```

### Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "improved_trading_engine.py"]
```

## 📝 Development

### Adding Custom Indicators
```python
# In technical_indicators.py
@staticmethod
def custom_indicator(data, period=14):
    # Your logic here
    return IndicatorValue("CUSTOM", value, signal, strength)
```

### Custom Alert Channel
```python
# In monitoring.py
class CustomAlerter:
    def send(self, alert: Alert) -> bool:
        # Your implementation
        pass
```

### Custom Trading Strategy
```python
# Create new strategy class
class MyStrategy:
    def generate_signal(self, market_data):
        # Your logic
        return "BUY" or "SELL" or "HOLD"
```

## ⚖️ Disclaimer

⚠️ **IMPORTANT:**
- This bot trades REAL MONEY when in LIVE mode
- Past performance does not guarantee future results
- Use at your own risk
- Start with SIMULATION mode
- Test thoroughly before going LIVE
- Never risk more than you can afford to lose

## 📞 Support

### Documentation
- [IMPROVEMENTS.md](IMPROVEMENTS.md) - Detailed improvement guide
- [Configuration Guide](CONFIG_GUIDE.md) - All settings explained

### Debugging
```bash
# Enable debug logging
LOG_LEVEL=DEBUG python improved_trading_engine.py

# View error history
python -c "from error_handler import error_tracker; print(error_tracker.get_error_summary())"

# View alert history
python -c "from monitoring import alert_manager; print(alert_manager.get_alert_history())"
```

## 📄 License

MIT License - See LICENSE file

## 🙏 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📞 Acknowledgments

- Upstox API v2 documentation
- Python requests library
- Community contributions

---

**Last Updated:** November 2024
**Status:** Production Ready ✅
**Version:** 3.0
