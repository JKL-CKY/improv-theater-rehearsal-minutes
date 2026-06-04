import os
import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Optional

logger = logging.getLogger(__name__)


class EmailSender:
    def __init__(
        self,
        smtp_host: Optional[str] = None,
        smtp_port: Optional[int] = None,
        smtp_user: Optional[str] = None,
        smtp_password: Optional[str] = None
    ):
        self.smtp_host = smtp_host or os.getenv("SMTP_HOST", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = smtp_user or os.getenv("SMTP_USER")
        self.smtp_password = smtp_password or os.getenv("SMTP_PASSWORD")

    def send_email(
        self,
        to_emails: List[str],
        subject: str,
        markdown_content: str,
        html_content: str,
        cc_emails: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None
    ) -> bool:
        if not self.smtp_user or not self.smtp_password:
            logger.warning("SMTP credentials not configured, skipping email send")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.smtp_user
            msg["To"] = ", ".join(to_emails)
            msg["Subject"] = subject
            
            if cc_emails:
                msg["Cc"] = ", ".join(cc_emails)
            
            part_text = MIMEText(markdown_content, "plain", "utf-8")
            part_html = MIMEText(html_content, "html", "utf-8")
            
            msg.attach(part_text)
            msg.attach(part_html)
            
            if attachments:
                for filepath in attachments:
                    if os.path.exists(filepath):
                        part = MIMEBase("application", "octet-stream")
                        with open(filepath, "rb") as f:
                            part.set_payload(f.read())
                        encoders.encode_base64(part)
                        filename = os.path.basename(filepath)
                        part.add_header(
                            "Content-Disposition",
                            f"attachment; filename= {filename}"
                        )
                        msg.attach(part)
            
            context = ssl.create_default_context()
            
            all_recipients = to_emails + (cc_emails or [])
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.smtp_user, self.smtp_password)
                server.sendmail(self.smtp_user, all_recipients, msg.as_string())
            
            logger.info(f"Email sent successfully to {len(all_recipients)} recipients")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return False

    async def send_email_async(
        self,
        to_emails: List[str],
        subject: str,
        markdown_content: str,
        html_content: str,
        cc_emails: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None
    ) -> bool:
        import aiosmtplib
        
        if not self.smtp_user or not self.smtp_password:
            logger.warning("SMTP credentials not configured, skipping email send")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.smtp_user
            msg["To"] = ", ".join(to_emails)
            msg["Subject"] = subject
            
            if cc_emails:
                msg["Cc"] = ", ".join(cc_emails)
            
            part_text = MIMEText(markdown_content, "plain", "utf-8")
            part_html = MIMEText(html_content, "html", "utf-8")
            
            msg.attach(part_text)
            msg.attach(part_html)
            
            if attachments:
                for filepath in attachments:
                    if os.path.exists(filepath):
                        part = MIMEBase("application", "octet-stream")
                        with open(filepath, "rb") as f:
                            part.set_payload(f.read())
                        encoders.encode_base64(part)
                        filename = os.path.basename(filepath)
                        part.add_header(
                            "Content-Disposition",
                            f"attachment; filename= {filename}"
                        )
                        msg.attach(part)
            
            all_recipients = to_emails + (cc_emails or [])
            
            await aiosmtplib.send(
                msg,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                use_tls=True,
                recipients=all_recipients
            )
            
            logger.info(f"Async email sent successfully to {len(all_recipients)} recipients")
            return True
            
        except Exception as e:
            logger.error(f"Error sending async email: {e}")
            return False
