import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List

from src.utils.config_loader import config
from src.utils.logger import logger
from src.utils.retry import retry


class SMTPSender:
    """SMTP email sender."""

    def __init__(self):
        """Initialize SMTP sender."""
        self.email_config = config.get_email_config()
        self.main_config = config.main_config.get('email', {})

        self.smtp_server = self.email_config['smtp_server']
        self.smtp_port = self.email_config['smtp_port']
        self.username = self.email_config['smtp_username']
        self.password = self.email_config['smtp_password']
        self.recipients = self.email_config['recipients']

        # Validate configuration
        if not all([self.smtp_server, self.username, self.password, self.recipients]):
            raise ValueError("Email configuration is incomplete. Check .env file.")

    @retry(max_attempts=3, delay=5.0, backoff=2.0)
    def send(self, content: Dict[str, str], subject: str = None) -> bool:
        """
        Send email via SMTP.

        Args:
            content: Dictionary with 'html' and 'text' keys
            subject: Email subject (optional)

        Returns:
            True if sent successfully
        """
        if not self.recipients:
            logger.warning("No recipients configured")
            return False

        # Generate subject if not provided
        if not subject:
            from datetime import datetime
            date_str = datetime.now().strftime('%B %d, %Y')
            subject_template = self.main_config.get(
                'subject',
                '📰 Daily Financial News Digest - {date}'
            )
            subject = subject_template.format(date=date_str)

        # Create message
        message = self._create_message(
            subject=subject,
            html_content=content['html'],
            text_content=content['text']
        )

        # Send email
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)

                # Send to all recipients
                for recipient in self.recipients:
                    server.send_message(message, to_addrs=[recipient])
                    logger.info(f"Email sent successfully to {recipient}")

            return True

        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            raise

    def _create_message(
        self,
        subject: str,
        html_content: str,
        text_content: str
    ) -> MIMEMultipart:
        """
        Create email message.

        Args:
            subject: Email subject
            html_content: HTML content
            text_content: Plain text content

        Returns:
            Email message
        """
        # Create message
        message = MIMEMultipart('alternative')
        message['Subject'] = subject
        message['From'] = self._format_from_address()
        message['To'] = ', '.join(self.recipients)

        # Add plain text version
        text_part = MIMEText(text_content, 'plain', 'utf-8')
        message.attach(text_part)

        # Add HTML version
        html_part = MIMEText(html_content, 'html', 'utf-8')
        message.attach(html_part)

        return message

    def _format_from_address(self) -> str:
        """
        Format from address with name.

        Returns:
            Formatted from address
        """
        from_name = self.main_config.get('from_name', 'Financial News Bot')
        return f"{from_name} <{self.username}>"

    def send_test_email(self) -> bool:
        """
        Send a test email to verify configuration.

        Returns:
            True if sent successfully
        """
        test_content = {
            'html': '<html><body><h1>Test Email</h1><p>Your email configuration is working correctly!</p></body></html>',
            'text': 'Test Email\n\nYour email configuration is working correctly!',
        }

        try:
            return self.send(
                content=test_content,
                subject='📧 Test Email - Configuration Verified'
            )
        except Exception as e:
            logger.error(f"Test email failed: {e}")
            return False
