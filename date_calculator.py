# Date Calculator Module
# Purpose: Calculate and format outing dates

"""
This module handles date calculations for determining upcoming Friday,
Sunday return date, and document date for the College Outing Form Automation System.
"""

from datetime import datetime, timedelta
from typing import Dict


def get_upcoming_friday(from_date: datetime = None) -> datetime:
    """
    Calculates the upcoming Friday from the given date.
    If the given date is already Friday, returns that date.
    If no date is provided, uses the current date.
    
    Args:
        from_date: The date to calculate from (defaults to today)
        
    Returns:
        datetime object representing the upcoming Friday
        
    Example:
        >>> # If today is Wednesday, Nov 27, 2024
        >>> get_upcoming_friday()
        datetime(2024, 11, 29)  # Friday, Nov 29, 2024
    """
    if from_date is None:
        from_date = datetime.now()
    
    # Get the current day of week (0=Monday, 4=Friday, 6=Sunday)
    current_weekday = from_date.weekday()
    
    # If today is Friday (4), return today
    if current_weekday == 4:
        return from_date
    
    # Calculate days until Friday
    # If current_weekday < 4: days_until_friday = 4 - current_weekday
    # If current_weekday > 4: days_until_friday = 7 - current_weekday + 4
    days_until_friday = (4 - current_weekday) % 7
    
    # If the result is 0 and we're not on Friday, it means we need next Friday
    if days_until_friday == 0:
        days_until_friday = 7
    
    return from_date + timedelta(days=days_until_friday)


def calculate_outing_dates(from_date: datetime = None) -> Dict[str, str]:
    """
    Calculates all required dates for the outing form.
    
    - Departure date: Upcoming Friday
    - Return date: Sunday (2 days after Friday)
    - Document date: Thursday (1 day before Friday)
    
    Args:
        from_date: The date to calculate from (defaults to today)
        
    Returns:
        Dictionary with formatted date strings:
        {
            'departure': 'DDth Month, YYYY',
            'return': 'DDth Month, YYYY',
            'document': 'DDth Month, YYYY'
        }
        
    Example:
        >>> calculate_outing_dates(datetime(2024, 11, 27))
        {
            'departure': '29th November, 2024',
            'return': '1st December, 2024',
            'document': '28th November, 2024'
        }
    """
    # Get the upcoming Friday
    friday = get_upcoming_friday(from_date)
    
    # Calculate return date (Sunday, 2 days after Friday)
    sunday = friday + timedelta(days=2)
    
    # Calculate document date (Thursday, 1 day before Friday)
    thursday = friday - timedelta(days=1)
    
    # Format all dates with ordinal suffixes
    return {
        'departure': format_date_with_ordinal(friday),
        'return': format_date_with_ordinal(sunday),
        'document': format_date_with_ordinal(thursday)
    }


def format_date_with_ordinal(date: datetime) -> str:
    """
    Formats a date with ordinal suffix (1st, 2nd, 3rd, 4th, etc.).
    
    Args:
        date: datetime object to format
        
    Returns:
        Formatted date string in format "DDth Month, YYYY"
        
    Example:
        >>> format_date_with_ordinal(datetime(2024, 11, 1))
        '1st November, 2024'
        >>> format_date_with_ordinal(datetime(2024, 11, 22))
        '22nd November, 2024'
        >>> format_date_with_ordinal(datetime(2024, 11, 13))
        '13th November, 2024'
    """
    day = date.day
    
    # Determine the ordinal suffix
    if 10 <= day % 100 <= 20:
        # Special case for 11th, 12th, 13th, etc.
        suffix = 'th'
    else:
        # Use the last digit to determine suffix
        suffix_map = {1: 'st', 2: 'nd', 3: 'rd'}
        suffix = suffix_map.get(day % 10, 'th')
    
    # Format: "DDth Month, YYYY"
    month_name = date.strftime('%B')  # Full month name
    year = date.year
    
    return f"{day}{suffix} {month_name}, {year}"
