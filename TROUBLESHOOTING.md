# Troubleshooting Guide

This guide provides detailed solutions for common issues you may encounter while using the College Outing Form Automation System.

## Table of Contents

- [Quick Diagnostics](#quick-diagnostics)
- [Authentication Issues](#authentication-issues)
- [Configuration Issues](#configuration-issues)
- [Email Search Issues](#email-search-issues)
- [PDF Issues](#pdf-issues)
- [Browser Automation Issues](#browser-automation-issues)
- [Network Issues](#network-issues)
- [Performance Issues](#performance-issues)
- [Advanced Debugging](#advanced-debugging)

## Quick Diagnostics

Before diving into specific issues, run these quick checks:

```bash
# 1. Check Python version (should be 3.8+)
python --version

# 2. Verify all dependencies are installed
pip list | grep -E "google-auth|selenium|PyPDF2|hypothesis"

# 3. Check if required files exist
ls -la credentials.json config.py "Outing Document 2811.pdf"

# 4. Test Python imports
python -c "import google.auth; import selenium; import PyPDF2; print('All imports successful')"
```

## Authentication Issues

### Issue: "credentials.json not found"

**Symptoms:**
```
✗ ERROR: Gmail Authentication Failed: credentials.json not found.
```

**Diagnosis:**
The OAuth2 credentials file is missing from the project directory.

**Solutions:**

1. **Download credentials from Google Cloud Console:**
   ```bash
   # Navigate to: https://console.cloud.google.com/
   # Go to: APIs & Services > Credentials
   # Click on your OAuth 2.0 Client ID
   # Click "Download JSON"
   # Save as credentials.json in project root
   ```

2. **Verify file location:**
   ```bash
   # File should be in project root
   ls -la credentials.json
   
   # If in wrong location, move it
   mv ~/Downloads/client_secret_*.json ./credentials.json
   ```

3. **Check file permissions:**
   ```bash
   # Ensure file is readable
   chmod 644 credentials.json
   ```

### Issue: "Failed to refresh expired credentials"

**Symptoms:**
```
✗ ERROR: Gmail Authentication Failed: Failed to refresh expired credentials
```

**Diagnosis:**
The refresh token in `token.json` is invalid or expired.

**Solutions:**

1. **Delete token and re-authenticate:**
   ```bash
   # Remove the token file
   rm token.json
   
   # Run the script again (will open browser for auth)
   python main.py
   ```

2. **Check token file permissions:**
   ```bash
   # Ensure token.json is writable
   chmod 644 token.json
   ```

3. **Verify OAuth2 credentials are still valid:**
   - Go to Google Cloud Console > Credentials
   - Ensure your OAuth 2.0 Client ID is not deleted
   - Check that the client secret hasn't changed

### Issue: "Access blocked: This app's request is invalid"

**Symptoms:**
Browser shows "Access blocked" or "This app's request is invalid" during OAuth flow.

**Diagnosis:**
OAuth consent screen is not properly configured or you're not added as a test user.

**Solutions:**

1. **Configure OAuth consent screen:**
   ```
   1. Go to: https://console.cloud.google.com/
   2. Navigate to: APIs & Services > OAuth consent screen
   3. Ensure app is in "Testing" mode
   4. Add your Gmail address under "Test users"
   5. Save changes
   ```

2. **Verify redirect URIs:**
   - Go to: APIs & Services > Credentials
   - Click on your OAuth 2.0 Client ID
   - Ensure redirect URIs include: `http://localhost`

3. **Check API is enabled:**
   - Go to: APIs & Services > Library
   - Search for "Gmail API"
   - Ensure it shows "API enabled"

### Issue: "invalid_grant" error

**Symptoms:**
```
google.auth.exceptions.RefreshError: invalid_grant
```

**Diagnosis:**
Token has been revoked or credentials have changed.

**Solutions:**

1. **Revoke and re-authenticate:**
   ```bash
   # Delete token
   rm token.json
   
   # Revoke access at Google
   # Visit: https://myaccount.google.com/permissions
   # Remove "Outing Form Automation"
   
   # Re-authenticate
   python main.py
   ```

2. **Check system clock:**
   ```bash
   # Ensure system time is correct
   date
   
   # If incorrect, sync time (Linux)
   sudo ntpdate -s time.nist.gov
   ```

## Configuration Issues

### Issue: "Missing or empty required fields in STUDENT_INFO"

**Symptoms:**
```
✗ ERROR: Configuration Error: Missing or empty required fields in STUDENT_INFO: name, email
```

**Diagnosis:**
Your `config.py` file has missing or empty fields.

**Solutions:**

1. **Check for empty fields:**
   ```python
   # Open config.py and verify all fields have values
   STUDENT_INFO = {
       "name": "John Doe",  # ✓ Has value
       "email": "",         # ✗ Empty string
       "mobile": None,      # ✗ None value
   }
   ```

2. **Copy from example and fill:**
   ```bash
   # Start fresh from example
   cp config.example.py config.py
   
   # Edit with your information
   nano config.py
   ```

3. **Validate configuration:**
   ```python
   # Test configuration loading
   python -c "from config import get_student_info; print(get_student_info())"
   ```

### Issue: "Placeholder values detected in STUDENT_INFO"

**Symptoms:**
```
✗ ERROR: Configuration Error: Placeholder values detected in STUDENT_INFO fields: name, email
```

**Diagnosis:**
You haven't replaced the example placeholder values.

**Solutions:**

1. **Replace all placeholders:**
   ```python
   # WRONG - Still has placeholders
   "name": "Your Full Name"
   "email": "your.email@example.com"
   
   # CORRECT - Real values
   "name": "John Doe"
   "email": "john.doe@college.edu"
   ```

2. **Search for placeholders:**
   ```bash
   # Find remaining placeholders
   grep -i "your\|example\|placeholder" config.py
   ```

### Issue: "config.py not found"

**Symptoms:**
```
ModuleNotFoundError: No module named 'config'
```

**Diagnosis:**
Configuration file doesn't exist.

**Solutions:**

1. **Create from example:**
   ```bash
   cp config.example.py config.py
   ```

2. **Verify file exists:**
   ```bash
   ls -la config.py
   ```

3. **Check you're in the right directory:**
   ```bash
   pwd  # Should show .../outing
   ```

## Email Search Issues

### Issue: "No outing form emails found in your inbox"

**Symptoms:**
```
✗ ERROR: No outing form emails found in your inbox.
```

**Diagnosis:**
No emails match the search criteria ("outing" OR "form").

**Solutions:**

1. **Verify email exists:**
   - Open Gmail in browser
   - Search for: `outing OR form`
   - Ensure at least one email appears

2. **Check email location:**
   - Email must be in inbox (not archived)
   - Email must not be in spam/trash
   - Email must not be deleted

3. **Forward email if needed:**
   - If email is in college account, forward to Gmail
   - Ensure forwarded email contains original content

4. **Test with broader search:**
   ```python
   # Temporarily modify gmail_handler.py for testing
   query = 'subject:outing OR subject:form OR body:outing OR body:form'
   ```

### Issue: "No Microsoft Forms URL found in email"

**Symptoms:**
```
✗ ERROR: URL Extraction Failed: No Microsoft Forms URL found in email.
```

**Diagnosis:**
Email doesn't contain a valid `forms.office.com` URL.

**Solutions:**

1. **Manually check email:**
   - Open the email in Gmail
   - Look for a link containing `forms.office.com`
   - Verify link is not in an attachment

2. **Check URL format:**
   ```
   ✓ Valid: https://forms.office.com/Pages/ResponsePage.aspx?id=...
   ✓ Valid: https://forms.office.com/r/...
   ✗ Invalid: forms.office.com (missing https://)
   ✗ Invalid: Link in PDF attachment
   ```

3. **Test URL extraction manually:**
   ```python
   # Test the regex pattern
   import re
   pattern = r'https://forms\.office\.com/[^\s<>"\'\)]*'
   
   # Your email content
   content = "Please fill: https://forms.office.com/r/abc123"
   
   matches = re.findall(pattern, content)
   print(matches)  # Should show the URL
   ```

4. **Check email encoding:**
   - Some emails use HTML encoding
   - URL might be split across lines
   - Try viewing email source in Gmail

## PDF Issues

### Issue: "PDF template file not found"

**Symptoms:**
```
✗ ERROR: PDF Update Failed: [Errno 2] No such file or directory: 'Outing Document 2811.pdf'
```

**Diagnosis:**
The PDF template file is missing or in wrong location.

**Solutions:**

1. **Verify file exists:**
   ```bash
   ls -la "Outing Document 2811.pdf"
   ```

2. **Check filename exactly:**
   ```bash
   # Filename is case-sensitive and includes spaces
   # WRONG: outing_document_2811.pdf
   # CORRECT: Outing Document 2811.pdf
   ```

3. **Check file location:**
   ```bash
   # Should be in project root, not in subdirectory
   pwd  # Should show .../outing
   ls "Outing Document 2811.pdf"  # Should exist here
   ```

4. **Update path in config.py if needed:**
   ```python
   # If PDF is in different location
   PDF_TEMPLATE_PATH = '/full/path/to/Outing Document 2811.pdf'
   ```

### Issue: "Failed to update PDF dates"

**Symptoms:**
```
✗ ERROR: PDF Update Failed: Failed to update PDF dates
```

**Diagnosis:**
PDF structure doesn't match expected format or PDF is corrupted.

**Solutions:**

1. **Verify PDF is not corrupted:**
   ```bash
   # Try opening PDF manually
   # On macOS:
   open "Outing Document 2811.pdf"
   
   # On Linux:
   xdg-open "Outing Document 2811.pdf"
   
   # On Windows:
   start "Outing Document 2811.pdf"
   ```

2. **Check PDF is not password-protected:**
   ```python
   # Test if PDF can be read
   python -c "import PyPDF2; pdf = open('Outing Document 2811.pdf', 'rb'); reader = PyPDF2.PdfReader(pdf); print(f'Pages: {len(reader.pages)}')"
   ```

3. **Verify PDF contains text (not scanned image):**
   - Open PDF and try to select text
   - If you can't select text, PDF is an image
   - You'll need a PDF with actual text content

4. **Check PDF permissions:**
   ```bash
   # Ensure PDF is readable
   chmod 644 "Outing Document 2811.pdf"
   ```

### Issue: "Permission denied when saving PDF"

**Symptoms:**
```
✗ ERROR: PDF Update Failed: [Errno 13] Permission denied: 'filled_forms/...'
```

**Diagnosis:**
Insufficient permissions or file is open elsewhere.

**Solutions:**

1. **Create output directory:**
   ```bash
   mkdir -p filled_forms
   chmod 755 filled_forms
   ```

2. **Close PDF viewers:**
   - Close any PDF readers that might have files open
   - Check for background PDF processes

3. **Check disk space:**
   ```bash
   df -h .  # Check available space
   ```

4. **Verify write permissions:**
   ```bash
   touch filled_forms/test.txt
   rm filled_forms/test.txt
   ```

## Browser Automation Issues

### Issue: "WebDriver initialization failed"

**Symptoms:**
```
✗ ERROR: WebDriver Initialization Failed: Message: 'chromedriver' executable needs to be in PATH
```

**Diagnosis:**
Chrome browser or ChromeDriver not properly installed.

**Solutions:**

1. **Install Chrome browser:**
   ```bash
   # macOS
   brew install --cask google-chrome
   
   # Ubuntu/Debian
   wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
   sudo dpkg -i google-chrome-stable_current_amd64.deb
   
   # Windows
   # Download from: https://www.google.com/chrome/
   ```

2. **Update Selenium (includes automatic driver management):**
   ```bash
   pip install --upgrade selenium
   # Selenium 4.15+ automatically manages ChromeDriver
   ```

3. **Manual ChromeDriver installation (if needed):**
   ```bash
   # Check Chrome version
   google-chrome --version  # or chrome --version
   
   # Download matching ChromeDriver from:
   # https://chromedriver.chromium.org/downloads
   
   # Add to PATH (Linux/macOS)
   sudo mv chromedriver /usr/local/bin/
   sudo chmod +x /usr/local/bin/chromedriver
   ```

### Issue: "ChromeDriver version mismatch"

**Symptoms:**
```
selenium.common.exceptions.SessionNotCreatedException: Message: session not created: This version of ChromeDriver only supports Chrome version 120
```

**Diagnosis:**
ChromeDriver version doesn't match Chrome browser version.

**Solutions:**

1. **Let Selenium manage drivers automatically:**
   ```bash
   pip install --upgrade selenium
   # Selenium 4.6+ includes Selenium Manager
   ```

2. **Check versions:**
   ```bash
   # Chrome version
   google-chrome --version
   
   # ChromeDriver version
   chromedriver --version
   ```

3. **Download matching ChromeDriver:**
   - Visit: https://chromedriver.chromium.org/downloads
   - Download version matching your Chrome
   - Replace old chromedriver

### Issue: "Form elements not found"

**Symptoms:**
```
✗ ERROR: Form Submission Failed: Could not find element: input[name='name']
```

**Diagnosis:**
Form structure has changed or page didn't load completely.

**Solutions:**

1. **Increase timeout:**
   ```python
   # In form_filler.py, increase wait time
   wait = WebDriverWait(driver, 30)  # Increase from 10 to 30
   ```

2. **Check internet connection:**
   ```bash
   ping forms.office.com
   ```

3. **Manually test form URL:**
   - Open the URL in browser manually
   - Verify form loads correctly
   - Check if form structure has changed

4. **Check for CAPTCHA or login:**
   - Some forms require authentication
   - CAPTCHA cannot be automated
   - May need manual intervention

### Issue: "File upload failed"

**Symptoms:**
```
✗ ERROR: Form Submission Failed: Could not upload file
```

**Diagnosis:**
PDF file path is incorrect or file doesn't exist.

**Solutions:**

1. **Verify PDF was created:**
   ```bash
   ls -la filled_forms/
   ```

2. **Use absolute path:**
   ```python
   # Convert to absolute path
   import os
   pdf_path = os.path.abspath(pdf_output_path)
   ```

3. **Check file permissions:**
   ```bash
   chmod 644 filled_forms/*.pdf
   ```

4. **Verify file size:**
   ```bash
   # Ensure file is not empty or too large
   ls -lh filled_forms/*.pdf
   ```

## Network Issues

### Issue: "Connection timeout"

**Symptoms:**
```
✗ ERROR: Gmail API Error: Connection timeout
```

**Diagnosis:**
Network connectivity issues or firewall blocking.

**Solutions:**

1. **Check internet connection:**
   ```bash
   ping google.com
   ping googleapis.com
   ```

2. **Test API connectivity:**
   ```bash
   curl -I https://www.googleapis.com/gmail/v1/users/me/messages
   ```

3. **Check firewall settings:**
   - Allow outbound HTTPS (port 443)
   - Whitelist: googleapis.com, forms.office.com

4. **Disable VPN temporarily:**
   - Some VPNs block API access
   - Try without VPN to diagnose

5. **Check proxy settings:**
   ```bash
   echo $HTTP_PROXY
   echo $HTTPS_PROXY
   
   # If behind proxy, configure:
   export HTTP_PROXY=http://proxy.example.com:8080
   export HTTPS_PROXY=http://proxy.example.com:8080
   ```

### Issue: "SSL certificate verification failed"

**Symptoms:**
```
ssl.SSLError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed
```

**Diagnosis:**
SSL/TLS certificate validation issues.

**Solutions:**

1. **Update certificates:**
   ```bash
   pip install --upgrade certifi
   ```

2. **Check system time:**
   ```bash
   date
   # If incorrect, certificates may appear expired
   ```

3. **Update Python:**
   ```bash
   python --version
   # Upgrade to latest Python 3.x
   ```

4. **Install system certificates (macOS):**
   ```bash
   /Applications/Python\ 3.x/Install\ Certificates.command
   ```

## Performance Issues

### Issue: "Script is slow"

**Diagnosis:**
Various factors can slow down execution.

**Solutions:**

1. **Check network speed:**
   ```bash
   speedtest-cli  # Install with: pip install speedtest-cli
   ```

2. **Reduce timeout values:**
   ```python
   # In config.py
   TIMEOUT_SECONDS = 5  # Reduce if network is fast
   ```

3. **Close unnecessary applications:**
   - Browser automation uses significant resources
   - Close other browsers and heavy applications

4. **Check system resources:**
   ```bash
   # Linux/macOS
   top
   
   # Windows
   taskmgr
   ```

### Issue: "Browser is slow to load"

**Solutions:**

1. **Use headless mode:**
   ```python
   # In form_filler.py
   options.add_argument('--headless')
   ```

2. **Disable images:**
   ```python
   prefs = {"profile.managed_default_content_settings.images": 2}
   options.add_experimental_option("prefs", prefs)
   ```

3. **Clear browser cache:**
   ```bash
   rm -rf ~/.cache/selenium/
   ```

## Advanced Debugging

### Enable Debug Logging

```python
# In error_handler.py
import logging
logger = setup_logging(log_level=logging.DEBUG)
```

### Capture Screenshots on Error

```python
# In form_filler.py, add to exception handler
try:
    # ... form automation code ...
except Exception as e:
    driver.save_screenshot('error_screenshot.png')
    raise
```

### Test Individual Components

```bash
# Test date calculator
python -c "from date_calculator import calculate_outing_dates; print(calculate_outing_dates())"

# Test configuration
python -c "from config import get_student_info; print(get_student_info())"

# Test Gmail authentication
python -c "from gmail_handler import authenticate_gmail; authenticate_gmail()"
```

### Run with Python Debugger

```bash
python -m pdb main.py
# Commands: n (next), s (step), c (continue), p (print), q (quit)
```

### Check Dependencies

```bash
# List all installed packages
pip list

# Check for conflicts
pip check

# Verify specific versions
pip show selenium google-auth PyPDF2
```

### System Information

```bash
# Python version
python --version

# Operating system
uname -a  # Linux/macOS
systeminfo  # Windows

# Environment variables
env | grep -i python
```

## Still Having Issues?

If none of these solutions work:

1. **Collect diagnostic information:**
   ```bash
   python --version > debug_info.txt
   pip list >> debug_info.txt
   python main.py 2>&1 >> debug_info.txt
   ```

2. **Review full error traceback:**
   - Look for the root cause at the bottom
   - Check for import errors or missing dependencies

3. **Test with minimal configuration:**
   - Create a fresh virtual environment
   - Install only required dependencies
   - Test with minimal config

4. **Check for known issues:**
   - Review project documentation
   - Check if others have reported similar issues

5. **Contact support:**
   - Provide error messages and traceback
   - Include system information
   - Describe steps to reproduce
