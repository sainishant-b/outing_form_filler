# Setup Checklist ✓

## Pre-Setup (Already Complete ✅)

- [x] Python installed
- [x] Dependencies installed (`pip install -r requirements.txt`)
- [x] Student information configured in `config.py`
- [x] PDF template (`Outing Document 2811.pdf`) in place
- [x] All modules tested and working

## Gmail API Setup (You Need to Do This)

### Part 1: Google Cloud Console

- [ ] Go to https://console.cloud.google.com/
- [ ] Sign in with Google account
- [ ] Create new project: "Outing Form Automation"
- [ ] Enable Gmail API for the project
- [ ] Configure OAuth consent screen:
  - [ ] Select "External" user type
  - [ ] App name: "Outing Form Automation"
  - [ ] Add your email as support email
  - [ ] Add scope: `https://www.googleapis.com/auth/gmail.readonly`
  - [ ] Add yourself as test user: `sainishant.gajanandbiradar_2028@woxsen.edu.in`
- [ ] Create OAuth 2.0 credentials:
  - [ ] Application type: "Desktop app"
  - [ ] Name: "Outing Automation Desktop Client"
  - [ ] Download JSON file
- [ ] Rename downloaded file to `credentials.json`
- [ ] Move `credentials.json` to `C:\Users\saini\PROJECT\outing\`

### Part 2: First Authentication

- [ ] Forward outing form email to your Woxsen email
- [ ] Run `python main.py`
- [ ] Browser opens automatically
- [ ] Sign in with Woxsen email
- [ ] Click "Advanced" → "Go to Outing Form Automation (unsafe)"
- [ ] Click "Allow" to grant permissions
- [ ] Close browser when done
- [ ] Verify `token.json` was created

### Part 3: Verify Everything Works

- [ ] Program continues after authentication
- [ ] Configuration loads successfully
- [ ] Gmail search finds the email
- [ ] URL is extracted from email
- [ ] Dates are calculated
- [ ] PDF is generated in `filled_forms/`
- [ ] Browser opens and fills form
- [ ] Form is submitted successfully

## Files Checklist

After complete setup, you should have:

```
outing/
├── [x] main.py
├── [x] config.py (with your real info)
├── [x] gmail_handler.py
├── [x] pdf_editor.py
├── [x] form_filler.py
├── [x] date_calculator.py
├── [x] error_handler.py
├── [x] Outing Document 2811.pdf
├── [ ] credentials.json (you need to add this)
├── [ ] token.json (auto-created on first run)
└── filled_forms/
    └── [ ] Outing_Document_Filled_*.pdf (created when you run)
```

## Quick Reference

**Gmail API Scope Needed:**
```
https://www.googleapis.com/auth/gmail.readonly
```

**Your Email:**
```
sainishant.gajanandbiradar_2028@woxsen.edu.in
```

**Run Command:**
```bash
cd C:\Users\saini\PROJECT\outing
python main.py
```

## Estimated Time

- Gmail API Setup: 10-15 minutes (one-time)
- First Authentication: 2-3 minutes (one-time)
- Each Weekly Run: 30-60 seconds (automatic)

## Next Steps

1. ⬜ Complete Gmail API setup (see `GMAIL_API_SETUP.md`)
2. ⬜ Run first authentication
3. ⬜ Test the automation
4. ✅ Use weekly for outing forms!

## Help Resources

- **Detailed Gmail Setup:** `GMAIL_API_SETUP.md`
- **Quick Start:** `QUICK_START.md`
- **Troubleshooting:** `TROUBLESHOOTING.md`
- **Full Documentation:** `README.md`

---

**Current Status:** Configuration complete ✅ | Gmail API setup needed ⬜
