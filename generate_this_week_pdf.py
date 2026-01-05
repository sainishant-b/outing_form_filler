"""
Generate PDF with this week's dates (December 5-7, 2025)
"""

from pdf_editor import update_pdf_dates
from config import PDF_TEMPLATE_PATH
import os

def main():
    print("="*60)
    print("Generating PDF for This Week")
    print("="*60)
    
    # This week's dates
    dates = {
        'departure': '5th December, 2025',
        'return': '7th December, 2025',
        'document': '4th December, 2025'  # Today
    }
    
    print("\nDates:")
    print(f"  Departure: {dates['departure']}")
    print(f"  Return: {dates['return']}")
    print(f"  Document: {dates['document']}")
    
    print("\nGenerating PDF...")
    pdf_path = update_pdf_dates(PDF_TEMPLATE_PATH, dates)
    pdf_abs_path = os.path.abspath(pdf_path)
    
    print(f"\n✓ PDF generated successfully!")
    print(f"  Location: {pdf_abs_path}")
    print("\n" + "="*60)

if __name__ == "__main__":
    main()
