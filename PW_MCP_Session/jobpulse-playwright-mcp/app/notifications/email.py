"""
Project 3 — Email Notification Component

Generates and sends email notifications for Naukri profile update results.
Separates content generation (testable) from sending (requires SMTP).
"""

import os
import smtplib
from datetime import datetime, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def load_email_config():
    """Load email configuration from environment variables."""
    return {
        "host": os.environ.get("EMAIL_HOST", ""),
        "port": int(os.environ.get("EMAIL_PORT", "587")),
        "username": os.environ.get("EMAIL_USERNAME", ""),
        "password": os.environ.get("EMAIL_PASSWORD", ""),
        "from_addr": os.environ.get("EMAIL_FROM", ""),
        "to_addr": os.environ.get("EMAIL_TO", ""),
    }


def generate_success_content(username, screenshot_path):
    """Generate success email subject and body."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    first_name = username.split("@")[0].split(".")[0].capitalize()
    subject = f"Updated {first_name} Naukri Account"
    body = (
        f"Hello {first_name},\n\n"
        f"Your Naukri account was updated successfully.\n\n"
        f"Date: {date_str}\n"
        f"Status: SUCCESS\n\n"
        f"Profile headline was updated and verified successfully.\n"
        f"A screenshot was also captured.\n\n"
        f"Screenshot:\n{screenshot_path}\n\n"
        f"Thanks,\n{first_name}"
    )
    return subject, body


def generate_failure_content(username, failed_stage, safe_error_message):
    """Generate failure email subject and body."""
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    first_name = username.split("@")[0].split(".")[0].capitalize()
    subject = f"Failed to Update {first_name} Naukri Account"
    body = (
        f"Hello {first_name},\n\n"
        f"The Naukri profile update could not be completed.\n\n"
        f"Date: {date_str}\n"
        f"Status: FAILED\n\n"
        f"Stage:\n{failed_stage}\n\n"
        f"Reason:\n{safe_error_message}\n\n"
        f"Thanks,\n{first_name}"
    )
    return subject, body


def send_email(subject, body, config):
    """Send an email using SMTP. Returns (success: bool, error_message: str | None)."""
    if not config["host"] or not config["username"] or not config["password"]:
        return (
            False,
            "Email configuration incomplete: set EMAIL_HOST, EMAIL_USERNAME, EMAIL_PASSWORD",
        )

    from_addr = config["from_addr"] or config["username"]
    to_addr = config["to_addr"] or config["username"]

    msg = MIMEMultipart()
    msg["From"] = from_addr
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(config["host"], config["port"]) as server:
            server.starttls()
            server.login(config["username"], config["password"])
            server.sendmail(from_addr, to_addr, msg.as_string())
        return True, None
    except smtplib.SMTPAuthenticationError:
        return False, "SMTP authentication failed"
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {e}"
    except OSError as e:
        return False, f"Network error: {e}"


def notify_success(username, screenshot_path):
    """Send a success notification email. Returns (success: bool, error_message: str | None)."""
    config = load_email_config()
    subject, body = generate_success_content(username, screenshot_path)
    return send_email(subject, body, config)


def notify_failure(username, failed_stage, safe_error_message):
    """Send a failure notification email. Returns (success: bool, error_message: str | None)."""
    config = load_email_config()
    subject, body = generate_failure_content(username, failed_stage, safe_error_message)
    return send_email(subject, body, config)
