# Quick Start Guide - Outing Form Automation

## ✅ What's Already Done

Your configuration is complete! Here's what's ready:

- ✓ Student information configured in `config.py`
- ✓ All Python dependencies installed
- ✓ PDF template in place
- ✓ All modules tested and working

## 🚀 What You Need to Do

### 1. Set Up Gmail API (One-Time Setup - 10 minutes)

Follow the detailed instructions in `GMAIL_API_SETUP.md`:

**Quick Summary:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API
4. Configure OAuth consent screen (External, add yourself as test user)
5. Create OAuth 2.0 credentials (Desktop app)
6. Download credentials as `credentials.json`
7. Place `credentials.json` in the `outing` folder

**Required Scope:**
```
https://www.googleapis.com/auth/gmail.readonly
```

### 2. Prepare Your Email

Forward the outing form email to your Woxsen email:
- **To:** sainishant.gajanandbiradar_2028@woxsen.edu.in
- Make sure the email contains the Microsoft Forms link

### 3. Run the Automation

```bash
cd C:\Users\saini\PROJECT\outing
python main.py
```

**First Run:**
- Browser will open for Gmail authentication
- Sign in with your Woxsen email
- Click "Advanced" → "Go to Outing Form Automation (unsafe)"
- Click "Allow" to grant permissions
- Close browser when authentication completes

**Subsequent Runs:**
- No authentication needed (uses saved token)
- Automation runs completely automatically

## 📋 What the Automation Does

1. **Loads Configuration** - Your student info from `config.py`
2. **Authenticates Gmail** - Connects to your Gmail account
3. **Searches Emails** - Finds emails with "outing" or "form" keywords
4. **Extracts URL** - Gets the Microsoft Forms link
5. **Calculates Dates** - Determines next Friday/Sunday dates
6. **Edits PDF** - Updates the outing document with dates
7. **Opens Browser** - Launches Chrome/Edge
8. **Fills Form** - Automatically fills all fields
9. **Uploads PDF** - Attaches the edited document
10. **Submits Form** - Completes the submission

## 📁 Files You'll Have

After first run:
```
outing/
├── credentials.json          (Gmail OAuth credentials)
├── token.json               (Gmail access token - auto-created)
├── config.py                (Your info - already configured ✓)
├── filled_forms/            (Generated PDFs saved here)
│   └── Outing_Document_Filled_[date].pdf
└── main.py                  (Main program)
```

## 🔒 Security

**Never share these files:**
- `credentials.json` - Your OAuth client secret
- `token.json` - Your Gmail access token  
- `config.py` - Your personal information

All are in `.gitignore` to prevent accidental commits.

## ⚡ Usage Tips

**Weekly Automation:**
Just run `python main.py` each week when you need to submit the form!

**Check Output:**
- Watch the terminal for progress messages
- Generated PDF is saved in `filled_forms/` folder
- Browser will show the form being filled automatically

**If Something Goes Wrong:**
- Read the error message carefully
- Check `TROUBLESHOOTING.md` for common issues
- Verify your email has the form link
- Make sure Chrome/Edge browser is installed

## 🎯 Your Configuration

```
Name: Sainishant Biradar
Roll: 24WU0102059
Email: sainishant.gajanandbiradar_2028@woxsen.edu.in
Batch: CSE
Specialization: AIML
Program: B.Tech
```

## 📞 Need Help?

1. Check `GMAIL_API_SETUP.md` for detailed Gmail setup
2. Check `TROUBLESHOOTING.md` for common issues
3. Check `README.md` for full documentation
4. Review error messages in terminal - they're designed to be helpful!

## ✨ You're Almost There!

Just complete the Gmail API setup (Step 1 above) and you're ready to automate your outing forms! 🎉
