"""
Create outing document for next weekend.
"""

from pdf_editor import update_pdf_dates
from date_calculator import calculate_outing_dates
from datetime import datetime, timedelta
from PyPDF2 import PdfReader

# Calculate next weekend (next Friday from today)
today = datetime.now()
print(f"Today: {today.strftime('%A, %B %d, %Y')}")

# Find next Friday
days_until_friday = (4 - today.weekday()) % 7
if days_until_friday == 0:
    # If today is Friday, get next Friday
    days_until_friday = 7

next_friday = today + timedelta(days=days_until_friday)
print(f"Next Friday: {next_friday.strftime('%A, %B %d, %Y')}")
print("="*60)

# Calculate outing dates for next Friday
dates = calculate_outing_dates(next_friday)
print("\nOuting dates for next weekend:")
print(f"  Departure (Friday):  {dates['departure']}")
print(f"  Return (Sunday):     {dates['return']}")
print(f"  Document (Thursday): {dates['document']}")

# Create the PDF
output_path = update_pdf_dates('Outing Document 2811.pdf', dates)
print(f"\n✓ PDF created: {output_path}")

# Verify the output
pdf = PdfReader(output_path)
text = pdf.pages[0].extract_text()

print("\n" + "="*60)
print("Verification - Key sections from the PDF:")
print("="*60)

# Find and display the date sections
if 'campus on' in text:
    idx = text.find('campus on')
    print(f"Departure: ...{text[idx:idx+60]}...")

if 'return on' in text:
    idx = text.find('return on')
    print(f"Return:    ...{text[idx:idx+60]}...")

if 'Date:' in text:
    idx = text.find('Date:')
    print(f"Document:  {text[idx:idx+40]}")

print("\n" + "="*60)
print("✓ Document ready for next weekend!")
print("="*60)
