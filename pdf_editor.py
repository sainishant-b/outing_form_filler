# PDF Editor Module
# Purpose: Modify PDF template with calculated dates

"""
This module handles PDF template loading, date field updates,
and saving filled PDFs for the College Outing Form Automation System.

This implementation uses pikepdf to directly manipulate PDF content streams
and replace date text, similar to backspacing and typing new text.
"""

import pikepdf
import re
from typing import Dict
from datetime import datetime
import os

from error_handler import get_component_logger, log_function_call

# Get component logger
logger = get_component_logger('PDFEditor')


class PDFEditError(Exception):
    """Custom exception for PDF editing errors."""
    pass


@log_function_call('PDFEditor')
def load_pdf_template(template_path: str) -> pikepdf.Pdf:
    """
    Loads the PDF template from filesystem.
    
    Args:
        template_path: Path to the PDF template file
        
    Returns:
        pikepdf.Pdf object
        
    Raises:
        FileNotFoundError: If template doesn't exist
        PDFEditError: If PDF cannot be read
        
    Example:
        >>> pdf = load_pdf_template('Outing Document 2811.pdf')
        >>> len(pdf.pages)
        1
    """
    logger.info(f"Loading PDF template from: {template_path}")
    
    if not os.path.exists(template_path):
        logger.error(f"PDF template not found at: {template_path}")
        raise FileNotFoundError(
            f"PDF template not found at: {template_path}\n"
            f"Please ensure the template file exists at the specified location."
        )
    
    try:
        pdf = pikepdf.Pdf.open(template_path)
        # Verify PDF is readable
        if len(pdf.pages) == 0:
            logger.error("PDF template has no pages")
            raise PDFEditError("PDF template has no pages")
        
        logger.info(f"PDF template loaded successfully ({len(pdf.pages)} page(s))")
        return pdf
    except FileNotFoundError:
        raise
    except Exception as e:
        logger.error(f"Failed to load PDF template: {str(e)}")
        raise PDFEditError(f"Failed to load PDF template: {str(e)}")


def _replace_text_in_content_stream(content_stream: bytes, old_text: str, new_text: str) -> bytes:
    """
    Replace text in a PDF content stream.
    
    PDF text is encoded in a special format. In this PDF:
    - Departure: "28th November" is encoded as: (28th) ... (!) ... (ove) (mb) (e) (r)
      where (!) is actually "N" in font TT3
    - Return: "30th November" is encoded as: (30t) 0.2 (h N) -0.2 (ove) 0.2 (m) 0.2 (be) 0.2 (r )
    - Document: "Date:27th November , 2025" is encoded as: (:27th) ... (!) ... (ove) (mb) (e) (r) ( , 2025)
    
    Args:
        content_stream: The PDF content stream as bytes
        old_text: Text to find and replace
        new_text: New text to insert
        
    Returns:
        Modified content stream
    """
    # Decode the content stream
    content = content_stream.decode('latin-1', errors='ignore')
    
    # Handle different date patterns
    if "28th November" in old_text:
        # Departure date: "28th November"
        new_day = new_text.split()[0]  # "29th"
        new_month = new_text.split()[1].rstrip(',')  # "November" or "December"
        
        # Replace the day part
        content = content.replace("(28th)", "({})".format(new_day))
        
        # If month changed, replace month parts
        if new_month != "November":
            # Replace the entire month pattern including the special font character
            # Old: (!) in TT3 font + (ove) 0.2 (mb) -0.2 (e) 0.2 (r) in TT1 font
            # The (!) character is "N" in special font
            # We'll replace the whole pattern with the new month
            old_month_pattern = "] TJ /TT3 1 Tf [ (!) -0.2 ] TJ /TT1 1 Tf [ (ove) 0.2 (mb) -0.2\n(e) 0.2 (r) 18."
            new_month_pattern = "] TJ /TT1 1 Tf [ ({}) 18.".format(new_month)
            content = content.replace(old_month_pattern, new_month_pattern)
    
    elif "30th November" in old_text:
        # Return date: "30th November"
        new_day = new_text.split()[0]  # "1st"
        new_month = new_text.split()[1].rstrip(',')  # "November" or "December"
        
        # The return date is encoded as: (30t) 0.2 (h N) -0.2 (ove) 0.2 (m)\n0.2 (be) 0.2 (r )
        # We need to replace the entire pattern
        
        if new_month == "November":
            # Same month, just replace day
            # Replace (30t) with (1s) and (h N) with (t N)
            content = content.replace("(30t)", f"({new_day[:-2]})")  # "1s" from "1st"
            content = content.replace("(h N)", f"({new_day[-2:]} N)")  # "t N" from "1st"
        else:
            # Different month - replace the whole pattern
            # Pattern: (30t) 0.2 (h N) -0.2 (ove) 0.2 (m)\n0.2 (be) 0.2 (r )
            old_pattern = "(30t) 0.2 (h N) -0.2 (ove) 0.2 (m)\n0.2 (be) 0.2 (r )"
            new_pattern = f"({new_day} {new_month} )"
            content = content.replace(old_pattern, new_pattern)
    
    elif "27th November , 2025" in old_text:
        # Document date: "Date:27th November , 2025"
        # Complete structure across 3 lines:
        # (:27th) -0.2 ( ) ] TJ\n/TT3 1 Tf [ (!) -0.2 ] TJ /TT1 1 Tf [ (ove) 0.2 (mb) -0.2 (e) 0.2 (r) 18.2\n( , 2025)
        
        new_day = new_text.split()[0]  # Extract day from "4th December, 2025"
        new_month = new_text.split()[1].rstrip(',')  # Extract month "December"
        new_year = new_text.split()[-1]  # Extract year "2025"
        
        # Replace the entire date pattern as one unit
        # Old pattern (exact match from PDF)
        old_pattern = "(:27th) -0.2 ( ) ] TJ\n/TT3 1 Tf [ (!) -0.2 ] TJ /TT1 1 Tf [ (ove) 0.2 (mb) -0.2 (e) 0.2 (r) 18.2\n( , 2025)"
        
        # Construct new pattern with mixed fonts
        # TT1 (Bold) has 0, 2, 5, 6, 7, 8 (missing 1, 3, 4, 9)
        # TT2 (Regular) has 0, 1, 2, 3, 4, 7, 8, 9 (missing 5, 6)
        # We must switch fonts dynamically.
        
        full_date_str = "{} {} , {}".format(new_day, new_month, new_year)
        
        # Start by closing the previous text object
        new_pattern = "(:) ] TJ"
        
        current_chunk = ""
        current_font = None # 'TT1' or 'TT2'
        
        def get_required_font(char):
            if char in ['5', '6']:
                return 'TT1'
            return 'TT2' # Default to TT2 for everything else (letters, punctuation, other digits)
            
        # Build chunks
        chunks = []
        for char in full_date_str:
            req_font = get_required_font(char)
            if current_font is None:
                current_font = req_font
                current_chunk = char
            elif req_font != current_font:
                chunks.append((current_font, current_chunk))
                current_font = req_font
                current_chunk = char
            else:
                current_chunk += char
        if current_chunk:
            chunks.append((current_font, current_chunk))
            
        # Construct PDF stream commands
        for i, (font, text) in enumerate(chunks):
            is_last = (i == len(chunks) - 1)
            
            # Add font switch and text
            # If it's the last chunk, we leave the array open for the existing " ] TJ" in the file
            if is_last:
                new_pattern += " /{} 1 Tf [ ({})".format(font, text)
            else:
                new_pattern += " /{} 1 Tf [ ({}) ] TJ".format(font, text)
        
        content = content.replace(old_pattern, new_pattern)
    
    return content.encode('latin-1', errors='ignore')


@log_function_call('PDFEditor')
def update_pdf_dates(template_path: str, dates: Dict[str, str], output_path: str = None) -> str:
    """
    Updates date fields in PDF by finding and replacing text in the content stream.
    
    The PDF is a pre-filled document with student and parent information. Only the three
    date fields need to be updated:
    - Leave date (departure): "28th November" -> dates['departure'] (without year)
    - Return date: "30th November 6pm" -> dates['return'] + " 6pm" (without year)
    - Document date: "27th November , 2025" -> dates['document']
    
    Args:
        template_path: Path to template PDF (Outing Document 2811.pdf)
        dates: Dictionary with 'departure', 'return', 'document' keys in format "DDth Month, YYYY"
        output_path: Where to save filled PDF. If None, generates filename using pattern
                    "Outing_Document_Filled_{date}.pdf" in filled_forms/ directory
        
    Returns:
        Path to saved PDF file
        
    Raises:
        PDFEditError: If update fails
        FileNotFoundError: If template doesn't exist
        
    Example:
        >>> dates = {
        ...     'departure': '29th November, 2024',
        ...     'return': '1st December, 2024',
        ...     'document': '28th November, 2024'
        ... }
        >>> update_pdf_dates('template.pdf', dates, 'filled.pdf')
        'filled.pdf'
    """
    logger.info("Starting PDF date update")
    
    try:
        # Validate dates dictionary
        required_keys = ['departure', 'return', 'document']
        for key in required_keys:
            if key not in dates:
                logger.error(f"Missing required date key: {key}")
                raise PDFEditError(
                    f"Missing required date key: {key}\n"
                    f"Required keys: {', '.join(required_keys)}"
                )
        
        # Generate output path if not provided
        if output_path is None:
            # Use document date for filename
            date_str = dates['document'].replace(',', '').replace(' ', '_')
            output_path = "filled_forms/Outing_Document_Filled_{}.pdf".format(date_str)
        
        logger.info(f"Output path: {output_path}")
        logger.debug(f"Dates to update: departure={dates['departure']}, return={dates['return']}, document={dates['document']}")
        
        # Load the PDF template
        pdf = load_pdf_template(template_path)
        
        # Get the first page (form is single page)
        page = pdf.pages[0]
        
        # Extract the content stream
        if '/Contents' not in page:
            raise PDFEditError("PDF page has no content stream")
        
        # Get content stream
        contents = page.Contents
        if not isinstance(contents, list):
            contents = [contents]
        
        # Process each content stream
        for i, content_obj in enumerate(contents):
            content_stream = content_obj.read_bytes()
            
            # Prepare date replacements
            # The PDF has dates in format "28th November" (no year for departure/return)
            # and "27th November , 2025" for document date
            
            # Extract just "DDth Month" from our dates (remove ", YYYY")
            departure_short = dates['departure'].rsplit(',', 1)[0].strip()  # "29th November"
            return_short = dates['return'].rsplit(',', 1)[0].strip()  # "1st December"
            
            # Old dates from the template
            old_departure = "28th November"
            old_return = "30th November"
            old_document = "27th November , 2025"
            
            # Replace dates in content stream
            content_stream = _replace_text_in_content_stream(content_stream, old_departure, departure_short)
            content_stream = _replace_text_in_content_stream(content_stream, old_return, return_short)
            content_stream = _replace_text_in_content_stream(content_stream, old_document, dates['document'])
            
            # Update the content stream
            content_obj.write(content_stream)
        
        # Create output directory if it doesn't exist
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            logger.info(f"Creating output directory: {output_dir}")
            os.makedirs(output_dir)
        
        # Save the modified PDF
        logger.info(f"Saving modified PDF to: {output_path}")
        pdf.save(output_path)
        pdf.close()
        
        logger.info("PDF date update completed successfully")
        return output_path
        
    except FileNotFoundError:
        raise
    except PDFEditError:
        raise
    except Exception as e:
        logger.error(f"Failed to update PDF dates: {str(e)}")
        raise PDFEditError(f"Failed to update PDF dates: {str(e)}")
