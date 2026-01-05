# PDF Editor Implementation Notes

## Overview
The PDF editor module successfully replaces dates in the outing form PDF template by directly manipulating the PDF content stream.

## Implementation Approach

The PDF uses text-based content (not form fields), so we use **pikepdf** to:

1. Open the PDF and access its content stream
2. Find and replace the date text patterns in the content stream
3. Save the modified PDF

This is similar to "backspacing and typing new text" - we directly edit the PDF's internal text representation.

## Key Functions

### `load_pdf_template(template_path: str) -> pikepdf.Pdf`
- Loads PDF from filesystem using pikepdf
- Validates PDF has at least one page
- Raises `FileNotFoundError` if template doesn't exist
- Raises `PDFEditError` for other loading issues

### `update_pdf_dates(template_path: str, dates: Dict[str, str], output_path: str = None) -> str`
- Updates three date fields in the PDF:
  - **Departure date**: Leave date (Friday) - "28th November" → "29th November"
  - **Return date**: Return date (Sunday) with "6pm" suffix - "30th November" → "1st December"
  - **Document date**: Date the form is filled (Thursday) - "27th November , 2025" → "28th November, 2024"
- Automatically generates filename if `output_path` is None
- Filename pattern: `Outing_Document_Filled_{date}.pdf`
- Creates output directory if it doesn't exist
- Returns path to saved PDF

### `_replace_text_in_content_stream(content_stream: bytes, old_text: str, new_text: str) -> bytes`
- Internal function to find and replace text in PDF content stream
- Handles the specific encoding used in this PDF:
  - Departure: `(28th) ... (!) ... (ove) (mb) (e) (r)` where `(!)` is "N" in special font
  - Return: `(30t) 0.2 (h N) -0.2 (ove) 0.2 (m)\n0.2 (be) 0.2 (r )`
  - Document: `(:27th) ... (!) ... (ove) (mb) (e) (r) ( , 2025)`

## Dependencies

- **pikepdf**: PDF manipulation library that can directly edit PDF content streams
- **PyPDF2**: Used for text extraction in testing (optional)

## Error Handling

Custom exception `PDFEditError` for PDF-specific errors:
- Missing required date keys
- PDF manipulation failures
- File I/O errors

## Testing

Manual tests verify:
- ✅ PDF template loading
- ✅ Date updates with calculated dates
- ✅ Automatic filename generation
- ✅ Error handling for missing templates
- ✅ Error handling for invalid date dictionaries
- ✅ All three dates are correctly replaced (not overlaid)

## Example Usage

```python
from pdf_editor import update_pdf_dates
from date_calculator import calculate_outing_dates
from datetime import datetime

# Calculate dates
dates = calculate_outing_dates(datetime(2024, 12, 2))

# Update PDF with automatic filename
output_path = update_pdf_dates('Outing Document 2811.pdf', dates)
print("PDF saved to: {}".format(output_path))
# Output: PDF saved to: filled_forms/Outing_Document_Filled_5th_December_2024.pdf
```

## Verification

The filled PDF correctly shows:
- "leave the campus on **29th November**" (replaced from 28th November)
- "shall return on the **1st December 6pm**" (replaced from 30th November 6pm)
- "Date:**28th November , 2024**" (replaced from 27th November , 2025)

## Technical Details

### PDF Content Stream Encoding

PDFs encode text in a special format within content streams. This PDF uses:

1. **Simple text**: `(text)` - text in parentheses
2. **Spaced text**: `(t) 0.2 (e) 0.2 (x) 0.2 (t)` - characters with spacing values
3. **Special fonts**: Some characters use different fonts (e.g., `/TT1`, `/TT3`)

The dates in this PDF are encoded with:
- Mixed spacing and font changes
- Newlines within text arrays
- Special characters for certain letters (e.g., "N" in November)

### Replacement Strategy

1. **Departure date** (28th November):
   - Replace `(28th)` with new day
   - Month parts remain the same if November

2. **Return date** (30th November):
   - Replace `(30t)` and `(h N)` pattern with new day
   - If month changes, replace entire pattern

3. **Document date** (Date:27th November , 2025):
   - Replace `(:27th)` with new day (includes colon)
   - Replace `( , 2025)` with new year

## Advantages of This Approach

1. **Direct text replacement**: Actually replaces text, not overlays
2. **Preserves formatting**: Maintains PDF structure and layout
3. **Clean output**: No duplicate or overlapping text
4. **Efficient**: Minimal file size increase

## Limitations

1. **PDF-specific**: Replacement patterns are tailored to this specific PDF's encoding
2. **Font limitations**: Special font characters (like "N" in TT3) are preserved as-is
3. **Single page**: Currently designed for single-page PDFs only
4. **Fixed patterns**: Works with the specific date formats in this template

## Future Improvements

1. **Generic text replacement**: Develop more robust pattern matching for any PDF
2. **Font handling**: Better support for text in special fonts
3. **Multi-page support**: Handle PDFs with multiple pages
4. **Pattern detection**: Automatically detect date patterns instead of hardcoding
