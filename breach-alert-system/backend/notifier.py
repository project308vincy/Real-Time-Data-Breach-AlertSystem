"""
Real-Time Alert Dispatcher
Handles Email, SMS, and Push notifications with exponential backoff retry
"""
import smtplib
import ssl
import time
import os
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List
from datetime import datetime
from dotenv import load_dotenv

# Firebase Admin SDK
try:
    import firebase_admin
    from firebase_admin import credentials, messaging
    firebase_available = True
except ImportError:
    firebase_available = False
    print("Firebase Admin SDK not available. Push notifications will be disabled.")

# Twilio
try:
    from twilio.rest import Client
    twilio_available = True
except ImportError:
    twilio_available = False
    print("Twilio not available. SMS notifications will be disabled.")

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NotificationDispatcher:
    def __init__(self):
        self.smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.smtp_user = os.getenv('SMTP_USER')
        self.smtp_pass = os.getenv('SMTP_PASS')
        
        self.twilio_sid = os.getenv('TWILIO_SID')
        self.twilio_token = os.getenv('TWILIO_TOKEN')
        self.twilio_from = os.getenv('TWILIO_FROM')
        
        self.firebase_credentials_path = os.getenv('FIREBASE_CREDENTIALS_JSON')
        
        # Initialize Firebase if credentials provided
        if firebase_available and self.firebase_credentials_path:
            try:
                cred = credentials.Certificate(self.firebase_credentials_path)
                if not firebase_admin._apps:
                    firebase_admin.initialize_app(cred)
                logger.info("Firebase initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Firebase: {e}")
        
        # Initialize Twilio client if credentials provided
        if twilio_available and self.twilio_sid and self.twilio_token:
            try:
                self.twilio_client = Client(self.twilio_sid, self.twilio_token)
                logger.info("Twilio client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Twilio: {e}")
                self.twilio_client = None
        else:
            self.twilio_client = None
    
    def send_email(self, to: str, subject: str, body: str, max_retries: int = 3) -> bool:
        """
        Send email notification with exponential backoff retry
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (HTML supported)
            max_retries: Maximum number of retry attempts
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.smtp_user or not self.smtp_pass:
            logger.error("SMTP credentials not configured")
            return False
        
        for attempt in range(max_retries):
            try:
                message = MIMEMultipart("alternative")
                message["Subject"] = subject
                message["From"] = self.smtp_user
                message["To"] = to
                
                html_part = MIMEText(body, "html")
                message.attach(html_part)
                
                context = ssl.create_default_context()
                with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                    server.starttls(context=context)
                    server.login(self.smtp_user, self.smtp_pass)
                    server.sendmail(self.smtp_user, to, message.as_string())
                
                logger.info(f"Email sent successfully to {to}")
                return True
                
            except Exception as e:
                logger.error(f"Email send attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    delay = 2 ** attempt  # Exponential backoff: 2s, 4s, 8s
                    time.sleep(delay)
        
        logger.error(f"Failed to send email to {to} after {max_retries} attempts")
        return False
    
    def send_sms(self, phone: str, message: str, max_retries: int = 3) -> bool:
        """
        Send SMS notification via Twilio with exponential backoff retry
        
        Args:
            phone: Phone number (E.164 format, e.g., +919876543210)
            message: SMS message body
            max_retries: Maximum number of retry attempts
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.twilio_client or not self.twilio_from:
            logger.error("Twilio not configured")
            return False
        
        for attempt in range(max_retries):
            try:
                message_obj = self.twilio_client.messages.create(
                    body=message,
                    from_=self.twilio_from,
                    to=phone
                )
                logger.info(f"SMS sent successfully to {phone}, SID: {message_obj.sid}")
                return True
                
            except Exception as e:
                logger.error(f"SMS send attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    delay = 2 ** attempt
                    time.sleep(delay)
        
        logger.error(f"Failed to send SMS to {phone} after {max_retries} attempts")
        return False
    
    def send_push(self, token: str, title: str, body: str, max_retries: int = 3) -> bool:
        """
        Send push notification via Firebase Cloud Messaging with exponential backoff retry
        
        Args:
            token: FCM device token
            title: Notification title
            body: Notification body
            max_retries: Maximum number of retry attempts
        
        Returns:
            bool: True if successful, False otherwise
        """
        if not firebase_available:
            logger.error("Firebase Admin SDK not available")
            return False
        
        for attempt in range(max_retries):
            try:
                message = messaging.Message(
                    notification=messaging.Notification(
                        title=title,
                        body=body
                    ),
                    token=token
                )
                
                response = messaging.send(message)
                logger.info(f"Push notification sent successfully, ID: {response}")
                return True
                
            except Exception as e:
                logger.error(f"Push send attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    delay = 2 ** attempt
                    time.sleep(delay)
        
        logger.error(f"Failed to send push notification after {max_retries} attempts")
        return False
    
    def format_breach_alert_email(self, breach_data: dict) -> str:
        """Format breach alert as HTML email"""
        severity_colors = {
            'Critical': '#dc2626',
            'High': '#ea580c',
            'Medium': '#ca8a04',
            'Low': '#16a34a'
        }
        color = severity_colors.get(breach_data.get('severity', 'Medium'), '#ca8a04')
        
        data_classes = breach_data.get('data_classes', [])
        data_classes_html = '<br>'.join([f'• {cls}' for cls in data_classes])
        
        mitigation_actions = breach_data.get('mitigation_actions', [])
        actions_html = '<br>'.join([f'{i+1}. {action}' for i, action in enumerate(mitigation_actions)])
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: {color}; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 20px; background-color: #f9fafb; }}
                .severity {{ font-size: 24px; font-weight: bold; }}
                .section {{ margin: 20px 0; padding: 15px; background-color: white; border-radius: 8px; }}
                .alert {{ border-left: 4px solid {color}; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>⚠️ Data Breach Alert</h1>
                    <p class="severity">Severity: {breach_data.get('severity', 'Medium')}</p>
                </div>
                <div class="content">
                    <div class="section alert">
                        <h2>Breach Details</h2>
                        <p><strong>Breach Name:</strong> {breach_data.get('breach_name', 'Unknown')}</p>
                        <p><strong>Detected:</strong> {breach_data.get('detected_at', 'N/A')}</p>
                        <p><strong>Source:</strong> {breach_data.get('source_type', 'public').title()}</p>
                        <p><strong>Data Types Exposed:</strong></p>
                        {data_classes_html}
                    </div>
                    <div class="section">
                        <h2>🔒 Recommended Actions</h2>
                        {actions_html}
                    </div>
                    <div class="section">
                        <p><em>This alert was generated by the Real-Time Data Breach Alert System for the Legal & Government Ecosystem.</em></p>
                        <p><strong>Reference:</strong> CERT-In Advisory | DPDP Act 2023 Compliance</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        return html
    
    def format_breach_alert_sms(self, breach_data: dict) -> str:
        """Format breach alert as SMS (max 160 chars preferred)"""
        severity = breach_data.get('severity', 'Medium')
        breach_name = breach_data.get('breach_name', 'Unknown')
        
        msg = f"BREACH ALERT [{severity}]: {breach_name}. Your data may be exposed. Check email for details and immediate actions. - GovBreachAlert"
        return msg
    
    def format_breach_alert_push(self, breach_data: dict) -> tuple:
        """Format breach alert as push notification (title, body)"""
        severity = breach_data.get('severity', 'Medium')
        breach_name = breach_data.get('breach_name', 'Unknown')
        
        title = f"🚨 {severity} Severity Breach Alert"
        body = f"Your data was found in {breach_name}. Take immediate action to secure your accounts."
        
        return title, body


# Global instance
notification_dispatcher = NotificationDispatcher()
