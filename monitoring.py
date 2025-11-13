#!/usr/bin/env python3
"""
📊 COMPREHENSIVE MONITORING & ALERTING SYSTEM
Supports: Email, Slack, Discord, Telegram
Real-time trade notifications and system health monitoring
"""

import logging
import smtplib
import requests
from typing import Optional, Dict, Any
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dataclasses import dataclass
from config_manager import config

logger = logging.getLogger(__name__)

# ============================================================================
# ALERT TYPES
# ============================================================================

@dataclass
class Alert:
    """Alert message"""
    title: str
    message: str
    level: str  # INFO, WARNING, ERROR, CRITICAL
    timestamp: datetime
    context: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "title": self.title,
            "message": self.message,
            "level": self.level,
            "timestamp": self.timestamp.isoformat(),
            "context": self.context or {}
        }

# ============================================================================
# EMAIL ALERTER
# ============================================================================

class EmailAlerter:
    """Send alerts via email"""

    def __init__(self):
        """Initialize email alerter"""
        self.enabled = config.monitoring.enable_email_alerts
        self.smtp_server = config.monitoring.smtp_server
        self.smtp_port = config.monitoring.smtp_port
        self.username = config.monitoring.smtp_username
        self.password = config.monitoring.smtp_password
        self.from_email = config.monitoring.smtp_username
        self.to_email = config.monitoring.alert_email

        if self.enabled:
            logger.info("Email alerter initialized")

    def send(self, alert: Alert) -> bool:
        """Send email alert"""
        if not self.enabled:
            return False

        try:
            msg = MIMEMultipart()
            msg["From"] = self.from_email
            msg["To"] = self.to_email
            msg["Subject"] = f"[{alert.level}] {alert.title}"

            # Create HTML body
            html_body = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <h2 style="color: #333;">{alert.title}</h2>
                    <p><strong>Level:</strong> {alert.level}</p>
                    <p><strong>Time:</strong> {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><strong>Message:</strong></p>
                    <pre>{alert.message}</pre>
                    {self._context_html(alert.context)}
                </body>
            </html>
            """

            msg.attach(MIMEText(html_body, "html"))

            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)

            logger.info(f"Email alert sent: {alert.title}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            return False

    @staticmethod
    def _context_html(context: Optional[Dict]) -> str:
        """Format context as HTML"""
        if not context:
            return ""

        html = "<p><strong>Context:</strong></p><ul>"
        for key, value in context.items():
            html += f"<li><strong>{key}:</strong> {value}</li>"
        html += "</ul>"
        return html

# ============================================================================
# SLACK ALERTER
# ============================================================================

class SlackAlerter:
    """Send alerts to Slack"""

    def __init__(self):
        """Initialize Slack alerter"""
        self.enabled = config.monitoring.enable_slack_alerts
        self.webhook_url = config.monitoring.slack_webhook_url

        if self.enabled:
            logger.info("Slack alerter initialized")

    def send(self, alert: Alert) -> bool:
        """Send Slack alert"""
        if not self.enabled or not self.webhook_url:
            return False

        try:
            # Color based on level
            color_map = {
                "INFO": "#36a64f",
                "WARNING": "#ff9900",
                "ERROR": "#ff0000",
                "CRITICAL": "#8b0000"
            }

            payload = {
                "attachments": [
                    {
                        "color": color_map.get(alert.level, "#999999"),
                        "title": alert.title,
                        "text": alert.message,
                        "fields": [
                            {
                                "title": "Level",
                                "value": alert.level,
                                "short": True
                            },
                            {
                                "title": "Time",
                                "value": alert.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                                "short": True
                            }
                        ],
                        "footer": "Trading Bot Alert",
                        "ts": int(alert.timestamp.timestamp())
                    }
                ]
            }

            if alert.context:
                fields = []
                for key, value in alert.context.items():
                    fields.append({
                        "title": key,
                        "value": str(value),
                        "short": True
                    })
                payload["attachments"][0]["fields"].extend(fields)

            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()

            logger.info(f"Slack alert sent: {alert.title}")
            return True

        except Exception as e:
            logger.error(f"Failed to send Slack alert: {e}")
            return False

# ============================================================================
# DISCORD ALERTER
# ============================================================================

class DiscordAlerter:
    """Send alerts to Discord"""

    def __init__(self):
        """Initialize Discord alerter"""
        self.enabled = config.monitoring.enable_discord_alerts
        self.webhook_url = config.monitoring.discord_webhook_url

        if self.enabled:
            logger.info("Discord alerter initialized")

    def send(self, alert: Alert) -> bool:
        """Send Discord alert"""
        if not self.enabled or not self.webhook_url:
            return False

        try:
            # Emoji based on level
            emoji_map = {
                "INFO": "ℹ️",
                "WARNING": "⚠️",
                "ERROR": "❌",
                "CRITICAL": "🚨"
            }

            payload = {
                "embeds": [
                    {
                        "title": f"{emoji_map.get(alert.level, '📌')} {alert.title}",
                        "description": alert.message,
                        "color": self._get_color_code(alert.level),
                        "fields": [
                            {
                                "name": "Level",
                                "value": alert.level,
                                "inline": True
                            },
                            {
                                "name": "Time",
                                "value": alert.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                                "inline": True
                            }
                        ],
                        "timestamp": alert.timestamp.isoformat()
                    }
                ]
            }

            if alert.context:
                fields = []
                for key, value in alert.context.items():
                    fields.append({
                        "name": key,
                        "value": str(value),
                        "inline": True
                    })
                payload["embeds"][0]["fields"].extend(fields)

            response = requests.post(self.webhook_url, json=payload, timeout=10)
            response.raise_for_status()

            logger.info(f"Discord alert sent: {alert.title}")
            return True

        except Exception as e:
            logger.error(f"Failed to send Discord alert: {e}")
            return False

    @staticmethod
    def _get_color_code(level: str) -> int:
        """Get Discord color code"""
        color_map = {
            "INFO": 0x36a64f,
            "WARNING": 0xff9900,
            "ERROR": 0xff0000,
            "CRITICAL": 0x8b0000
        }
        return color_map.get(level, 0x999999)

# ============================================================================
# TELEGRAM ALERTER
# ============================================================================

class TelegramAlerter:
    """Send alerts via Telegram"""

    def __init__(self):
        """Initialize Telegram alerter"""
        self.enabled = config.monitoring.enable_telegram_alerts
        self.bot_token = config.monitoring.telegram_bot_token
        self.chat_id = config.monitoring.telegram_chat_id

        if self.enabled:
            logger.info("Telegram alerter initialized")

    def send(self, alert: Alert) -> bool:
        """Send Telegram alert"""
        if not self.enabled or not self.bot_token or not self.chat_id:
            return False

        try:
            emoji_map = {
                "INFO": "ℹ️",
                "WARNING": "⚠️",
                "ERROR": "❌",
                "CRITICAL": "🚨"
            }

            message = f"{emoji_map.get(alert.level, '📌')} *{alert.title}*\n\n"
            message += f"*Level:* {alert.level}\n"
            message += f"*Time:* {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            message += f"```\n{alert.message}\n```"

            if alert.context:
                message += "\n\n*Context:*\n"
                for key, value in alert.context.items():
                    message += f"• *{key}:* {value}\n"

            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "Markdown"
            }

            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()

            logger.info(f"Telegram alert sent: {alert.title}")
            return True

        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
            return False

# ============================================================================
# ALERT MANAGER
# ============================================================================

class AlertManager:
    """Manages all alert channels"""

    def __init__(self):
        """Initialize alert manager"""
        self.email = EmailAlerter()
        self.slack = SlackAlerter()
        self.discord = DiscordAlerter()
        self.telegram = TelegramAlerter()
        self.alert_history = []
        logger.info("Alert manager initialized")

    def send_alert(
        self,
        title: str,
        message: str,
        level: str = "INFO",
        context: Optional[Dict[str, Any]] = None,
        channels: Optional[list] = None
    ) -> bool:
        """
        Send alert to configured channels

        Args:
            title: Alert title
            message: Alert message
            level: Alert level (INFO, WARNING, ERROR, CRITICAL)
            context: Additional context
            channels: Specific channels to send to (None = all enabled)

        Returns:
            True if at least one channel succeeded
        """
        alert = Alert(
            title=title,
            message=message,
            level=level,
            timestamp=datetime.now(),
            context=context
        )

        # Store in history
        self.alert_history.append(alert)
        if len(self.alert_history) > 1000:
            self.alert_history = self.alert_history[-1000:]

        # Determine which channels to use
        if channels is None:
            channels = ["email", "slack", "discord", "telegram"]

        success = False

        if "email" in channels:
            success |= self.email.send(alert)

        if "slack" in channels:
            success |= self.slack.send(alert)

        if "discord" in channels:
            success |= self.discord.send(alert)

        if "telegram" in channels:
            success |= self.telegram.send(alert)

        # Always log
        logger.log(
            getattr(logging, level, logging.INFO),
            f"ALERT: {alert.title} - {alert.message}"
        )

        return success

    def send_trade_alert(self, trade_data: Dict[str, Any]):
        """Send trade execution alert"""
        self.send_alert(
            title=f"Trade Executed: {trade_data.get('symbol', 'UNKNOWN')}",
            message=f"Direction: {trade_data.get('side', 'N/A')}\n"
                   f"Quantity: {trade_data.get('quantity', 'N/A')}\n"
                   f"Price: ₹{trade_data.get('price', 'N/A')}",
            level="INFO",
            context=trade_data
        )

    def send_error_alert(self, error_message: str, context: Optional[Dict] = None):
        """Send error alert"""
        self.send_alert(
            title="Trading Bot Error",
            message=error_message,
            level="ERROR",
            context=context
        )

    def send_risk_alert(self, risk_message: str, context: Optional[Dict] = None):
        """Send risk management alert"""
        self.send_alert(
            title="Risk Alert",
            message=risk_message,
            level="WARNING",
            context=context
        )

    def get_alert_history(self, limit: int = 50) -> list:
        """Get recent alerts"""
        return [alert.to_dict() for alert in self.alert_history[-limit:]]


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

alert_manager = AlertManager()


if __name__ == "__main__":
    """Test monitoring system"""
    print("\n📊 MONITORING & ALERTING SYSTEM TEST")
    print("=" * 80)

    # Test alerts
    print("\n1️⃣  Sending INFO alert...")
    alert_manager.send_alert(
        title="System Test",
        message="This is a test information alert",
        level="INFO",
        context={"test": "value"}
    )

    print("\n2️⃣  Sending WARNING alert...")
    alert_manager.send_alert(
        title="Low Capital Warning",
        message="Current capital is below minimum threshold",
        level="WARNING",
        context={"capital": "₹500", "threshold": "₹1000"}
    )

    print("\n3️⃣  Sending TRADE alert...")
    alert_manager.send_trade_alert({
        "symbol": "RELIANCE",
        "side": "BUY",
        "quantity": 1,
        "price": 2845.50
    })

    print("\n" + "=" * 80)
