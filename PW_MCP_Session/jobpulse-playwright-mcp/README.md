# JobPulse — Naukri Profile Update Automation

Automated Naukri profile headline update with Playwright MCP, email notifications, and screenshot verification.

## Projects

| Project | Description | Status |
|---------|-------------|--------|
| 1 | Browser connection test | Complete |
| 2 | Naukri profile headline update | Complete |
| 3 | Email notification | Complete |

---

## Requirements

* macOS
* Python 3.12+
* Playwright MCP (`npx playwright mcp`)
* Chromium browser (installed with Playwright)
* Gmail account with App Password (for email notifications)

## Installation

```bash
cd PW_MCP_Session/jobpulse-playwright-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/project1.txt
playwright install chromium
```

## Configuration

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```
# Naukri Credentials
NAUKRI_USERNAME=your_email@gmail.com
NAUKRI_PASSWORD=your_naukri_password

# Email Configuration (Gmail App Password required)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your_email@gmail.com
EMAIL_PASSWORD=your_16_char_app_password
EMAIL_FROM=your_email@gmail.com
EMAIL_TO=your_email@gmail.com
```

**Gmail App Password Setup:**
1. Enable 2-Factor Authentication at https://myaccount.google.com/security
2. Generate App Password at https://myaccount.google.com/apppasswords
3. Use the 16-character password in `EMAIL_PASSWORD`

---

## Project 1 — Browser Connection Test

Verifies Playwright MCP browser automation is working.

```bash
python3 tests/test_project1.py
```

**Test target:** https://example.com

---

## Project 2 — Naukri Profile Headline Update

Updates your Naukri profile headline and verifies the change.

**Target headline:** `Python Automation Developer | Playwright | MCP | Python | API Automation`

```bash
python3 app/naukri/profile_update.py
```

**Workflow:**
```
Browser → Naukri Login → Authentication → Profile Page
→ Locate Headline → Update → Save → Verify → Screenshot → Email Notification
```

**Expected output:**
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
  CURRENT HEADLINE: '...'
CHECK: Updating headline...
  UPDATE: PASS
CHECK: Verifying update...
  VERIFICATION: PASS
CHECK: Taking screenshot...
  SCREENSHOT: PASS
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
```

---

## Project 3 — Email Notification

Sends email notification after Naukri update completes.

### Success Email

**Subject:** `Updated Hareesh Naukri Account`

```
Hello Hareesh,

Your Naukri account was updated successfully.

Date: 2026-08-31 16:26 UTC
Status: SUCCESS

Profile headline was updated and verified successfully.
A screenshot was also captured.

Screenshot:
/path/to/screenshot.png

Thanks,
Hareesh
```

### Failure Email

**Subject:** `Failed to Update Hareesh Naukri Account`

```
Hello Harish,

The Naukri profile update could not be completed.

Date: 2026-08-31 16:26 UTC
Status: FAILED

Stage:
Authentication

Reason:
Login timed out

Thanks,
Hareesh
```

---

## Running Tests

```bash
# All tests
python3 -m pytest tests/ -v

# Project 1 only
python3 -m pytest tests/test_project1.py -v

# Project 2 only
python3 -m pytest tests/test_project2.py -v

# Project 3 only
python3 -m pytest tests/test_project3.py -v
```

---

## Screenshots

Saved in `screenshots/` with timestamped filenames:
* Project 1: `project1_YYYY-MM-DD_HHMMSS.png`
* Project 2: `naukri_update_YYYY-MM-DD_HHMMSS.png`

---

## Security

* Credentials never hard-coded in source code
* Credentials never printed in output or logs
* `.env` is git-ignored
* `.env.example` contains only placeholders
* On CAPTCHA/MFA/security challenges, automation stops safely

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failure | Verify `NAUKRI_USERNAME` and `NAUKRI_PASSWORD` in `.env` |
| SMTP authentication failed | Use Gmail App Password, not regular password |
| CAPTCHA/security challenge | Manual intervention required; automation stops safely |
| Headline field not found | Naukri may have updated their UI; check selectors |
| Verification failed | The save may not have persisted; check manually |
| Browser failure | Run `playwright install chromium` |

---

## Daily Scheduled Execution (GitHub Actions)

The repository includes a GitHub Actions workflow that runs the Naukri update daily at 9:00 AM UTC.

### Setup

1. Go to your GitHub repository → **Settings** → **Secrets and variables** → **Actions**

2. Add the following **Repository secrets**:

| Secret Name | Description |
|-------------|-------------|
| `NAUKRI_USERNAME` | Your Naukri login email |
| `NAUKRI_PASSWORD` | Your Naukri password |
| `EMAIL_HOST` | SMTP server (e.g., `smtp.gmail.com`) |
| `EMAIL_PORT` | SMTP port (e.g., `587`) |
| `EMAIL_USERNAME` | Your Gmail address |
| `EMAIL_PASSWORD` | Your Gmail App Password |
| `EMAIL_FROM` | Sender email address |
| `EMAIL_TO` | Recipient email address |

3. Go to **Actions** tab → **Daily Naukri Profile Update** → Click **Enable workflow**

### Manual Trigger

You can also run the workflow manually:
- Go to **Actions** → **Daily Naukri Profile Update** → **Run workflow**

### Workflow Features

- Runs daily at 9:00 AM UTC
- Installs all dependencies automatically
- Updates Naukri profile headline
- Sends email notification with result
- Uploads screenshots as artifacts (retained for 7 days)

---

## Project Structure

```
jobpulse-playwright-mcp/
├── app/
│   ├── __init__.py
│   ├── naukri/
│   │   ├── __init__.py
│   │   └── profile_update.py
│   └── notifications/
│       ├── __init__.py
│       └── email.py
├── screenshots/
├── tests/
│   ├── test_project1.py
│   ├── test_project2.py
│   └── test_project3.py
├── requirements/
│   └── project1.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## License

Private project. All rights reserved.
