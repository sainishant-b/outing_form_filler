# Error Handling and Logging Guide

## Overview

The College Outing Form Automation System includes comprehensive error handling and structured logging to ensure reliable operation and easy troubleshooting.

## Features

### 1. Structured Logging

All components use structured logging with:
- **Timestamps**: Every log entry includes the exact time
- **Component Names**: Identifies which module generated the log
- **Log Levels**: INFO, WARNING, ERROR, DEBUG for different severity levels

Example log output:
```
2025-12-03 11:02:29 - OutingFormAutomation - INFO - [GmailHandler] - Gmail authentication successful
2025-12-03 11:02:30 - OutingFormAutomation - WARNING - [FormFiller] - Roll number field not found
2025-12-03 11:02:31 - OutingFormAutomation - ERROR - [PDFEditor] - PDF template not found at: template.pdf
```

### 2. Retry Logic with Exponential Backoff

Network operations automatically retry on failure with exponential backoff:
- **Gmail API searches**: Retries up to 3 times (delays: 1s, 2s, 4s)
- **Form page loading**: Retries up to 3 times (delays: 2s, 4s, 8s)
- **Configurable**: Can adjust max attempts, initial delay, and backoff factor

Example:
```python
@retry_with_backoff(
    max_attempts=3,
    initial_delay=1.0,
    backoff_factor=2.0,
    exceptions=(HttpError,)
)
def search_outing_emails(service):
    # This function will retry up to 3 times if HttpError occurs
    ...
```

### 3. Custom Exception Classes

Each module defines specific exception types for better error handling:

- **AuthenticationError**: Gmail authentication failures
- **GmailAPIError**: Gmail API operation failures
- **URLNotFoundError**: Microsoft Forms URL extraction failures
- **PDFEditError**: PDF manipulation failures
- **FormSubmissionError**: Form automation failures
- **WebDriverError**: Browser initialization failures
- **ConfigurationError**: Configuration loading failures

### 4. Actionable Error Messages

All error messages include:
- **Clear description** of what went wrong
- **Context** about where/when the error occurred
- **Actionable guidance** on how to fix the issue

Example:
```
AuthenticationError: Failed to load credentials from token.json: Invalid token format

Context: During Gmail authentication

How to fix:
1. Delete token.json file
2. Run the program again to re-authenticate
3. Follow the OAuth2 flow in your browser
```

## Error Handling by Component

### Gmail Handler

**Errors Handled:**
- Missing or invalid OAuth2 credentials
- Expired authentication tokens
- Network connectivity issues
- No matching emails found
- Malformed email content

**Retry Strategy:**
- Gmail API searches retry 3 times with exponential backoff
- Authentication failures do not retry (require user action)

**Example Error:**
```
GmailAPIError: Gmail API search failed: 503 Service Unavailable

Check your internet connection and API permissions.
```

### PDF Editor

**Errors Handled:**
- Missing PDF template file
- Corrupted PDF files
- Invalid date formats
- File write permissions
- Disk space issues

**Retry Strategy:**
- No automatic retries (file operations are deterministic)

**Example Error:**
```
PDFEditError: PDF template not found at: Outing Document 2811.pdf

Please ensure the template file exists at the specified location.
```

### Form Filler

**Errors Handled:**
- WebDriver initialization failures
- Form page load timeouts
- Missing form elements
- File upload failures
- Submit button not found

**Retry Strategy:**
- Form page loading retries 3 times with exponential backoff
- Individual field operations do not retry (logged as warnings)

**Example Error:**
```
FormSubmissionError: Could not locate name field

The form structure may have changed. Please verify the form URL and field names.
```

### Configuration

**Errors Handled:**
- Missing configuration file
- Invalid configuration format
- Missing required fields
- Type validation errors

**Retry Strategy:**
- No automatic retries (configuration errors require user action)

**Example Error:**
```
ConfigurationError: Missing required field: 'email'

Required keys: name, roll_number, student_id, email, mobile, batch, specialization, program, academic_year, purpose, father_name, father_email, father_mobile, mother_name, mother_mobile
```

## Using the Error Handler Module

### Getting a Component Logger

```python
from error_handler import get_component_logger

logger = get_component_logger('MyComponent')
logger.info("Operation started")
logger.warning("Non-critical issue detected")
logger.error("Critical error occurred")
```

### Adding Retry Logic

```python
from error_handler import retry_with_backoff

@retry_with_backoff(
    max_attempts=3,
    initial_delay=1.0,
    backoff_factor=2.0,
    exceptions=(ConnectionError, TimeoutError)
)
def my_network_operation():
    # This will retry on ConnectionError or TimeoutError
    ...
```

### Logging Function Calls

```python
from error_handler import log_function_call

@log_function_call('MyComponent')
def my_function():
    # Entry and exit will be logged automatically
    ...
```

### Formatting Error Messages

```python
from error_handler import format_error_message

try:
    risky_operation()
except Exception as e:
    formatted = format_error_message(
        error=e,
        context="While processing user data",
        actionable_guidance="1. Check input format\n2. Verify data types"
    )
    print(formatted)
```

## Troubleshooting Common Errors

### Authentication Errors

**Symptom:** `AuthenticationError: credentials.json not found`

**Solution:**
1. Follow the Gmail API setup guide: https://developers.google.com/gmail/api/quickstart/python
2. Download OAuth2 credentials
3. Save as `credentials.json` in the project root

---

**Symptom:** `AuthenticationError: Failed to refresh expired credentials`

**Solution:**
1. Delete `token.json` file
2. Run the program again
3. Complete the OAuth2 authentication flow

### PDF Errors

**Symptom:** `PDFEditError: PDF template not found`

**Solution:**
1. Verify `Outing Document 2811.pdf` exists in the project root
2. Check file permissions (must be readable)
3. Ensure the filename matches exactly (case-sensitive)

---

**Symptom:** `PDFEditError: Failed to update PDF dates`

**Solution:**
1. Check that the PDF is not corrupted
2. Verify you have write permissions to the `filled_forms/` directory
3. Ensure sufficient disk space

### Form Submission Errors

**Symptom:** `WebDriverError: Failed to initialize WebDriver`

**Solution:**
1. Install Chrome browser
2. Install ChromeDriver: `pip install chromedriver-autoinstaller`
3. Ensure ChromeDriver version matches Chrome version

---

**Symptom:** `FormSubmissionError: Could not locate name field`

**Solution:**
1. The Microsoft Forms structure may have changed
2. Run with `--debug` flag to capture screenshots
3. Manually verify the form URL is correct
4. Check if form requires authentication

### Network Errors

**Symptom:** `GmailAPIError: Gmail API search failed: Connection timeout`

**Solution:**
1. Check your internet connection
2. Verify firewall settings allow Gmail API access
3. Try again in a few minutes (may be temporary network issue)
4. The system will automatically retry 3 times

## Log Levels

### INFO
- Normal operation progress
- Successful completions
- Configuration loaded
- Files saved

### WARNING
- Non-critical issues
- Optional fields not found
- Retrying operations
- Fallback to alternative methods

### ERROR
- Critical failures
- Operations that cannot continue
- Invalid configurations
- Missing required resources

### DEBUG
- Detailed execution flow
- Function entry/exit
- Variable values
- Internal state changes

## Best Practices

1. **Always check logs first** when troubleshooting issues
2. **Look for ERROR level messages** to identify critical problems
3. **Pay attention to WARNING messages** - they may indicate configuration issues
4. **Use DEBUG level** during development for detailed tracing
5. **Keep credentials secure** - never log sensitive data
6. **Monitor retry attempts** - frequent retries may indicate systemic issues

## Testing Error Handling

Run the error handler test suite:

```bash
python test_error_handler.py
```

This will verify:
- Logging functionality
- Retry mechanisms
- Error message formatting
- Exception handling

## Future Enhancements

Planned improvements to error handling:
- Email notifications on critical errors
- Persistent error logs to file
- Error metrics and reporting
- Automatic error recovery strategies
- Integration with monitoring tools
