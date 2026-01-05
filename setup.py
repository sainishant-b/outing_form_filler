#!/usr/bin/env python3
"""
Setup Wizard for College Outing Form Automation
Guides users through complete setup process.
"""

import os
import sys
import json
import shutil
from pathlib import Path


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header(title):
    clear_screen()
    print("=" * 60)
    print(f"  College Outing Form Automation - Setup Wizard")
    print("=" * 60)
    print(f"\n  {title}\n")
    print("-" * 60)


def print_success(msg):
    print(f"\n✓ {msg}")


def print_error(msg):
    print(f"\n✗ {msg}")


def get_input(prompt, default=None, required=True):
    """Get user input with optional default value."""
    if default:
        prompt = f"{prompt} [{default}]: "
    else:
        prompt = f"{prompt}: "
    
    while True:
        value = input(prompt).strip()
        if not value and default:
            return default
        if not value and required:
            print("  This field is required. Please enter a value.")
            continue
        return value


def get_yes_no(prompt, default='y'):
    """Get yes/no input from user."""
    while True:
        value = input(f"{prompt} [{'Y/n' if default == 'y' else 'y/N'}]: ").strip().lower()
        if not value:
            return default == 'y'
        if value in ['y', 'yes']:
            return True
        if value in ['n', 'no']:
            return False
        print("  Please enter 'y' or 'n'")


def check_dependencies():
    """Check if required Python packages are installed."""
    print_header("Step 1: Checking Dependencies")
    
    required = {
        'selenium': 'selenium',
        'pikepdf': 'pikepdf',
        'google-auth-oauthlib': 'google_auth_oauthlib',
        'google-api-python-client': 'googleapiclient'
    }
    
    missing = []
    for package, import_name in required.items():
        try:
            __import__(import_name)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - NOT INSTALLED")
            missing.append(package)
    
    if missing:
        print(f"\nMissing packages: {', '.join(missing)}")
        if get_yes_no("Install missing packages now?"):
            os.system(f"{sys.executable} -m pip install {' '.join(missing)}")
            print_success("Packages installed!")
        else:
            print_error("Please install missing packages manually:")
            print(f"  pip install {' '.join(missing)}")
            return False
    
    print_success("All dependencies installed!")
    input("\nPress Enter to continue...")
    return True


def collect_student_info():
    """Collect student information from user."""
    print_header("Step 2: Student Information")
    
    print("Please enter your personal details:\n")
    
    info = {}
    
    # Personal Information
    info['name'] = get_input("Full Name (as on college records)")
    info['roll_number'] = get_input("Roll Number")
    info['student_id'] = get_input("Student ID")
    info['email'] = get_input("College Email")
    info['mobile'] = get_input("Mobile Number")
    
    print("\n--- Academic Information ---\n")
    info['batch'] = get_input("Batch/Department", default="CSE")
    info['specialization'] = get_input("Specialization", default="AIML")
    info['program'] = get_input("Program", default="B.Tech")
    info['academic_year'] = get_input("Academic Year (e.g., 2024-2028)")
    
    print("\n--- Outing Information ---\n")
    info['purpose'] = get_input("Default Outing Purpose", default="weekend")
    
    print("\n--- Parent/Guardian Information ---\n")
    info['father_name'] = get_input("Father's Name")
    info['father_email'] = get_input("Father's Email")
    info['father_mobile'] = get_input("Father's Mobile")
    info['mother_name'] = get_input("Mother's Name")
    info['mother_mobile'] = get_input("Mother's Mobile")
    
    print_success("Student information collected!")
    input("\nPress Enter to continue...")
    return info





def setup_pdf_template():
    """Guide user to set up PDF template."""
    print_header("Step 3: PDF Template Setup")
    
    print("You need a PDF template of your outing form with sample dates filled in.")
    print("\nThe template should have these dates (we'll replace them automatically):")
    print("  - Departure date: 28th November")
    print("  - Return date: 30th November")
    print("  - Document date: 27th November, 2025")
    
    print("\n" + "-" * 60)
    
    # Check if template exists
    template_path = "Outing Document 2811.pdf"
    if os.path.exists(template_path):
        print(f"\n✓ Found existing template: {template_path}")
        if get_yes_no("Use this template?"):
            return template_path
    
    print("\nPlease provide your PDF template:")
    print("  1. Place your PDF in this folder, OR")
    print("  2. Enter the full path to your PDF\n")
    
    while True:
        pdf_path = get_input("PDF template path or filename")
        
        # Check if it's just a filename in current directory
        if not os.path.exists(pdf_path):
            if os.path.exists(os.path.join(os.getcwd(), pdf_path)):
                pdf_path = os.path.join(os.getcwd(), pdf_path)
        
        if os.path.exists(pdf_path):
            # Copy to standard location if different
            if pdf_path != template_path:
                shutil.copy(pdf_path, template_path)
                print(f"  Copied to: {template_path}")
            print_success("PDF template configured!")
            input("\nPress Enter to continue...")
            return template_path
        else:
            print_error(f"File not found: {pdf_path}")
            print("Please check the path and try again.\n")


def setup_gmail_api():
    """Guide user through Gmail API setup."""
    print_header("Step 4: Gmail API Setup")
    
    print("The automation uses Gmail API to find outing form emails.")
    print("\nYou need to set up Google Cloud credentials:\n")
    
    # Check if credentials already exist
    if os.path.exists("credentials.json"):
        print("✓ Found existing credentials.json")
        if get_yes_no("Use existing credentials?"):
            return True
    
    print("\n" + "=" * 60)
    print("  GMAIL API SETUP INSTRUCTIONS")
    print("=" * 60)
    print("""
1. Go to: https://console.cloud.google.com/

2. Create a new project (or select existing):
   - Click "Select a project" → "New Project"
   - Name it "Outing Form Automation"
   - Click "Create"

3. Enable Gmail API:
   - Go to "APIs & Services" → "Library"
   - Search for "Gmail API"
   - Click "Enable"

4. Create OAuth credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - If prompted, configure consent screen:
     * User Type: External
     * App name: "Outing Form Automation"
     * Add your email as test user
   - Application type: "Desktop app"
   - Name: "Outing Automation"
   - Click "Create"

5. Download credentials:
   - Click the download icon next to your credential
   - Save as "credentials.json" in this folder
""")
    
    print("-" * 60)
    input("\nComplete the steps above, then press Enter...")
    
    # Verify credentials file exists
    while not os.path.exists("credentials.json"):
        print_error("credentials.json not found!")
        print("Please download and save the credentials file.")
        input("\nPress Enter when ready...")
    
    print_success("Gmail API credentials configured!")
    
    # Test authentication
    print("\nTesting Gmail authentication...")
    print("A browser window will open for you to authorize the app.\n")
    input("Press Enter to continue...")
    
    try:
        from gmail_handler import authenticate_gmail
        authenticate_gmail()
        print_success("Gmail authentication successful!")
    except Exception as e:
        print_error(f"Authentication failed: {e}")
        print("\nPlease check your credentials and try again.")
        return False
    
    input("\nPress Enter to continue...")
    return True


def setup_browser():
    """Check browser setup."""
    print_header("Step 5: Browser Setup")
    
    print("The automation uses Brave or Chrome browser.\n")
    
    # Check for Brave
    brave_path = r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    
    if os.path.exists(brave_path):
        print("✓ Brave browser found")
        browser = "brave"
    elif os.path.exists(chrome_path):
        print("✓ Chrome browser found")
        browser = "chrome"
    else:
        print("⚠ No supported browser found!")
        print("\nPlease install Brave or Chrome browser.")
        print("  Brave: https://brave.com/download/")
        print("  Chrome: https://www.google.com/chrome/")
        input("\nPress Enter after installing a browser...")
        return setup_browser()
    
    print("\n--- Microsoft Account Login ---")
    print("\nYou'll need to log into your Microsoft account once.")
    print("The automation will save your session for future use.")
    
    if get_yes_no("\nOpen browser to log into Microsoft now?"):
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        options = Options()
        if browser == "brave":
            options.binary_location = brave_path
        
        profile_dir = os.path.join(os.getcwd(), "brave_automation_profile")
        os.makedirs(profile_dir, exist_ok=True)
        options.add_argument(f"user-data-dir={profile_dir}")
        options.add_argument('--start-maximized')
        
        driver = webdriver.Chrome(options=options)
        driver.get("https://login.microsoftonline.com")
        
        print("\n" + "=" * 60)
        print("  Please log into your Microsoft account in the browser")
        print("  Close the browser when done")
        print("=" * 60)
        
        input("\nPress Enter after logging in and closing the browser...")
        
        try:
            driver.quit()
        except:
            pass
    
    print_success("Browser setup complete!")
    input("\nPress Enter to continue...")
    return True


def generate_config(student_info, pdf_template):
    """Generate config.py with user's information."""
    print_header("Step 6: Generating Configuration")
    
    config_content = f'''# Configuration Module
# Auto-generated by setup wizard

"""
Student information and system configuration.
DO NOT commit this file with real personal information to version control.
"""

# Student Information
STUDENT_INFO = {{
    # Personal Information
    "name": "{student_info['name']}",
    "roll_number": "{student_info['roll_number']}",
    "student_id": "{student_info['student_id']}",
    "email": "{student_info['email']}",
    "mobile": "{student_info['mobile']}",
    
    # Academic Information
    "batch": "{student_info['batch']}",
    "specialization": "{student_info['specialization']}",
    "program": "{student_info['program']}",
    "academic_year": "{student_info['academic_year']}",
    
    # Outing Information
    "purpose": "{student_info['purpose']}",
    
    # Parent Information
    "father_name": "{student_info['father_name']}",
    "father_email": "{student_info['father_email']}",
    "father_mobile": "{student_info['father_mobile']}",
    "mother_name": "{student_info['mother_name']}",
    "mother_mobile": "{student_info['mother_mobile']}"
}}

# Gmail API Configuration
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# File Paths
PDF_TEMPLATE_PATH = '{pdf_template}'
OUTPUT_FOLDER = 'filled_forms/'

# System Configuration
MAX_RETRIES = 3
TIMEOUT_SECONDS = 10


# Required Fields for Validation
REQUIRED_STUDENT_FIELDS = [
    "name", "roll_number", "student_id", "email", "mobile",
    "batch", "specialization", "program", "academic_year", "purpose",
    "father_name", "father_email", "father_mobile", "mother_name", "mother_mobile"
]


class ConfigurationError(Exception):
    """Custom exception for configuration-related errors."""
    pass


def validate_student_info(student_info: dict) -> None:
    """Validates that all required fields are present."""
    missing = [f for f in REQUIRED_STUDENT_FIELDS if not student_info.get(f)]
    if missing:
        raise ConfigurationError(f"Missing fields: {{', '.join(missing)}}")


def get_student_info() -> dict:
    """Retrieves validated student information."""
    validate_student_info(STUDENT_INFO)
    return STUDENT_INFO.copy()
'''
    
    # Backup existing config if present
    if os.path.exists("config.py"):
        shutil.copy("config.py", "config.py.backup")
        print("  Backed up existing config.py")
    
    with open("config.py", "w") as f:
        f.write(config_content)
    
    print_success("Configuration file generated!")
    print("\n  File: config.py")
    print("  Backup: config.py.backup (if existed)")
    
    input("\nPress Enter to continue...")
    return True


def show_summary(student_info):
    """Show setup summary."""
    print_header("Setup Complete!")
    
    print("Your automation is now configured:\n")
    print(f"  Student: {student_info['name']}")
    print(f"  Roll Number: {student_info['roll_number']}")
    print(f"  Email: {student_info['email']}")
    print("  Gmail API: Configured (form URL extracted automatically)")
    
    print("\n" + "=" * 60)
    print("  HOW TO USE")
    print("=" * 60)
    print("""
Run the automation:
   python main.py

The automation will:
   1. Search Gmail for outing form emails
   2. Extract the form URL automatically
   3. Calculate dates for next weekend
   4. Update your PDF with correct dates
   5. Fill and submit the Microsoft Form
""")
    
    print("=" * 60)
    print("\n✓ Setup complete! You're ready to go.")
    print("\nRun 'python main.py' to start the automation.\n")


def main():
    """Main setup wizard."""
    print_header("Welcome!")
    
    print("This wizard will help you set up the College Outing Form Automation.")
    print("\nYou'll need:")
    print("  1. Your student information")
    print("  2. Gmail API credentials (we'll guide you)")
    print("  3. A PDF template of the outing form")
    print("\nNote: Form URL will be extracted automatically from your Gmail!")
    
    print("\n" + "-" * 60)
    input("\nPress Enter to begin setup...")
    
    # Step 1: Check dependencies
    if not check_dependencies():
        print_error("Please install dependencies and run setup again.")
        return
    
    # Step 2: Collect student info
    student_info = collect_student_info()
    
    # Step 3: Setup PDF template
    pdf_template = setup_pdf_template()
    
    # Step 4: Setup Gmail API
    if not setup_gmail_api():
        print_error("Gmail setup failed. Please try again.")
        return
    
    # Step 5: Setup browser
    if not setup_browser():
        print_error("Browser setup failed. Please try again.")
        return
    
    # Step 6: Generate config
    generate_config(student_info, pdf_template)
    
    # Show summary
    show_summary(student_info)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nSetup error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
