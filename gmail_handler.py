# Gmail Handler Module
# Purpose: Interface with Gmail API to find and extract form links

"""
This module handles Gmail API authentication and email processing
for the College Outing Form Automation System.
"""

import os
import re
import base64
from typing import List, Dict, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build, Resource
from googleapiclient.errors import HttpError

from config import GMAIL_SCOPES
from error_handler import get_component_logger, retry_with_backoff, log_function_call

# Get component logger
logger = get_component_logger('GmailHandler')


class AuthenticationError(Exception):
    """Raised when Gmail authentication fails"""
    pass


class GmailAPIError(Exception):
    """Raised when Gmail API operations fail"""
    pass


class URLNotFoundError(Exception):
    """Raised when Microsoft Forms URL cannot be extracted"""
    pass


@log_function_call('GmailHandler')
def authenticate_gmail() -> Resource:
    """
    Authenticates with Gmail API using OAuth2 credentials.
    
    This function handles the OAuth2 flow for Gmail API authentication.
    It will use existing token.json if available, or prompt for authorization
    if credentials are missing or expired.
    
    Returns:
        Resource: Gmail API service object that can be used for API calls
        
    Raises:
        AuthenticationError: If credentials are invalid or authentication fails
    """
    TOKEN_FILE = 'token.json'
    CREDENTIALS_FILE = 'credentials.json'
    
    logger.info("Starting Gmail authentication")
    creds = None
    
    # Check if token.json exists with saved credentials
    if os.path.exists(TOKEN_FILE):
        try:
            logger.debug(f"Loading credentials from {TOKEN_FILE}")
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, GMAIL_SCOPES)
        except Exception as e:
            logger.error(f"Failed to load credentials from {TOKEN_FILE}: {str(e)}")
            raise AuthenticationError(
                f"Failed to load credentials from {TOKEN_FILE}: {str(e)}\n"
                f"Try deleting {TOKEN_FILE} and re-authenticating."
            )
    
    # If credentials don't exist or are invalid, authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                logger.info("Refreshing expired credentials")
                creds.refresh(Request())
            except Exception as e:
                logger.error(f"Failed to refresh credentials: {str(e)}")
                raise AuthenticationError(
                    f"Failed to refresh expired credentials: {str(e)}\n"
                    f"Try deleting {TOKEN_FILE} and re-authenticating."
                )
        else:
            # Check if credentials.json exists
            if not os.path.exists(CREDENTIALS_FILE):
                logger.error(f"{CREDENTIALS_FILE} not found")
                raise AuthenticationError(
                    f"{CREDENTIALS_FILE} not found.\n"
                    "Please follow the Gmail API setup guide:\n"
                    "https://developers.google.com/gmail/api/quickstart/python\n"
                    f"Download your OAuth2 credentials and save as '{CREDENTIALS_FILE}'"
                )
            
            try:
                logger.info("Starting OAuth2 authentication flow")
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_FILE, GMAIL_SCOPES
                )
                creds = flow.run_local_server(port=0)
                logger.info("OAuth2 authentication completed successfully")
            except Exception as e:
                logger.error(f"OAuth2 authentication flow failed: {str(e)}")
                raise AuthenticationError(
                    f"OAuth2 authentication flow failed: {str(e)}\n"
                    f"Verify that {CREDENTIALS_FILE} is valid and has correct permissions."
                )
        
        # Save credentials for future use
        try:
            with open(TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
            logger.debug(f"Credentials saved to {TOKEN_FILE}")
        except Exception as e:
            # Non-fatal error, just warn
            logger.warning(f"Could not save {TOKEN_FILE}: {str(e)}")
    
    # Build and return Gmail service
    try:
        logger.info("Building Gmail API service")
        service = build('gmail', 'v1', credentials=creds)
        logger.info("Gmail authentication successful")
        return service
    except Exception as e:
        logger.error(f"Failed to build Gmail API service: {str(e)}")
        raise AuthenticationError(
            f"Failed to build Gmail API service: {str(e)}"
        )


@log_function_call('GmailHandler')
@retry_with_backoff(
    max_attempts=3,
    initial_delay=1.0,
    backoff_factor=2.0,
    exceptions=(HttpError,),
    logger_name='GmailHandler'
)
def search_outing_emails(service: Resource) -> List[Dict]:
    """
    Searches Gmail for emails containing 'outing' or 'form' keywords.
    
    This function queries the Gmail API for messages that contain either
    'outing' or 'form' in the subject or body. It returns the most recent
    matching emails.
    
    Args:
        service: Gmail API service object from authenticate_gmail()
        
    Returns:
        List[Dict]: List of matching email messages, sorted by most recent first.
                    Each dict contains message metadata and content.
        
    Raises:
        GmailAPIError: If the Gmail API search fails
    """
    try:
        # Search for emails with 'outing' OR 'form' in subject or body
        query = 'outing OR form'
        logger.info(f"Searching for emails with query: '{query}'")
        
        # Call Gmail API to search messages
        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=10  # Get up to 10 most recent matches
        ).execute()
        
        messages = results.get('messages', [])
        
        if not messages:
            logger.info("No matching emails found")
            return []
        
        logger.info(f"Found {len(messages)} matching email(s)")
        
        # Fetch full message details for each matching message
        detailed_messages = []
        for message in messages:
            try:
                msg = service.users().messages().get(
                    userId='me',
                    id=message['id'],
                    format='full'
                ).execute()
                detailed_messages.append(msg)
                logger.debug(f"Retrieved message {message['id']}")
            except HttpError as e:
                # Skip messages that can't be retrieved
                logger.warning(f"Could not retrieve message {message['id']}: {str(e)}")
                continue
        
        logger.info(f"Successfully retrieved {len(detailed_messages)} email(s)")
        return detailed_messages
        
    except HttpError as e:
        logger.error(f"Gmail API search failed: {str(e)}")
        raise GmailAPIError(
            f"Gmail API search failed: {str(e)}\n"
            "Check your internet connection and API permissions."
        )
    except Exception as e:
        logger.error(f"Unexpected error during email search: {str(e)}")
        raise GmailAPIError(
            f"Unexpected error during email search: {str(e)}"
        )


@log_function_call('GmailHandler')
def extract_forms_url(message: Dict) -> str:
    """
    Extracts Microsoft Forms URL from email content using regex.
    
    This function searches through the email message body (both plain text
    and HTML parts) to find a Microsoft Forms URL. It uses regex pattern
    matching to identify valid forms.office.com URLs.
    
    Args:
        message: Gmail message dict from search_outing_emails()
        
    Returns:
        str: Microsoft Forms URL (e.g., https://forms.office.com/...)
        
    Raises:
        URLNotFoundError: If no valid Microsoft Forms URL is found
    """
    logger.info("Extracting Microsoft Forms URL from email")
    
    # Regex pattern for Microsoft Forms URLs
    forms_url_pattern = r'https://forms\.office\.com/[^\s<>"\'\)]*'
    
    try:
        # Extract message body from payload
        payload = message.get('payload', {})
        
        # Function to decode base64 encoded content
        def decode_body(data: str) -> str:
            if data:
                try:
                    return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                except Exception:
                    return ""
            return ""
        
        # Collect all text content from message
        text_content = []
        
        # Recursive function to extract all parts
        def extract_parts_recursive(part):
            """Recursively extract text from all email parts."""
            # If this part has nested parts, recurse
            if 'parts' in part:
                for subpart in part['parts']:
                    extract_parts_recursive(subpart)
            else:
                # This is a leaf part, try to extract body
                body_data = part.get('body', {}).get('data', '')
                if body_data:
                    decoded = decode_body(body_data)
                    if decoded:
                        text_content.append(decoded)
        
        # Check if message has parts (multipart message)
        if 'parts' in payload:
            for part in payload['parts']:
                extract_parts_recursive(part)
        else:
            # Single part message
            body_data = payload.get('body', {}).get('data', '')
            if body_data:
                text_content.append(decode_body(body_data))
        
        # Search for Microsoft Forms URL in all text content
        for content in text_content:
            matches = re.findall(forms_url_pattern, content)
            if matches:
                # Return the first valid URL found
                # Clean up any trailing characters that might have been captured
                url = matches[0].rstrip('.,;:!?')
                logger.info(f"Found Microsoft Forms URL: {url[:60]}...")
                return url
        
        # If no URL found, raise error
        logger.error("No Microsoft Forms URL found in email")
        raise URLNotFoundError(
            "No Microsoft Forms URL found in email.\n"
            "Please verify that the email contains a valid forms.office.com link."
        )
        
    except URLNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Error while extracting URL: {str(e)}")
        raise URLNotFoundError(
            f"Error while extracting URL from email: {str(e)}"
        )


def get_most_recent_email(messages: List[Dict]) -> Dict:
    """
    Selects the most recent email from a list of messages.
    
    Args:
        messages: List of Gmail message dicts
        
    Returns:
        Dict: The most recent message (highest internalDate)
        
    Raises:
        ValueError: If messages list is empty
    """
    if not messages:
        raise ValueError("Cannot select most recent from empty message list")
    
    # Sort by internalDate (timestamp in milliseconds)
    # Gmail messages have internalDate field
    sorted_messages = sorted(
        messages,
        key=lambda msg: int(msg.get('internalDate', 0)),
        reverse=True
    )
    
    return sorted_messages[0]
