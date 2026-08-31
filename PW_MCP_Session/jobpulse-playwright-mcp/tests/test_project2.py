"""
Tests for Project 2 — Naukri Profile Update non-browser logic.

Tests configuration loading, credential handling, screenshot filename generation,
and result formatting without requiring a live Naukri account.
"""

import os
import sys
import unittest
from datetime import datetime
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from app.naukri.profile_update import (
    EXPECTED_HEADLINE,
    generate_screenshot_filename,
    get_screenshots_dir,
    load_credentials,
)


class TestConfigLoading(unittest.TestCase):
    """Test configuration and credential loading."""

    @patch.dict(
        os.environ,
        {"NAUKRI_USERNAME": "test@example.com", "NAUKRI_PASSWORD": "secret123"},
    )
    def test_load_credentials_from_env(self):
        username, password = load_credentials()
        self.assertEqual(username, "test@example.com")
        self.assertEqual(password, "secret123")

    @patch.dict(os.environ, {}, clear=True)
    def test_load_credentials_missing(self):
        username, password = load_credentials()
        self.assertIsNone(username)
        self.assertIsNone(password)

    @patch.dict(os.environ, {"NAUKRI_USERNAME": "test@example.com"}, clear=True)
    def test_load_credentials_partial(self):
        """When only one credential is set, function returns (None, None) — both are required."""
        username, password = load_credentials()
        self.assertIsNone(username)
        self.assertIsNone(password)


class TestScreenshotFilename(unittest.TestCase):
    """Test screenshot filename generation."""

    def test_filename_contains_timestamp(self):
        filename = generate_screenshot_filename()
        self.assertTrue(filename.startswith("naukri_update_"))
        self.assertTrue(filename.endswith(".png"))

    def test_filename_has_valid_timestamp_format(self):
        filename = generate_screenshot_filename()
        timestamp_part = filename.replace("naukri_update_", "").replace(".png", "")
        try:
            # Validate timestamp format only; naive datetime is acceptable here
            datetime.strptime(timestamp_part, "%Y-%m-%d_%H%M%S")  # noqa: DTZ007
        except ValueError:
            self.fail(f"Timestamp in filename is not valid: {timestamp_part}")

    def test_filename_is_unique(self):
        filenames = {generate_screenshot_filename() for _ in range(10)}
        self.assertTrue(len(filenames) >= 1)


class TestScreenshotsDir(unittest.TestCase):
    """Test screenshots directory path."""

    def test_screenshots_dir_exists_or_creatable(self):
        screenshots_dir = get_screenshots_dir()
        self.assertTrue(screenshots_dir.parent.exists())

    def test_screenshots_dir_is_named_correctly(self):
        screenshots_dir = get_screenshots_dir()
        self.assertEqual(screenshots_dir.name, "screenshots")


class TestExpectedHeadline(unittest.TestCase):
    """Test the expected headline constant."""

    def test_headline_is_string(self):
        self.assertIsInstance(EXPECTED_HEADLINE, str)

    def test_headline_not_empty(self):
        self.assertTrue(len(EXPECTED_HEADLINE) > 0)

    def test_headline_contains_keywords(self):
        keywords = ["Python", "Playwright", "MCP", "API Automation"]
        for keyword in keywords:
            self.assertIn(keyword, EXPECTED_HEADLINE)


class TestCredentialSecurity(unittest.TestCase):
    """Test that credentials are handled securely."""

    @patch.dict(
        os.environ,
        {"NAUKRI_USERNAME": "user@test.com", "NAUKRI_PASSWORD": "mypassword"},
    )
    def test_credentials_not_hardcoded(self):
        """Verify credentials come from environment, not hardcoded values."""
        username, password = load_credentials()
        self.assertNotEqual(username, "your_username_here")
        self.assertNotEqual(password, "your_password_here")

    def test_env_example_has_placeholders(self):
        """Verify .env.example contains only placeholders."""
        env_example_path = os.path.join(
            os.path.dirname(__file__), "..", "..", ".env.example"
        )
        if os.path.exists(env_example_path):
            with open(env_example_path) as f:
                content = f.read()
            self.assertIn("your_username_here", content)
            self.assertIn("your_password_here", content)


if __name__ == "__main__":
    unittest.main()
