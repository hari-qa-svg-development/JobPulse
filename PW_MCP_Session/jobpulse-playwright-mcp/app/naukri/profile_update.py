"""
Project 2 — Naukri Profile Headline Update

Updates the Naukri profile headline to a predefined value using Playwright MCP.
Supports authentication via environment variables or an existing browser session.
"""

import os
import random
import sys
from pathlib import Path

# Ensure project root is in path for direct script execution
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import TimeoutError as PlaywrightTimeout
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
    PlaywrightTimeout = None
    PlaywrightError = None

EXPECTED_HEADLINE = (
    "Python Automation Developer | Playwright | MCP | Python | API Automation"
)

NAUKRI_LOGIN_URL = "https://www.naukri.com/nlogin/login"
NAUKRI_PROFILE_URL = "https://www.naukri.com/mnjuser/profile"


def load_credentials():
    """Load credentials from environment variables. Returns (username, password) or (None, None)."""
    username = os.environ.get("NAUKRI_USERNAME")
    password = os.environ.get("NAUKRI_PASSWORD")
    if not username or not password:
        return None, None
    return username, password


def generate_screenshot_filename():
    """Generate a timestamped screenshot filename."""
    from datetime import datetime, timezone

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M%S")
    return f"naukri_update_{timestamp}.png"


def get_screenshots_dir():
    """Get the screenshots directory path."""
    return Path(__file__).parent.parent.parent / "screenshots"


def run_profile_update():
    """
    Main workflow: open browser, authenticate, update headline, verify, screenshot.
    Returns (success: bool, message: str, screenshot_path: str | None).
    """
    results = {
        "browser": False,
        "naukri": False,
        "authentication": False,
        "profile": False,
        "update": False,
        "verification": False,
        "screenshot": False,
    }

    screenshot_path = None
    browser = None
    context = None
    page = None
    playwright = None

    try:
        if sync_playwright is None:
            raise RuntimeError("Playwright not installed")
    except RuntimeError as e:
        return False, f"Playwright not installed: {e}", None

    try:
        # Step 1: Start browser with anti-detection
        print("CHECK: Starting browser...")
        playwright = sync_playwright().start()

        browser = playwright.chromium.launch(
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-accelerated-2d-canvas",
                "--disable-gpu",
                "--window-size=1280,720",
            ],
        )
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            locale="en-US",
            timezone_id="Asia/Kolkata",
        )
        # Override webdriver property
        context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        page = context.new_page()
        results["browser"] = True
        print("  BROWSER: PASS")

        # Step 2: Navigate to Naukri
        print("CHECK: Navigating to Naukri...")
        page.goto(NAUKRI_LOGIN_URL, wait_until="domcontentloaded", timeout=30000)
        results["naukri"] = True
        print("  NAUKRI: PASS")

        # Step 3: Authenticate
        print("CHECK: Authenticating...")
        username, password = load_credentials()

        if username and password:
            try:
                # Wait for page to fully load
                page.wait_for_load_state("networkidle", timeout=15000)

                # Small random delay to seem more human
                page.wait_for_timeout(random.randint(1000, 3000))

                # Take screenshot to debug what page is shown
                debug_path = Path(__file__).parent.parent.parent / "screenshots" / "auth_page.png"
                debug_path.parent.mkdir(exist_ok=True)
                page.screenshot(path=str(debug_path), full_page=True)

                # Try to find login form directly - skip CAPTCHA check as it may false-positive
                login_input = page.locator(
                    "#usernameField, input[name='email'], input[type='email'], "
                    "input[placeholder*='email' i], input[placeholder*='username' i], "
                    "input[placeholder*='mobile' i], input[name='username']"
                )
                login_input.first.wait_for(state="visible", timeout=15000)
                login_input.first.fill(username)

                # Try multiple selector strategies for password field
                password_field = page.locator(
                    "#passwordField, input[name='password'], input[type='password']"
                )
                password_field.first.wait_for(state="visible", timeout=10000)
                password_field.first.fill(password)

                # Try multiple selector strategies for login button
                login_button = page.locator(
                    "button.blue-btn[type='submit'], button:has-text('Login'), "
                    "input[type='submit'], button[type='submit']"
                )
                login_button.first.wait_for(state="visible", timeout=10000)
                login_button.first.click()

                page.wait_for_url("**/mnjuser/**", timeout=15000)
                results["authentication"] = True
                print("  AUTHENTICATION: PASS")
            except PlaywrightTimeout:
                return _build_failure(
                    results,
                    f"Authentication failed: login form not found. Screenshot saved to {debug_path}",
                    browser,
                    playwright,
                )
        else:
            try:
                page.wait_for_url("**/mnjuser/**", timeout=10000)
                results["authentication"] = True
                print("  AUTHENTICATION: PASS (existing session)")
            except PlaywrightTimeout:
                return _build_failure(
                    results,
                    "Authentication required: set NAUKRI_USERNAME and NAUKRI_PASSWORD environment variables",
                    browser,
                    playwright,
                )

        # Step 4: Open profile
        print("CHECK: Opening profile page...")
        page.goto(NAUKRI_PROFILE_URL, wait_until="domcontentloaded", timeout=30000)
        results["profile"] = True
        print("  PROFILE: PASS")

        # Step 5: Locate headline field and read current value
        print("CHECK: Locating headline field...")
        headline_display = page.locator(".resumeHeadline").first
        headline_display.wait_for(state="visible", timeout=10000)
        display_text = headline_display.text_content() or ""
        # Extract headline text (remove "Resume headline" prefix and "editOneTheme" suffix)
        current_headline = (
            display_text.replace("Resume headline", "")
            .replace("editOneTheme", "")
            .strip()
        )
        print(f"  CURRENT HEADLINE: '{current_headline}'")

        # Step 6: Update headline if needed
        print("CHECK: Updating headline...")
        if current_headline == EXPECTED_HEADLINE:
            results["update"] = True
            print("  UPDATE: SKIPPED (already up to date)")
        else:
            # Click the edit button within the headline section
            edit_button = page.locator(
                ".resumeHeadline .icon.edit, .resumeHeadline .edit.icon"
            ).first
            edit_button.wait_for(state="visible", timeout=10000)
            edit_button.click()

            # Wait for the edit lightbox to appear
            headline_textarea = page.locator(
                ".resumeHeadlineEdit textarea, .profileEditDrawer textarea, textarea[name='headline']"
            )
            headline_textarea.wait_for(state="visible", timeout=10000)
            headline_textarea.fill(EXPECTED_HEADLINE)

            # Click save button
            save_button = page.locator(
                ".resumeHeadlineEdit button:has-text('Save'), .profileEditDrawer button:has-text('Save'), .ni-editable-wdgt-container button:has-text('Save')"
            )
            save_button.wait_for(state="visible", timeout=10000)
            save_button.click()

            # Wait for the lightbox to close
            page.wait_for_selector(".resumeHeadlineEdit", state="hidden", timeout=10000)
            page.wait_for_load_state("networkidle", timeout=10000)
            results["update"] = True
            print("  UPDATE: PASS")

        # Step 7: Verify
        print("CHECK: Verifying update...")
        page.goto(NAUKRI_PROFILE_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_load_state("networkidle", timeout=10000)
        verify_display = page.locator(".resumeHeadline").first
        verify_display.wait_for(state="visible", timeout=10000)
        verify_text = verify_display.text_content() or ""
        verified_value = (
            verify_text.replace("Resume headline", "")
            .replace("editOneTheme", "")
            .strip()
        )

        if verified_value == EXPECTED_HEADLINE:
            results["verification"] = True
            print("  VERIFICATION: PASS")
        else:
            return _build_failure(
                results,
                f"Verification failed: expected '{EXPECTED_HEADLINE}', got '{verified_value}'",
                browser,
                playwright,
            )

        # Step 8: Screenshot
        print("CHECK: Taking screenshot...")
        screenshots_dir = get_screenshots_dir()
        screenshots_dir.mkdir(exist_ok=True)
        screenshot_filename = generate_screenshot_filename()
        screenshot_path = screenshots_dir / screenshot_filename

        page.screenshot(path=str(screenshot_path), full_page=True)

        if screenshot_path.exists() and screenshot_path.stat().st_size > 0:
            results["screenshot"] = True
            print(f"  SCREENSHOT: PASS — {screenshot_path}")
        else:
            return _build_failure(
                results,
                "Screenshot file was not created or is empty",
                browser,
                playwright,
            )

        # Step 9: Close browser
        print("CHECK: Closing browser...")
        browser.close()
        playwright.stop()
        print("  BROWSER: CLOSED")

    except (PlaywrightError, OSError) as e:
        safe_error = (
            str(e)
            .replace(os.environ.get("NAUKRI_USERNAME", ""), "***")
            .replace(os.environ.get("NAUKRI_PASSWORD", ""), "***")
        )
        return _build_failure(
            results, f"Unexpected error: {safe_error}", browser, playwright
        )

    return True, "SUCCESS", str(screenshot_path) if screenshot_path else None


def _build_failure(results, message, browser=None, playwright=None):
    """Build a failure result and clean up browser resources."""
    print(f"\n  FAILURE: {message}")
    try:
        if browser:
            browser.close()
        if playwright:
            playwright.stop()
    except (PlaywrightError, OSError):
        # Cleanup errors are non-fatal; original failure already captured
        pass
    return False, message, None


def print_report(success, message, screenshot_path, username=None):
    """Print the final execution report and send email notification if configured."""
    print("\n" + "=" * 40)
    print("JOBPULSE — NAUKRI UPDATE")
    print("=" * 40)

    if success:
        print("Browser: PASS")
        print("Naukri: PASS")
        print("Authentication: PASS")
        print("Profile: PASS")
        print("Update: PASS")
        print("Verification: PASS")
        print("Screenshot: PASS")
        print()
        print("RESULT: SUCCESS")
        if screenshot_path:
            print(f"Screenshot: {screenshot_path}")
    else:
        print("Status: FAILED")
        print()
        print("RESULT: FAILURE")
        print(f"Reason: {message}")

    # Send email notification only if explicitly enabled
    enable_email = os.environ.get("ENABLE_EMAIL", "").lower() == "true"
    if username and enable_email:
        from app.notifications.email import notify_failure, notify_success

        print()
        print("CHECK: Sending email notification...")
        try:
            if success:
                email_sent, email_error = notify_success(
                    username, screenshot_path or "N/A"
                )
            else:
                email_sent, email_error = notify_failure(
                    username, "Naukri Update", message
                )

            if email_sent:
                print("  EMAIL: SENT")
            else:
                print(f"  EMAIL_FAILED: {email_error}")
        except (ValueError, OSError, RuntimeError, ImportError) as e:
            print(f"  EMAIL_FAILED: {e}")


if __name__ == "__main__":
    username = os.environ.get("NAUKRI_USERNAME")
    success, message, screenshot_path = run_profile_update()
    print_report(success, message, screenshot_path, username=username)
    sys.exit(0 if success else 1)
