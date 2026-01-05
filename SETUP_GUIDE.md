# Complete Setup Guide

This guide walks you through the complete setup process for the College Outing Form Automation System, from installation to first run.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Gmail API Setup](#gmail-api-setup)
4. [Configuration](#configuration)
5. [First Run](#first-run)
6. [Verification](#verification)
7. [Next Steps](#next-steps)

## Prerequisites

Before you begin, ensure you have:

- **Python 3.8 or higher** installed
- **Chrome browser** installed
- **Gmail account** with forwarding configured
- **Internet connection**
- **Text editor** (VS Code, Sublime, Notepad++, etc.)

### Checking Prerequisites

```bash
# Check Python version (should be 3.8+)
python --version
# or
python3 --version

# Check if Chrome is installed
# macOS
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --version

# Linux
google-chrome --version

# Windows
"C:\Program Files\Google\Chrome\Application\chrome.exe" --version
```

## Installation

### Step 1: Download the Project

```bash
# Navigate to where you want to install
cd ~/Documents  # or your preferred location

# If using git
git clone <repository-url>
cd outing

# Or if you have a zip file
unzip outing.zip
cd outing
```

### Step 2: Create Virtual Environment

A virtual environment keeps project dependencies isolated.

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

### Step 3: Install Dependencies

```bash
# Upgrade pip first
pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt

# Verify installation
pip list
```

Expected packages:
- google-auth
- google-auth-oauthlib
- google-api-python-client
- selenium
- PyPDF2
- hypothesis
- pytest

## Gmail API Setup

This is the most important part of the setup. Follow carefully.

### Step 1: Create Google Cloud Project

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Sign in with your Gmail account

2. **Create New Project**
   - Click the project dropdown at the top
   - Click "New Project"
   - Project name: `Outing Form Automation`
   - Click "Create"
   - Wait for project creation (takes a few seconds)

3. **Select Your Project**
   - Click the project dropdown again
   - Select "Outing Form Automation"

### Step 2: Enable Gmail API

1. **Navigate to API Library**
   - In the left sidebar: "APIs & Services" > "Library"
   - Or use search: "API Library"

2. **Find Gmail API**
   - In the search box, type: "Gmail API"
   - Click on "Gmail API" in the results

3. **Enable the API**
   - Click the blue "Enable" button
   - Wait for confirmation (takes a few seconds)

### Step 3: Configure OAuth Consent Screen

1. **Navigate to OAuth Consent Screen**
   - Left sidebar: "APIs & Services" > "OAuth consent screen"

2. **Choose User Type**
   - Select "External" (unless you have Google Workspace)
   - Click "Create"

3. **Fill App Information**
   - **App name**: `Outing Form Automation`
   - **User support email**: Your email address
   - **App logo**: (optional, can skip)
   - **Application home page**: (optional, can skip)
   - **Application privacy policy**: (optional, can skip)
   - **Application terms of service**: (optional, can skip)
   - **Authorized domains**: (can skip)
   - **Developer contact information**: Your email address
   - Click "Save and Continue"

4. **Scopes Page**
   - Click "Save and Continue" (no additional scopes needed)

5. **Test Users**
   - Click "Add Users"
   - Enter your Gmail address
   - Click "Add"
   - Click "Save and Continue"

6. **Summary**
   - Review your settings
   - Click "Back to Dashboard"

### Step 4: Create OAuth2 Credentials

1. **Navigate to Credentials**
   - Left sidebar: "APIs & Services" > "Credentials"

2. **Create Credentials**
   - Click "Create Credentials" at the top
   - Select "OAuth client ID"

3. **Configure OAuth Client**
   - **Application type**: Desktop app
   - **Name**: `Outing Automation Desktop Client`
   - Click "Create"

4. **Download Credentials**
   - A dialog appears: "OAuth client created"
   - Click "Download JSON"
   - Save the file

5. **Rename and Move File**
   ```bash
   # The downloaded file has a long name like:
   # client_secret_123456789-abc.apps.googleusercontent.com.json
   
   # Rename it to credentials.json
   mv ~/Downloads/client_secret_*.json ~/path/to/outing/credentials.json
   
   # Or on Windows:
   move %USERPROFILE%\Downloads\client_secret_*.json C:\path\to\outing\credentials.json
   ```

6. **Verify File Location**
   ```bash
   # Should be in project root
   ls -la credentials.json
   
   # File should exist and be readable
   ```

### Step 5: Verify Gmail API Setup

```bash
# Test that credentials file is valid JSON
python -c "import json; json.load(open('credentials.json')); print('✓ credentials.json is valid')"
```

## Configuration

### Step 1: Create Configuration File

```bash
# Copy the example configuration
cp config.example.py config.py

# Verify it was created
ls -la config.py
```

### Step 2: Edit Configuration

Open `config.py` in your text editor:

```bash
# Using nano (Linux/macOS)
nano config.py

# Using VS Code
code config.py

# Using Notepad (Windows)
notepad config.py
```

### Step 3: Fill in Your Information

Replace ALL placeholder values with your actual information:

```python
STUDENT_INFO = {
    # Personal Information
    "name": "John Doe",  # Your full name
    "roll_number": "2024CS001",  # Your roll number
    "student_id": "CS2024001",  # Your student ID
    "email": "john.doe@college.edu",  # Your college email
    "mobile": "9876543210",  # Your mobile (10 digits)
    
    # Academic Information
    "batch": "2024",  # Your batch year
    "specialization": "Computer Science",  # Your specialization
    "program": "B.Tech",  # Your program
    "academic_year": "2024-2025",  # Current academic year
    
    # Outing Information
    "purpose": "Home",  # Purpose of outing
    
    # Parent Information
    "father_name": "Robert Doe",  # Father's full name
    "father_email": "robert.doe@email.com",  # Father's email
    "father_mobile": "9876543211",  # Father's mobile
    "mother_name": "Jane Doe",  # Mother's full name
    "mother_mobile": "9876543212"  # Mother's mobile
}
```

### Step 4: Validate Configuration

```bash
# Test configuration loading
python -c "from config import get_student_info; info = get_student_info(); print('✓ Configuration valid'); print(f'Student: {info[\"name\"]}')"
```

If you see errors, review the error message and fix the indicated fields.

### Step 5: Verify PDF Template

```bash
# Check if PDF template exists
ls -la "Outing Document 2811.pdf"

# If missing, ensure you have the PDF template file
# It should be in the project root directory
```

## First Run

### Step 1: Prepare for First Run

```bash
# Ensure virtual environment is activated
# You should see (venv) in your prompt

# If not activated:
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Verify you're in the project directory
pwd  # Should show .../outing
```

### Step 2: Forward an Outing Form Email

Before running the script:

1. **Find the outing form email** in your college email
2. **Forward it to your Gmail** account
3. **Verify it arrived** in Gmail
4. **Check it contains** the Microsoft Forms link

### Step 3: Run the Script

```bash
python main.py
```

### Step 4: Complete OAuth Authentication

On first run, a browser window will open:

1. **Sign in** with your Gmail account
2. **Warning screen** may appear: "This app isn't verified"
   - Click "Advanced"
   - Click "Go to Outing Form Automation (unsafe)"
   - This is safe - it's your own app
3. **Grant permissions**
   - Review the permissions (read-only Gmail access)
   - Click "Allow"
4. **Success message**
   - Browser shows: "The authentication flow has completed"
   - You can close the browser window
5. **Return to terminal**
   - Script continues automatically

### Step 5: Monitor Progress

Watch the console output:

```
============================================================
College Outing Form Automation System
============================================================
Started at: 2024-12-03 10:30:00

============================================================
STEP 1: Loading Configuration
============================================================
✓ SUCCESS: Configuration loaded successfully
   Student: John Doe
   Roll Number: 2024CS001

============================================================
STEP 2: Authenticating with Gmail API
============================================================
✓ SUCCESS: Gmail authentication successful

[... continues through all steps ...]
```

### Step 6: Verify Success

If everything works, you'll see:

```
============================================================
✓ AUTOMATION COMPLETED SUCCESSFULLY
============================================================
Completed at: 2024-12-03 10:32:15

Summary:
  - Student: John Doe
  - Departure: 6th December, 2024
  - Return: 8th December, 2024
  - PDF saved: filled_forms/Outing_Document_Filled_20241203.pdf
  - Form submitted: Yes
============================================================
```

## Verification

### Verify PDF was Created

```bash
# Check filled_forms directory
ls -la filled_forms/

# You should see a PDF file with today's date
# Example: Outing_Document_Filled_20241203.pdf
```

### Verify Form Submission

1. **Check Microsoft Forms**
   - Open the form URL in browser
   - You may see a "Thank you" message if already submitted

2. **Check Email**
   - Look for confirmation email from Microsoft Forms
   - Check your college email for any notifications

3. **Manual Verification**
   - If unsure, check with your college administration
   - Verify the form appears in their system

### Verify token.json was Created

```bash
# Check for token file
ls -la token.json

# This file stores your authentication
# Keep it secure and don't commit to git
```

## Next Steps

### Regular Usage

For subsequent runs, the process is simpler:

```bash
# 1. Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# 2. Run the script
python main.py

# No browser authentication needed (uses token.json)
```

### Scheduling Automation

You can schedule the script to run automatically:

**Linux/macOS (cron):**
```bash
# Edit crontab
crontab -e

# Add line to run every Friday at 9 AM
0 9 * * 5 cd /path/to/outing && /path/to/outing/venv/bin/python main.py
```

**Windows (Task Scheduler):**
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: Weekly, Friday, 9:00 AM
4. Action: Start a program
5. Program: `C:\path\to\outing\venv\Scripts\python.exe`
6. Arguments: `main.py`
7. Start in: `C:\path\to\outing`

### Maintenance

**Keep dependencies updated:**
```bash
pip install --upgrade -r requirements.txt
```

**Refresh authentication (if needed):**
```bash
# If token expires or has issues
rm token.json
python main.py
# Will re-authenticate
```

**Backup your configuration:**
```bash
# Backup config (without committing to git)
cp config.py config.backup.py
```

### Testing

Run tests to verify everything works:

```bash
# Run all tests
pytest

# Run specific test
pytest test_email_properties.py

# Run with verbose output
pytest -v
```

## Troubleshooting

If you encounter issues during setup:

1. **Review error messages carefully** - they usually indicate the problem
2. **Check the [Troubleshooting Guide](TROUBLESHOOTING.md)** for detailed solutions
3. **Verify all prerequisites** are installed correctly
4. **Ensure all files are in correct locations**
5. **Check file permissions** (especially on Linux/macOS)

### Common Setup Issues

**"Python not found"**
```bash
# Try python3 instead of python
python3 --version
python3 -m venv venv
```

**"pip not found"**
```bash
# Install pip
python -m ensurepip --upgrade
```

**"Permission denied"**
```bash
# On Linux/macOS, use sudo for system-wide installs
# Or use virtual environment (recommended)
```

**"Module not found"**
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

## Security Reminders

- ✅ **Never commit** `config.py`, `credentials.json`, or `token.json`
- ✅ **Keep credentials secure** - don't share them
- ✅ **Use strong passwords** for your Gmail account
- ✅ **Enable 2FA** on your Gmail account
- ✅ **Review permissions** granted to the app
- ✅ **Revoke access** if you stop using the app

## Getting Help

If you need assistance:

1. **Check documentation:**
   - [README.md](README.md) - Overview and usage
   - [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Detailed problem solving

2. **Review error messages:**
   - Most errors include actionable guidance
   - Look for the root cause in traceback

3. **Test components individually:**
   - Test configuration: `python -c "from config import get_student_info; print(get_student_info())"`
   - Test Gmail auth: `python -c "from gmail_handler import authenticate_gmail; authenticate_gmail()"`
   - Test date calc: `python -c "from date_calculator import calculate_outing_dates; print(calculate_outing_dates())"`

4. **Contact support:**
   - Provide error messages and system information
   - Describe steps you've already tried

## Congratulations!

You've successfully set up the College Outing Form Automation System. The script will now handle your weekly outing form submissions automatically.

Remember to:
- Keep your credentials secure
- Run the script weekly (or set up automation)
- Update dependencies periodically
- Verify form submissions manually occasionally

Happy automating! 🎉
