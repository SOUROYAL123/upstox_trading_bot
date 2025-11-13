from smtplib import SMTP
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

class NotificationManager:
    def __init__(self, email_config):
        self.email_config = email_config
        self.logger = logging.getLogger(__name__)

    def send_email(self, subject, body):
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['from']
            msg['To'] = self.email_config['to']
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain'))

            with SMTP(self.email_config['smtp_server'], self.email_config['smtp_port']) as server:
                server.starttls()
                server.login(self.email_config['from'], self.email_config['password'])
                server.send_message(msg)

            self.logger.info(f"Email sent: {subject}")
        except Exception as e:
            self.logger.error(f"Failed to send email: {e}")

    def notify_trade_execution(self, signal, result):
        subject = f"Trade Executed: {signal.action.value} {signal.symbol}"
        body = (f"Trade Details:\n"
                f"Symbol: {signal.symbol}\n"
                f"Action: {signal.action.value}\n"
                f"Quantity: {signal.quantity}\n"
                f"Entry Price: ₹{signal.entry_price:.2f}\n"
                f"Execution Result: {result.get('message', 'Unknown error')}\n"
                f"Order ID: {result.get('order_id', 'N/A')}")
        self.send_email(subject, body)

    def notify_alert(self, message):
        subject = "Trading Alert"
        self.send_email(subject, message)