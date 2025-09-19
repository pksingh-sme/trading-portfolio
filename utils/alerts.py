"""
Alert and notification utilities
"""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional
import os
from twilio.rest import Client

logger = logging.getLogger(__name__)

class AlertSystem:
    """Handle various types of alerts and notifications"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.email_enabled = config.get('features', {}).get('email_alerts', False)
        self.sms_enabled = config.get('features', {}).get('sms_alerts', False)
        
        # Email settings
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        
        # SMS settings
        self.twilio_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.twilio_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.twilio_phone = os.getenv('TWILIO_PHONE_NUMBER')
    
    def send_email_alert(self, subject: str, body: str, recipient: str) -> bool:
        """Send email alert"""
        if not self.email_enabled or not self.email_address or not self.email_password:
            logger.warning("Email alerts not properly configured")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = recipient
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(self.email_address, self.email_password)
            text = msg.as_string()
            server.sendmail(self.email_address, recipient, text)
            server.quit()
            
            logger.info(f"Email alert sent to {recipient}")
            return True
        except Exception as e:
            logger.error(f"Error sending email alert: {e}")
            return False
    
    def send_sms_alert(self, message: str, recipient: str) -> bool:
        """Send SMS alert using Twilio"""
        if not self.sms_enabled or not self.twilio_sid or not self.twilio_token:
            logger.warning("SMS alerts not properly configured")
            return False
        
        try:
            client = Client(self.twilio_sid, self.twilio_token)
            message = client.messages.create(
                body=message,
                from_=self.twilio_phone,
                to=recipient
            )
            
            logger.info(f"SMS alert sent to {recipient}")
            return True
        except Exception as e:
            logger.error(f"Error sending SMS alert: {e}")
            return False
    
    def send_console_alert(self, message: str) -> None:
        """Send alert to console"""
        logger.info(f"ALERT: {message}")
        print(f"🚨 ALERT: {message}")
    
    def trigger_price_alert(self, symbol: str, current_price: float, change_percent: float, 
                          period: str, recommendation: str) -> None:
        """Trigger price change alert"""
        message = (f"{symbol} {period} change: {change_percent:.2f}% "
                  f"(Current: ${current_price:.2f}) - Recommendation: {recommendation}")
        
        self.send_console_alert(message)
        
        # Send email if enabled
        if self.email_enabled:
            self.send_email_alert(
                f"Price Alert: {symbol}",
                message,
                self.email_address
            )
        
        # Send SMS if enabled
        if self.sms_enabled:
            self.send_sms_alert(message, self.twilio_phone)
    
    def trigger_volume_alert(self, symbol: str, current_volume: float, 
                           avg_volume: float, multiplier: float) -> None:
        """Trigger volume spike alert"""
        message = (f"{symbol} volume spike: {current_volume:,} "
                  f"(>{multiplier}x average of {avg_volume:,})")
        
        self.send_console_alert(message)
        
        # Send email if enabled
        if self.email_enabled:
            self.send_email_alert(
                f"Volume Alert: {symbol}",
                message,
                self.email_address
            )
        
        # Send SMS if enabled
        if self.sms_enabled:
            self.send_sms_alert(message, self.twilio_phone)
    
    def trigger_target_price_alert(self, symbol: str, current_price: float,
                                 target_price: float, direction: str) -> None:
        """Trigger target price alert"""
        message = (f"{symbol} {direction} target price ${target_price:.2f} "
                  f"reached at ${current_price:.2f}")
        
        self.send_console_alert(message)
        
        # Send email if enabled
        if self.email_enabled:
            self.send_email_alert(
                f"Target Price Alert: {symbol}",
                message,
                self.email_address
            )
        
        # Send SMS if enabled
        if self.sms_enabled:
            self.send_sms_alert(message, self.twilio_phone)

if __name__ == "__main__":
    # Example usage
    config = {
        'features': {
            'email_alerts': False,
            'sms_alerts': False
        }
    }
    
    alert_system = AlertSystem(config)
    alert_system.send_console_alert("Test alert message")