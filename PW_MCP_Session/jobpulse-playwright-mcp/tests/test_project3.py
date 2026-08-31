"""
Tests for Project 3 — Email Notification Component.

Tests email content generation and configuration handling
without requiring a real SMTP server or credentials.
"""

import os
import sys
import unittest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.notifications.email import (
    generate_failure_content,
    generate_success_content,
    load_email_config,
    notify_failure,
    notify_success,
    send_email,
)


class TestSuccessContent(unittest.TestCase):
    """Test success email content generation."""

    def test_success_subject_contains_name(self):
        subject, _ = generate_success_content(
            "hareesh.ayyappagarii@gmail.com", "/path/to/screenshot.png"
        )
        self.assertIn("Hareesh", subject)
        self.assertIn("Naukri", subject)

    def test_success_subject_format(self):
        subject, _ = generate_success_content(
            "hareesh@test.com", "/path/to/screenshot.png"
        )
        self.assertEqual(subject, "Updated Hareesh Naukri Account")

    def test_success_body_contains_status(self):
        _, body = generate_success_content(
            "hareesh@test.com", "/path/to/screenshot.png"
        )
        self.assertIn("SUCCESS", body)

    def test_success_body_contains_screenshot_path(self):
        screenshot_path = "/Users/harish/screenshots/naukri_update_2026-08-31.png"
        _, body = generate_success_content("hareesh@test.com", screenshot_path)
        self.assertIn(screenshot_path, body)

    def test_success_body_contains_greeting(self):
        _, body = generate_success_content(
            "hareesh@test.com", "/path/to/screenshot.png"
        )
        self.assertIn("Hello Hareesh", body)

    def test_success_body_contains_date(self):
        _, body = generate_success_content(
            "hareesh@test.com", "/path/to/screenshot.png"
        )
        now = datetime.now(timezone.utc)
        self.assertIn(now.strftime("%Y-%m-%d"), body)


class TestFailureContent(unittest.TestCase):
    """Test failure email content generation."""

    def test_failure_subject_contains_name(self):
        subject, _ = generate_failure_content(
            "hareesh@test.com", "Authentication", "Login timed out"
        )
        self.assertIn("Hareesh", subject)
        self.assertIn("Failed", subject)

    def test_failure_subject_format(self):
        subject, _ = generate_failure_content(
            "hareesh@test.com", "Authentication", "Login timed out"
        )
        self.assertEqual(subject, "Failed to Update Hareesh Naukri Account")

    def test_failure_body_contains_status(self):
        _, body = generate_failure_content(
            "hareesh@test.com", "Authentication", "Login timed out"
        )
        self.assertIn("FAILED", body)

    def test_failure_body_contains_stage(self):
        _, body = generate_failure_content(
            "hareesh@test.com", "Authentication", "Login timed out"
        )
        self.assertIn("Authentication", body)

    def test_failure_body_contains_reason(self):
        _, body = generate_failure_content(
            "hareesh@test.com", "Authentication", "Login timed out"
        )
        self.assertIn("Login timed out", body)

    def test_failure_body_contains_greeting(self):
        _, body = generate_failure_content(
            "hareesh@test.com", "Authentication", "Login timed out"
        )
        self.assertIn("Hello Hareesh", body)


class TestEmailConfig(unittest.TestCase):
    """Test email configuration loading."""

    @patch.dict(
        os.environ,
        {
            "EMAIL_HOST": "smtp.gmail.com",
            "EMAIL_PORT": "587",
            "EMAIL_USERNAME": "test@gmail.com",
            "EMAIL_PASSWORD": "app_password",
            "EMAIL_FROM": "test@gmail.com",
            "EMAIL_TO": "recipient@gmail.com",
        },
    )
    def test_load_complete_config(self):
        config = load_email_config()
        self.assertEqual(config["host"], "smtp.gmail.com")
        self.assertEqual(config["port"], 587)
        self.assertEqual(config["username"], "test@gmail.com")
        self.assertEqual(config["password"], "app_password")
        self.assertEqual(config["from_addr"], "test@gmail.com")
        self.assertEqual(config["to_addr"], "recipient@gmail.com")

    @patch.dict(os.environ, {}, clear=True)
    def test_load_missing_config(self):
        config = load_email_config()
        self.assertEqual(config["host"], "")
        self.assertEqual(config["port"], 587)
        self.assertEqual(config["username"], "")
        self.assertEqual(config["password"], "")


class TestSendEmail(unittest.TestCase):
    """Test email sending with mocked SMTP."""

    @patch("app.notifications.email.smtplib.SMTP")
    def test_send_email_success(self, mock_smtp_class):
        mock_server = MagicMock()
        mock_smtp_class.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp_class.return_value.__exit__ = MagicMock(return_value=False)

        config = {
            "host": "smtp.gmail.com",
            "port": 587,
            "username": "test@gmail.com",
            "password": "app_password",
            "from_addr": "test@gmail.com",
            "to_addr": "recipient@gmail.com",
        }

        success, error = send_email("Test Subject", "Test Body", config)
        self.assertTrue(success)
        self.assertIsNone(error)
        mock_server.login.assert_called_once_with("test@gmail.com", "app_password")
        mock_server.sendmail.assert_called_once()

    def test_send_email_missing_config(self):
        config = {
            "host": "",
            "port": 587,
            "username": "",
            "password": "",
            "from_addr": "",
            "to_addr": "",
        }

        success, error = send_email("Test Subject", "Test Body", config)
        self.assertFalse(success)
        self.assertIn("configuration incomplete", error)


class TestSensitiveValuesNotInContent(unittest.TestCase):
    """Test that sensitive values are not included in email content."""

    def test_password_not_in_success_body(self):
        _, body = generate_success_content(
            "hareesh@test.com", "/path/to/screenshot.png"
        )
        self.assertNotIn("password", body.lower())
        self.assertNotIn("secret", body.lower())

    def test_password_not_in_failure_body(self):
        _, body = generate_failure_content(
            "hareesh@test.com", "Authentication", "Wrong password provided"
        )
        self.assertNotIn("asdfghde3#naukri", body)

    def test_credentials_not_in_subject(self):
        subject, _ = generate_success_content(
            "hareesh@test.com", "/path/to/screenshot.png"
        )
        self.assertNotIn("@", subject)


class TestNotifyFunctions(unittest.TestCase):
    """Test high-level notify functions with mocked sending."""

    @patch("app.notifications.email.send_email")
    @patch("app.notifications.email.load_email_config")
    def test_notify_success(self, mock_config, mock_send):
        mock_config.return_value = {
            "host": "smtp.gmail.com",
            "port": 587,
            "username": "test@gmail.com",
            "password": "app_password",
            "from_addr": "test@gmail.com",
            "to_addr": "recipient@gmail.com",
        }
        mock_send.return_value = (True, None)

        success, error = notify_success("hareesh@test.com", "/path/to/screenshot.png")
        self.assertTrue(success)
        self.assertIsNone(error)
        mock_send.assert_called_once()

    @patch("app.notifications.email.send_email")
    @patch("app.notifications.email.load_email_config")
    def test_notify_failure(self, mock_config, mock_send):
        mock_config.return_value = {
            "host": "smtp.gmail.com",
            "port": 587,
            "username": "test@gmail.com",
            "password": "app_password",
            "from_addr": "test@gmail.com",
            "to_addr": "recipient@gmail.com",
        }
        mock_send.return_value = (True, None)

        success, error = notify_failure("hareesh@test.com", "Authentication", "Timeout")
        self.assertTrue(success)
        self.assertIsNone(error)
        mock_send.assert_called_once()


if __name__ == "__main__":
    unittest.main()
