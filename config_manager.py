#!/usr/bin/env python3
"""
🏆 UNIFIED CONFIGURATION MANAGEMENT SYSTEM
Handles all configuration settings, environment variables, and profiles
Replaces hardcoded paths and scattered configuration
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from dataclasses import dataclass, asdict

# ============================================================================
# CONFIGURATION PATHS - RELATIVE AND PORTABLE
# ============================================================================

PROJECT_ROOT = Path(__file__).parent.absolute()
ENV_FILE = PROJECT_ROOT / ".env"
LOG_DIR = PROJECT_ROOT / "logs"
DATA_DIR = PROJECT_ROOT / "data"
BACKUP_DIR = PROJECT_ROOT / "backups"
CONFIG_DIR = PROJECT_ROOT / "config"

# Create directories if they don't exist
for directory in [LOG_DIR, DATA_DIR, BACKUP_DIR, CONFIG_DIR]:
    directory.mkdir(exist_ok=True)

# ============================================================================
# CONFIGURATION DATA CLASSES
# ============================================================================

@dataclass
class APIConfig:
    """Broker API Configuration"""
    api_key: str
    api_secret: str
    access_token: str
    user_id: str
    base_url: str = "https://api.upstox.com/v2"
    timeout: int = 10
    retry_attempts: int = 3
    retry_delay: float = 1.0

@dataclass
class TradingConfig:
    """Trading Parameters Configuration"""
    mode: str  # "live" or "simulation"
    capital_amount: float
    max_daily_loss: float
    max_daily_profit: float
    max_position_size: float
    max_positions: int
    risk_per_trade: float
    risk_tolerance: float
    min_confidence: float
    trading_start_hour: int
    trading_start_minute: int
    trading_end_hour: int
    trading_end_minute: int
    cycle_interval_sec: int
    auto_squareoff_hour: int = 15
    auto_squareoff_minute: int = 5

@dataclass
class SecurityConfig:
    """Security Configuration"""
    encryption_key: str = ""
    api_rate_limit: int = 100
    allowed_ips: str = "127.0.0.1"
    enable_ssl_verify: bool = True
    token_refresh_interval: int = 3600  # 1 hour

@dataclass
class MonitoringConfig:
    """Monitoring and Alerts Configuration"""
    smtp_server: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    alert_email: str = ""
    slack_webhook_url: str = ""
    discord_webhook_url: str = ""
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    enable_email_alerts: bool = False
    enable_slack_alerts: bool = False
    enable_discord_alerts: bool = False
    enable_telegram_alerts: bool = False

@dataclass
class DatabaseConfig:
    """Database Configuration"""
    path: str
    enable_backup: bool = True
    backup_interval_hours: int = 1
    enable_indexing: bool = True
    connection_timeout: int = 30
    enable_connection_pooling: bool = True
    max_pool_size: int = 5

@dataclass
class LoggingConfig:
    """Logging Configuration"""
    level: str = "INFO"
    log_dir: str = ""
    rotation_days: int = 30
    backup_retention_days: int = 90
    enable_console_logging: bool = True
    enable_file_logging: bool = True
    enable_structured_logging: bool = True

@dataclass
class FeatureConfig:
    """Advanced Features Configuration"""
    enable_ai_features: bool = False
    enable_alternative_data: bool = False
    enable_real_time_streaming: bool = False
    enable_advanced_risk_management: bool = True
    enable_trailing_stops: bool = True
    enable_position_scaling: bool = True
    enable_portfolio_hedging: bool = False
    enable_sector_diversification: bool = True

# ============================================================================
# MAIN CONFIGURATION CLASS
# ============================================================================

class Config:
    """Unified Configuration Manager"""

    def __init__(self, env_file: Optional[Path] = None, profile: str = "default"):
        """
        Initialize configuration from environment variables and files

        Args:
            env_file: Path to .env file
            profile: Configuration profile (default, aggressive, conservative)
        """
        self.env_file = env_file or ENV_FILE
        self.profile = profile
        self.logger = None

        # Load environment variables
        self._load_env()

        # Initialize configuration objects
        self.api = self._load_api_config()
        self.trading = self._load_trading_config()
        self.security = self._load_security_config()
        self.monitoring = self._load_monitoring_config()
        self.database = self._load_database_config()
        self.logging = self._load_logging_config()
        self.features = self._load_feature_config()

    def _load_env(self):
        """Load environment variables from .env file"""
        if self.env_file.exists():
            load_dotenv(self.env_file, override=True)
        else:
            print(f"⚠️  Warning: .env file not found at {self.env_file}")

    def _load_api_config(self) -> APIConfig:
        """Load API configuration"""
        return APIConfig(
            api_key=os.getenv("UPSTOX_API_KEY", ""),
            api_secret=os.getenv("UPSTOX_API_SECRET", ""),
            access_token=os.getenv("UPSTOX_ACCESS_TOKEN", ""),
            user_id=os.getenv("UPSTOX_USER_ID", ""),
            timeout=int(os.getenv("API_TIMEOUT", "10")),
            retry_attempts=int(os.getenv("API_RETRY_ATTEMPTS", "3")),
            retry_delay=float(os.getenv("API_RETRY_DELAY", "1.0"))
        )

    def _load_trading_config(self) -> TradingConfig:
        """Load trading configuration"""
        # Apply profile-specific overrides
        profile_config = self._load_profile_config()

        return TradingConfig(
            mode=os.getenv("TRADING_MODE", profile_config.get("mode", "simulation")).lower(),
            capital_amount=float(os.getenv("CAPITAL_AMOUNT", profile_config.get("capital_amount", "50000"))),
            max_daily_loss=float(os.getenv("MAX_DAILY_LOSS", profile_config.get("max_daily_loss", "2500"))),
            max_daily_profit=float(os.getenv("MAX_DAILY_PROFIT", profile_config.get("max_daily_profit", "5000"))),
            max_position_size=float(os.getenv("MAX_POSITION_SIZE", profile_config.get("max_position_size", "8000"))),
            max_positions=int(os.getenv("MAX_POSITIONS", profile_config.get("max_positions", "6"))),
            risk_per_trade=float(os.getenv("RISK_PER_TRADE", profile_config.get("risk_per_trade", "0.03"))),
            risk_tolerance=float(os.getenv("RISK_TOLERANCE", profile_config.get("risk_tolerance", "0.06"))),
            min_confidence=float(os.getenv("MIN_CONFIDENCE", profile_config.get("min_confidence", "0.55"))),
            trading_start_hour=int(os.getenv("TRADING_START_HOUR", "9")),
            trading_start_minute=int(os.getenv("TRADING_START_MINUTE", "30")),
            trading_end_hour=int(os.getenv("TRADING_END_HOUR", "15")),
            trading_end_minute=int(os.getenv("TRADING_END_MINUTE", "15")),
            cycle_interval_sec=int(os.getenv("CYCLE_INTERVAL_SEC", "150")),
            auto_squareoff_hour=int(os.getenv("AUTO_SQUAREOFF_HOUR", "15")),
            auto_squareoff_minute=int(os.getenv("AUTO_SQUAREOFF_MINUTE", "5"))
        )

    def _load_security_config(self) -> SecurityConfig:
        """Load security configuration"""
        return SecurityConfig(
            encryption_key=os.getenv("ENCRYPTION_KEY", ""),
            api_rate_limit=int(os.getenv("API_RATE_LIMIT", "100")),
            allowed_ips=os.getenv("ALLOWED_IPS", "127.0.0.1"),
            enable_ssl_verify=os.getenv("ENABLE_SSL_VERIFY", "true").lower() == "true",
            token_refresh_interval=int(os.getenv("TOKEN_REFRESH_INTERVAL", "3600"))
        )

    def _load_monitoring_config(self) -> MonitoringConfig:
        """Load monitoring configuration"""
        return MonitoringConfig(
            smtp_server=os.getenv("SMTP_SERVER", ""),
            smtp_port=int(os.getenv("SMTP_PORT", "587")),
            smtp_username=os.getenv("SMTP_USERNAME", ""),
            smtp_password=os.getenv("SMTP_PASSWORD", ""),
            alert_email=os.getenv("ALERT_EMAIL", ""),
            slack_webhook_url=os.getenv("SLACK_WEBHOOK_URL", ""),
            discord_webhook_url=os.getenv("DISCORD_WEBHOOK_URL", ""),
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            telegram_chat_id=os.getenv("TELEGRAM_CHAT_ID", ""),
            enable_email_alerts=os.getenv("ENABLE_EMAIL_ALERTS", "false").lower() == "true",
            enable_slack_alerts=os.getenv("ENABLE_SLACK_ALERTS", "false").lower() == "true",
            enable_discord_alerts=os.getenv("ENABLE_DISCORD_ALERTS", "false").lower() == "true",
            enable_telegram_alerts=os.getenv("ENABLE_TELEGRAM_ALERTS", "false").lower() == "true"
        )

    def _load_database_config(self) -> DatabaseConfig:
        """Load database configuration"""
        return DatabaseConfig(
            path=str(DATA_DIR / os.getenv("DATABASE_PATH", "trading_bot.db")),
            enable_backup=os.getenv("ENABLE_BACKUP", "true").lower() == "true",
            backup_interval_hours=int(os.getenv("BACKUP_INTERVAL_HOURS", "1")),
            enable_indexing=os.getenv("ENABLE_INDEXING", "true").lower() == "true",
            connection_timeout=int(os.getenv("DB_TIMEOUT", "30")),
            enable_connection_pooling=os.getenv("ENABLE_CONNECTION_POOLING", "true").lower() == "true",
            max_pool_size=int(os.getenv("MAX_POOL_SIZE", "5"))
        )

    def _load_logging_config(self) -> LoggingConfig:
        """Load logging configuration"""
        return LoggingConfig(
            level=os.getenv("LOG_LEVEL", "INFO"),
            log_dir=str(LOG_DIR),
            rotation_days=int(os.getenv("LOG_ROTATION_DAYS", "30")),
            backup_retention_days=int(os.getenv("BACKUP_RETENTION_DAYS", "90")),
            enable_console_logging=os.getenv("ENABLE_CONSOLE_LOGGING", "true").lower() == "true",
            enable_file_logging=os.getenv("ENABLE_FILE_LOGGING", "true").lower() == "true",
            enable_structured_logging=os.getenv("ENABLE_STRUCTURED_LOGGING", "true").lower() == "true"
        )

    def _load_feature_config(self) -> FeatureConfig:
        """Load feature configuration"""
        return FeatureConfig(
            enable_ai_features=os.getenv("ENABLE_AI_FEATURES", "false").lower() == "true",
            enable_alternative_data=os.getenv("ENABLE_ALTERNATIVE_DATA", "false").lower() == "true",
            enable_real_time_streaming=os.getenv("ENABLE_REAL_TIME_STREAMING", "false").lower() == "true",
            enable_advanced_risk_management=os.getenv("ENABLE_ADVANCED_RISK_MANAGEMENT", "true").lower() == "true",
            enable_trailing_stops=os.getenv("ENABLE_TRAILING_STOPS", "true").lower() == "true",
            enable_position_scaling=os.getenv("ENABLE_POSITION_SCALING", "true").lower() == "true",
            enable_portfolio_hedging=os.getenv("ENABLE_PORTFOLIO_HEDGING", "false").lower() == "true",
            enable_sector_diversification=os.getenv("ENABLE_SECTOR_DIVERSIFICATION", "true").lower() == "true"
        )

    def _load_profile_config(self) -> Dict[str, Any]:
        """Load profile-specific configuration"""
        profile_file = CONFIG_DIR / f"{self.profile}.json"

        default_profiles = {
            "default": {
                "mode": "simulation",
                "capital_amount": 50000,
                "max_daily_loss": 2500,
                "max_daily_profit": 5000,
                "max_position_size": 8000,
                "max_positions": 6,
                "risk_per_trade": 0.03,
                "risk_tolerance": 0.06,
                "min_confidence": 0.55
            },
            "aggressive": {
                "mode": "live",
                "capital_amount": 100000,
                "max_daily_loss": 5000,
                "max_daily_profit": 10000,
                "max_position_size": 16000,
                "max_positions": 10,
                "risk_per_trade": 0.05,
                "risk_tolerance": 0.10,
                "min_confidence": 0.50
            },
            "conservative": {
                "mode": "live",
                "capital_amount": 25000,
                "max_daily_loss": 1250,
                "max_daily_profit": 2500,
                "max_position_size": 4000,
                "max_positions": 3,
                "risk_per_trade": 0.01,
                "risk_tolerance": 0.02,
                "min_confidence": 0.75
            }
        }

        if profile_file.exists():
            with open(profile_file, 'r') as f:
                return json.load(f)

        return default_profiles.get(self.profile, default_profiles["default"])

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            "api": asdict(self.api),
            "trading": asdict(self.trading),
            "security": asdict(self.security),
            "monitoring": asdict(self.monitoring),
            "database": asdict(self.database),
            "logging": asdict(self.logging),
            "features": asdict(self.features)
        }

    def validate(self) -> tuple[bool, list[str]]:
        """Validate configuration"""
        errors = []

        # Check API configuration
        if not self.api.api_key or not self.api.api_secret:
            errors.append("API credentials missing (API_KEY, API_SECRET)")

        # Check trading configuration
        if self.trading.capital_amount <= 0:
            errors.append("Capital amount must be positive")

        if self.trading.max_daily_loss >= self.trading.capital_amount:
            errors.append("Daily loss limit should be less than capital")

        if self.trading.max_positions <= 0:
            errors.append("Max positions must be positive")

        # Check if database directory exists
        db_dir = Path(self.database.path).parent
        if not db_dir.exists():
            db_dir.mkdir(parents=True, exist_ok=True)

        return len(errors) == 0, errors


# ============================================================================
# GLOBAL CONFIG INSTANCE
# ============================================================================

# Default configuration instance
config = Config(profile=os.getenv("CONFIG_PROFILE", "default"))

# Validate on load
is_valid, validation_errors = config.validate()
if not is_valid:
    print("❌ Configuration validation failed:")
    for error in validation_errors:
        print(f"   - {error}")
else:
    print("✅ Configuration loaded successfully")


if __name__ == "__main__":
    """Test configuration module"""
    print("\n📋 CURRENT CONFIGURATION:")
    print("=" * 80)
    import json
    print(json.dumps(config.to_dict(), indent=2, default=str))
    print("=" * 80)
