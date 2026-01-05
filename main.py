# Main Orchestrator
# Purpose: Coordinate all components in proper sequence

"""
Main entry point for the College Outing Form Automation System.
Coordinates the execution flow and handles high-level error management.
"""

import sys
import traceback
from datetime import datetime

# Import all required modules
from config import get_student_info, ConfigurationError, PDF_TEMPLATE_PATH
from gmail_handler import (
    authenticate_gmail, 
    search_outing_emails, 
    extract_forms_url,
    get_most_recent_email,
    AuthenticationError,
    GmailAPIError,
    URLNotFoundError
)
from date_calculator import calculate_outing_dates
from pdf_editor import update_pdf_dates, PDFEditError
from error_handler import get_component_logger

# Get component logger
logger = get_component_logger('MainOrchestrator')


def print_step(step_number: int, message: str):
    """Prints a formatted step message to console."""
    print(f"\n{'='*60}")
    print(f"STEP {step_number}: {message}")
    print(f"{'='*60}")


def print_success(message: str):
    """Prints a success message to console."""
    print(f"\n✓ SUCCESS: {message}")


def print_error(message: str):
    """Prints an error message to console."""
    print(f"\n✗ ERROR: {message}", file=sys.stderr)


def main():
    """
    Main orchestrator function that coordinates all components in sequence.
    
    Returns:
        int: Exit code (0 for success, 1 for failure)
    """
    print("\n" + "="*60)
    print("College Outing Form Automation System")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    logger.info("Starting College Outing Form Automation System")
    
    try:
        # Step 1: Load Configuration
        print_step(1, "Loading Configuration")
        try:
            student_info = get_student_info()
            print_success("Configuration loaded successfully")
            print(f"   Student: {student_info.get('name', 'N/A')}")
            print(f"   Roll Number: {student_info.get('roll_number', 'N/A')}")
        except ConfigurationError as e:
            print_error(f"Configuration Error: {str(e)}")
            return 1
        
        # Step 2: Authenticate with Gmail
        print_step(2, "Authenticating with Gmail API")
        try:
            gmail_service = authenticate_gmail()
            print_success("Gmail authentication successful")
        except AuthenticationError as e:
            print_error(f"Gmail Authentication Failed: {str(e)}")
            return 1
        
        # Step 3: Search for Outing Form Emails
        print_step(3, "Searching for Outing Form Emails")
        try:
            emails = search_outing_emails(gmail_service)
            if not emails:
                print_error("No outing form emails found in your inbox.")
                return 1
            print_success(f"Found {len(emails)} matching email(s)")
            most_recent = get_most_recent_email(emails)
        except GmailAPIError as e:
            print_error(f"Gmail API Error: {str(e)}")
            return 1
        
        # Step 4: Extract Microsoft Forms URL
        print_step(4, "Extracting Microsoft Forms URL")
        try:
            forms_url = extract_forms_url(most_recent)
            print_success("Microsoft Forms URL extracted")
            print(f"   URL: {forms_url[:60]}..." if len(forms_url) > 60 else f"   URL: {forms_url}")
        except URLNotFoundError as e:
            print_error(f"URL Extraction Failed: {str(e)}")
            return 1
        
        # Step 5: Calculate Outing Dates
        print_step(5, "Calculating Outing Dates")
        dates = calculate_outing_dates()
        print_success("Outing dates calculated")
        print(f"   Departure (Friday): {dates['departure']}")
        print(f"   Return (Sunday): {dates['return']}")
        print(f"   Document Date: {dates['document']}")
        
        # Step 6: Edit PDF Template
        print_step(6, "Updating PDF Template with Dates")
        try:
            pdf_output_path = update_pdf_dates(PDF_TEMPLATE_PATH, dates)
            print_success("PDF template updated successfully")
            print(f"   Output file: {pdf_output_path}")
        except (PDFEditError, FileNotFoundError) as e:
            print_error(f"PDF Update Failed: {str(e)}")
            return 1
        
        # Step 7: Run Form Filler (handles browser + form submission)
        print_step(7, "Running Form Filler")
        print("   Launching form_filler_final.py...")
        
        # Import and run the form filler with extracted URL and generated PDF
        from form_filler_final import main as run_form_filler
        run_form_filler(form_url=forms_url, pdf_path=pdf_output_path, dates=dates)
        
        logger.info("Automation completed")
        return 0
        
    except KeyboardInterrupt:
        print_error("Process interrupted by user")
        return 1
    except Exception as e:
        print_error(f"Unexpected Error: {str(e)}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
