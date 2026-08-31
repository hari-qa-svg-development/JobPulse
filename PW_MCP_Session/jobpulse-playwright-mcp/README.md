# JobPulse — Playwright MCP Browser Automation

## Project 1 — Browser Connection Test

### Purpose

Verifies that Playwright MCP browser automation is correctly installed and working. Demonstrates the full chain from Kilo AI through Playwright MCP to a real browser interaction and screenshot capture.

### Requirements

* macOS
* Python 3.12+
* Kilo AI / MCP-capable environment
* Playwright MCP (`npx playwright mcp`)
* Chromium browser (installed with Playwright)

### Installation

```bash
cd PW_MCP_Session/jobpulse-playwright-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/project1.txt
playwright install chromium
```

### MCP Configuration

Playwright MCP is configured in Kilo's global config file:

**File:** `~/.config/kilo/kilo.jsonc`

```jsonc
{
  "mcp": {
    "playwright": {
      "type": "local",
      "command": ["npx", "playwright", "mcp"],
      "enabled": true
    }
  }
}
```

### Run Project 1

```bash
cd PW_MCP_Session/jobpulse-playwright-mcp
python3 tests/test_project1.py
```

---

## Project 2 — Naukri Profile Headline Update

### Purpose

Automates updating the Naukri profile headline to a predefined value. Authenticates securely, performs the update, verifies it, and captures a screenshot as proof.

### Workflow

```
Browser
→ Naukri Login
→ Authentication (env vars or existing session)
→ Profile Page
→ Locate Headline Field
→ Update Headline (if needed)
→ Save
→ Verify Update
→ Screenshot
→ Close Browser
```

### Target Field

**Profile Headline** → `Python Automation Developer | Playwright | MCP | Python | API Automation`

### Configuration

Credentials are supplied via environment variables. Never hard-code credentials.

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your real credentials:
   ```
   NAUKRI_USERNAME=your_username_here
   NAUKRI_PASSWORD=your_password_here
   ```

3. The `.env` file is git-ignored and never committed.

### Run Project 2

```bash
cd PW_MCP_Session/jobpulse-playwright-mcp

# Option A: Export credentials inline
export NAUKRI_USERNAME="your_username"
export NAUKRI_PASSWORD="your_password"
python3 app/naukri/profile_update.py

# Option B: Use .env file (requires python-dotenv or manual source)
source .env && python3 app/naukri/profile_update.py
```

### Expected Result

```
CHECK: Starting browser...
  BROWSER: PASS
CHECK: Navigating to Naukri...
  NAUKRI: PASS
CHECK: Authenticating...
  AUTHENTICATION: PASS
CHECK: Opening profile page...
  PROFILE: PASS
CHECK: Locating headline field...
  CURRENT HEADLINE: 'Old headline value'
CHECK: Updating headline...
  UPDATE: PASS
CHECK: Verifying update...
  VERIFICATION: PASS
CHECK: Taking screenshot...
  SCREENSHOT: PASS — screenshots/naukri_update_2026-08-31_090000.png
CHECK: Closing browser...
  BROWSER: CLOSED

========================================
JOBPULSE — NAUKRI UPDATE
========================================
Browser: PASS
Naukri: PASS
Authentication: PASS
Profile: PASS
Update: PASS
Verification: PASS
Screenshot: PASS

RESULT: SUCCESS
Screenshot: screenshots/naukri_update_2026-08-31_090000.png
```

### Security

* Credentials are never hard-coded in source code
* Credentials are never printed in output or logs
* `.env` is git-ignored
* `.env.example` contains only placeholders
* On CAPTCHA/MFA/security challenges, automation stops with `MANUAL_INTERVENTION_REQUIRED`

### Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failure | Verify `NAUKRI_USERNAME` and `NAUKRI_PASSWORD` env vars are set |
| CAPTCHA/security challenge | Manual intervention required; automation stops safely |
| Profile page not found | Naukri may have changed their UI; check selectors |
| Headline field not found | Naukri may have updated their profile page structure |
| Verification failed | The save may not have persisted; check manually |
| Browser failure | Run `playwright install chromium` |

---

## Screenshots

All screenshots are saved in the `screenshots/` directory with timestamped filenames:
* Project 1: `project1_YYYY-MM-DD_HHMMSS.png`
* Project 2: `naukri_update_YYYY-MM-DD_HHMMSS.png`

## Project Structure

```
jobpulse-playwright-mcp/
├── app/
│   └── naukri/
│       ├── __init__.py
│       └── profile_update.py
├── screenshots/
├── tests/
│   ├── test_project1.py
│   └── test_project2.py
├── requirements/
│   └── project1.txt
├── .env.example
├── .gitignore
└── README.md
```
