# Configuration Template
# Copy this file to config.py and fill in your details
# Or run: python setup.py

"""
Student information and system configuration.
DO NOT commit config.py with real personal information to version control.
"""

# Student Information Dictionary
STUDENT_INFO = {
    # Personal Information
    "name": "Your Full Name",
    "roll_number": "Your Roll Number",
    "student_id": "Your Student ID",
    "email": "your.email@college.edu",
    "mobile": "Your Mobile Number",
    
    # Academic Information
    "batch": "CSE",
    "specialization": "Your Specialization",
    "program": "B.Tech",
    "academic_year": "2024-2028",
    
    # Outing Information
    "purpose": "weekend",
    
    # Parent Information
    "father_name": "Father's Full Name",
    "father_email": "father.email@example.com",
    "father_mobile": "Father's Mobile",
    "mother_name": "Mother's Full Name",
    "mother_mobile": "Mother's Mobile"
}

# Gmail API Configuration
# Form URL is extracted automatically from Gmail - no need to configure!
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# File Paths
PDF_TEMPLATE_PATH = 'Outing Document 2811.pdf'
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
        raise ConfigurationError(f"Missing fields: {', '.join(missing)}")


def get_student_info() -> dict:
    """Retrieves validated student information."""
    validate_student_info(STUDENT_INFO)
    return STUDENT_INFO.copy()
