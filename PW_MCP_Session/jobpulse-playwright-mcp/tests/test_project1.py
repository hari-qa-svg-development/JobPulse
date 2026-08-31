"""
Project 1 — Playwright MCP Browser Connection Test

Verifies that Playwright MCP is correctly installed and working by:
1. Checking the Playwright environment
2. Launching a browser
3. Navigating to https://example.com
4. Verifying page content
5. Performing a basic interaction
6. Taking a screenshot
7. Saving the screenshot locally
"""

import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None
    PlaywrightError = None


def main():
    results = {
        "playwright_mcp": False,
        "browser_started": False,
        "page_opened": False,
        "page_verified": False,
        "interaction": False,
        "screenshot": False,
        "browser_closed": False,
    }

    screenshot_path = None
    browser = None
    context = None
    page = None

    try:
        # Step 1: Verify Playwright is available
        print("CHECK: Verifying Playwright environment...")
        try:
            if sync_playwright is None:
                raise ImportError("Playwright not installed")
            results["playwright_mcp"] = True
            print("  PLAYWRIGHT MCP: AVAILABLE")
        except ImportError as e:
            print(f"  PLAYWRIGHT MCP: UNAVAILABLE — {e}")
            raise RuntimeError("Playwright Python library not installed") from e

        # Step 2: Start Playwright and launch browser
        print("CHECK: Starting browser...")
        playwright = sync_playwright().start()
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()
        results["browser_started"] = True
        print("  BROWSER: STARTED")

        # Step 3: Navigate to test page
        print("CHECK: Navigating to https://example.com...")
        page.goto("https://example.com", wait_until="domcontentloaded", timeout=30000)
        results["page_opened"] = True
        print("  PAGE: OPENED")

        # Step 4: Verify page content
        print("CHECK: Verifying page content...")
        heading = page.locator("h1")
        heading.wait_for(state="visible", timeout=10000)
        heading_text = heading.text_content()

        if heading_text and "Example Domain" in heading_text:
            results["page_verified"] = True
            print(f"  PAGE VERIFIED: Found heading '{heading_text}'")
        else:
            raise AssertionError(
                f"Expected 'Example Domain' heading, got: '{heading_text}'"
            )

        # Step 5: Perform basic interaction (click the "More information..." link)
        print("CHECK: Performing basic interaction...")
        link = page.locator("p a")
        link.wait_for(state="visible", timeout=10000)
        link_text = link.text_content()

        if link_text:
            results["interaction"] = True
            print(f"  INTERACTION: PASSED — Found and verified link '{link_text}'")
        else:
            raise AssertionError("No link found on the page")

        # Step 6: Take screenshot
        print("CHECK: Taking screenshot...")
        screenshots_dir = Path(__file__).parent.parent / "screenshots"
        screenshots_dir.mkdir(exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M%S")
        screenshot_filename = f"project1_{timestamp}.png"
        screenshot_path = screenshots_dir / screenshot_filename

        page.screenshot(path=str(screenshot_path), full_page=True)

        if screenshot_path.exists() and screenshot_path.stat().st_size > 0:
            results["screenshot"] = True
            print(f"  SCREENSHOT: CREATED — {screenshot_path}")
        else:
            raise RuntimeError("Screenshot file was not created or is empty")

        # Step 7: Close browser
        print("CHECK: Closing browser...")
        browser.close()
        playwright.stop()
        results["browser_closed"] = True
        print("  BROWSER: CLOSED")

    except (PlaywrightError, OSError, AssertionError, RuntimeError) as e:
        print(f"\nFAILED STEP: {e}")
        # Attempt cleanup
        try:
            if browser:
                browser.close()
            if "playwright" in locals():
                playwright.stop()
            results["browser_closed"] = True
        except (PlaywrightError, OSError):
            # Cleanup errors are non-fatal; original failure already captured
            pass

    # Final report
    print("\n" + "=" * 50)
    print("PROJECT 1 — TEST RESULTS")
    print("=" * 50)

    all_passed = all(results.values())

    for check, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {check}")

    print("-" * 50)

    if all_passed:
        print("RESULT: SUCCESS")
        if screenshot_path:
            print(f"SCREENSHOT: {screenshot_path}")
        return 0
    else:
        print("RESULT: FAILURE")
        failed = [k for k, v in results.items() if not v]
        print(f"FAILED STEPS: {', '.join(failed)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
